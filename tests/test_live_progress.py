"""Offline progress, HA discovery and isolated live-publisher regression tests."""
from dataclasses import replace
import contextlib
import io
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event
import time
import types
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pbs_backup import app, backup, cli, live, progress


class ProgressTests(unittest.TestCase):
    """Validate source-derived formats, counters, unknowns, chunks and rate windows."""

    def test_guest_overview_and_equal_weighted_progress(self):
        """Fourth active guest of five is 4/5; 50% contributes half a guest."""
        p = progress.BackupProgress(['100','101','102','103','104'])
        for vmid in ('100','101','102'):
            p.feed(f'INFO: Starting Backup of VM {vmid} (qemu)\nINFO: Finished Backup of VM {vmid} (00:01:00)\n')
        p.feed('103: 2026-11-23 11:00:00 INFO: Starting Backup of VM 103 (qemu)\nINFO: VM Name: Database\n')
        p.feed('INFO:  50% (1.0 GiB of 2.0 GiB) in 1m 3s, read: 100.0 MiB/s, write: 25.0 MiB/s\n')
        s = p.snapshot()
        self.assertEqual((s['guest_overview'],s['completed'],s['total']), ('4/5',3,5))
        self.assertEqual((s['current_percent'],s['progress_percent']), (50,70))
        self.assertEqual(s['current_item'],'103 Database')

    def test_refresh_averages_and_missing_samples(self):
        """Measured wall-clock windows determine logical/write rates, not the timer value."""
        now = [0]
        p = progress.BackupProgress(['100'], clock=lambda:now[0])
        p.snapshot()
        p.feed('INFO: Starting Backup of VM 100 (qemu)\nINFO:  12% (128.0 MiB of 1.0 GiB) in 3s, read: 42.7 MiB/s, write: 20.0 MiB/s\n')
        now[0] = 5
        s = p.snapshot()
        self.assertEqual(s['processed_mib_per_second'],25.6)
        self.assertEqual(s['write_mib_per_second'],12)
        now[0] = 10
        p.feed('INFO:  37% (384.0 MiB of 1.0 GiB) in 6s, read: 85.3 MiB/s, write: 40.0 MiB/s\n')
        s = p.snapshot()
        self.assertEqual(s['processed_mib_per_second'],51.2)
        self.assertEqual(s['write_mib_per_second'],24)
        now[0] = 15
        self.assertIsNone(p.snapshot()['processed_mib_per_second'])

    def test_byte_units_duration_and_incremental_target(self):
        """Binary/decimal units and dirty targets retain their source meanings."""
        self.assertEqual(progress.byte_value('1.5','GiB'),1610612736)
        self.assertEqual(progress.byte_value('2','MB'),2000000)
        self.assertEqual(progress.duration_seconds('1h 2m 3s'),3723)
        self.assertIsNone(progress.duration_seconds('not a duration'))
        p=progress.BackupProgress(['100'])
        p.feed('INFO: Starting Backup of VM 100 (qemu)\nINFO:  50% (1.0 GiB of 2.0 GiB) in 2s, read: 512.0 MiB/s, write: 0 B/s\n')
        self.assertEqual(p.snapshot()['guests'][0]['target_bytes'],2147483648)

    def test_split_lines_cr_and_final_fragment(self):
        """Byte chunks and carriage returns cannot lose a terminal marker."""
        text='INFO: Starting Backup of VM 100 (qemu)\rINFO: Finished Backup of VM 100 (00:00:01)'
        p=progress.BackupProgress(['100'])
        for c in text:p.feed(c)
        p.finish(0)
        self.assertEqual((p.snapshot()['status'],p.snapshot()['completed']),('success',1))

    def test_100_percent_is_not_guest_success(self):
        """Transfer completion waits for vzdump's final guest result, including late errors."""
        p=progress.BackupProgress(['100'])
        p.feed('INFO: Starting Backup of VM 100 (qemu)\nINFO: 100% (1.0 GiB of 1.0 GiB) in 1s, read: 1.0 GiB/s, write: 100.0 MiB/s\n')
        self.assertEqual(p.snapshot()['completed'],0)
        self.assertLess(p.snapshot()['progress_percent'],100)
        p.feed('ERROR: Backup of VM 100 failed - prune failed\n')
        p.finish(7)
        s=p.snapshot()
        self.assertEqual((s['status'],s['failed'],s['succeeded']),('failure',1,0))
        self.assertIn('prune failed',s['stderr'])

    def test_container_and_quiet_output_remain_unknown(self):
        """Container file backups and missing log lines never invent percentages or bytes."""
        p=progress.BackupProgress(['100','101'])
        p.feed('INFO: Starting Backup of VM 100 (lxc)\nINFO: Upload directory to PBS\nINFO: compression 80%\n')
        s=p.snapshot()
        self.assertIsNone(s['current_percent'])
        self.assertIsNone(s['processed_bytes'])
        self.assertTrue(s['progress_is_lower_bound'])
        p.feed('INFO: Finished Backup of VM 100 (00:01:00)\n')
        p.finish(0)
        self.assertEqual((p.snapshot()['status'],p.snapshot()['completed']),('incomplete',1))

    def test_failure_before_start_counts_as_a_finished_attempt(self):
        """Early guest failures count toward the active ordinal without claiming success."""
        p=progress.BackupProgress(['100','101','102'])
        p.feed('ERROR: Backup of VM 100 failed - VM not found\nINFO: Starting Backup of VM 101 (qemu)\n')
        self.assertEqual(p.snapshot()['guest_overview'],'2/3')
        self.assertEqual(p.snapshot()['failed'],1)

    def test_unknown_total_and_inventory_reconciliation(self):
        """Inventory changes expand the observed total; missing inventory stays unknown."""
        p=progress.BackupProgress(['100'])
        p.feed('INFO: Starting Backup of VM 101 (qemu)\n')
        self.assertTrue(p.snapshot()['selection_changed'])
        self.assertEqual(p.snapshot()['total'],2)
        p=progress.BackupProgress()
        p.feed('INFO: Starting Backup of VM 100 (qemu)\n')
        self.assertEqual(p.snapshot()['guest_overview'],'1/?')
        self.assertIsNone(p.snapshot()['progress_percent'])

    def test_dry_run_interrupt_and_snapshot_detachment(self):
        """Preview never claims success; interrupts and detached snapshots preserve truth."""
        p=progress.BackupProgress(['100'],dry_run=True)
        p.finish(0)
        self.assertEqual(p.snapshot()['status'],'dry-run')
        self.assertIsNone(p.snapshot()['success'])
        p=progress.BackupProgress(['100'])
        p.feed('INFO: Starting Backup of VM 100 (qemu)\n')
        s=p.snapshot();s['guests'][0]['name']='mutated'
        self.assertEqual(p.snapshot()['guests'][0]['name'],'')
        p.finish(130,interrupted=True)
        self.assertEqual(p.snapshot()['status'],'interrupted')
        p.feed('INFO: Finished Backup of VM 100 (00:01:00)\n')
        self.assertEqual(p.snapshot()['completed'],0)

    def test_live_error_tail_reuses_original_severity_policy(self):
        """Quoted error text inside INFO remains progress, while real error lines are kept."""
        p=progress.BackupProgress(['100'])
        p.feed('INFO: ERROR: quoted diagnostic\n100: 2026-11-23 12:00:00 ERROR: real failure\n')
        self.assertNotIn('quoted',p.snapshot()['stderr'])
        self.assertIn('real failure',p.snapshot()['stderr'])

    def test_counter_regression_is_ignored_and_buffers_are_bounded(self):
        """Stale counters cannot make negative rates; giant fragments stay bounded."""
        p=progress.BackupProgress(['100'])
        p.feed('INFO: Starting Backup of VM 100 (qemu)\nINFO:  50% (1.0 GiB of 2.0 GiB) in 3s, read: 300.0 MiB/s, write: 100.0 MiB/s\n')
        p.feed('INFO:  25% (512.0 MiB of 2.0 GiB) in 2s, read: 200.0 MiB/s, write: 50.0 MiB/s\n')
        self.assertEqual(p.snapshot()['current_percent'],50)
        p.feed('x'*100000)
        self.assertLessEqual(len(p._buffer),65536)


class LiveTests(unittest.TestCase):
    """Exercise publishing without a broker using mocked or fake subprocess services."""

    def setUp(self):
        """Allocate isolated logs, a safe parser config, and live transport settings."""
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.logger=logging.getLogger('pbs-live-test');self.logger.addHandler(logging.NullHandler())
        self.config=live.LiveConfig(host='broker.invalid',port=1883,username='user',password='SECRET',tls=False,
                                   cafile=None,insecure=False,qos=1,client_id='test-live',device_id='pve1_backup',
                                   topic_prefix='proxmox/backup/live')

    def monitor(self, **changes):
        """Construct a monitor without starting its background publisher."""
        return live.LiveMonitor(replace(self.config,**changes),progress.BackupProgress(['100']),self.logger,self.tmp.name)

    def args(self, extra=(), text=''):
        """Use the real TOML/CLI parser with configured placeholder destinations."""
        config=self.root/'config.toml';config.write_text('[BACKUP]\nstorage="pbs"\n[MQTT]\nhost="broker.invalid"\ntopic="status"\n'+text)
        with patch.object(sys,'argv',['pbs-backup','-c',str(config),*extra]):return cli.parse_args()

    def test_switches_defaults_and_validation(self):
        """Strict LIVE config, negative flags and expiry relationships are enforced."""
        args=self.args();self.assertFalse(args.live_enabled or args.live_on_dry_run)
        for text in ('[LIVE]\nenabled="true"','[LIVE]\nrefresh_seconds=0','[LIVE]\nexpire_after=15',
                     '[LIVE]\ndevice_id="bad/id"','[LIVE]\ntopic_prefix="bad/#"','[LIVE]\npublish_timeout=true'):
            with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit):self.args(text=text)
        args=self.args(('--no-live-enabled','--no-live-discovery','--no-live-on-dry-run'),
                       '[LIVE]\nenabled=true\ndiscovery=true\non_dry_run=true')
        self.assertFalse(args.live_enabled or args.live_discovery or args.live_on_dry_run)

    def test_disabled_and_dry_run_masters(self):
        """Disabled master/live or unapproved previews do no inventory or publishing work."""
        for extra in ((),('--live-enabled','--no-mqtt-enabled'),('--live-enabled','--dry-run')):
            with patch.object(live,'query_local_guests') as query:
                self.assertIsNone(live.create_monitor(self.args(extra),self.logger))
                query.assert_not_called()
        args=self.args(('--live-enabled','--dry-run','--live-on-dry-run','--no-all','--vmid','100'))
        m=live.create_monitor(args,self.logger)
        self.assertTrue(m.progress.snapshot()['dry_run'])

    def test_counts_reuse_selection_and_inventory_failure_is_nonfatal(self):
        """Explicit selection needs no query; all-guest inventory never changes argv."""
        args=self.args(('--live-enabled','--no-all','--vmid','100','100','101'))
        with patch.object(live,'query_local_guests') as query:
            self.assertEqual(live.create_monitor(args,self.logger).progress.snapshot()['total'],2)
            query.assert_not_called()
        args=self.args(('--live-enabled','--exclude','101'))
        before=backup.build_vzdump_cmd(args)
        with patch.object(live,'query_local_guests',return_value=[{'vmid':100},{'vmid':101}]):
            self.assertEqual(live.create_monitor(args,self.logger).progress.snapshot()['total'],1)
        with patch.object(live,'query_local_guests',side_effect=ValueError('bad inventory')):
            self.assertIsNone(live.create_monitor(args,self.logger).progress.snapshot()['total'])
        self.assertEqual(backup.build_vzdump_cmd(args),before)

    def test_identity_and_topic_conflicts(self):
        """Stable config identity separates jobs; completion topics cannot receive live JSON."""
        a=live.make_device_id(str(self.root/'a'))
        self.assertEqual(a,live.make_device_id(str(self.root/'a')))
        self.assertNotEqual(a,live.make_device_id(str(self.root/'b')))
        args=self.args(('--live-enabled','--live-device-id','pve1_backup','--mqtt-topic','proxmox/backup/live/pve1_backup/state','--no-all','--vmid','100'))
        self.assertIsNone(live.create_monitor(args,self.logger))

    def test_discovery_expiry_and_no_secrets(self):
        """Live sensors expire and last-result attributes remain; config secrets stay private."""
        messages=live.discovery_messages(self.config)
        self.assertEqual(len(messages),16)
        self.assertNotIn('SECRET',repr(self.config))
        self.assertNotIn('SECRET',json.dumps(messages))
        for m in messages:
            self.assertTrue(m['retain'])
            p=m['payload']
            if p['state_topic']==self.config.result_topic:self.assertNotIn('expire_after',p)
            else:self.assertEqual(p['expire_after'],45)
        self.assertEqual(live.discovery_messages(replace(self.config,discovery=False)),[])

    def test_thread_start_failure_releases_telemetry_ownership(self):
        """An unstarted publisher thread can be cleaned without blocking backup startup."""
        m=self.monitor()
        with patch.object(live.Thread,'start',side_effect=RuntimeError('thread unavailable')):
            with self.assertRaises(RuntimeError):m.start()
        self.assertIsNone(m._owner)
        m.close()

    def test_telemetry_lock_does_not_replace_owner(self):
        """A second observer with the same local identity skips telemetry only."""
        a,b=self.monitor(),self.monitor()
        with patch.object(live.LiveMonitor,'_send',return_value=True):
            try:
                self.assertTrue(a.start());self.assertFalse(b.start())
                self.assertFalse(a._stop.is_set())
            finally:a.close();b.close()

    def test_background_heartbeat_final_result_and_preview_separation(self):
        """Silent runs heartbeat; real final state is retained and preview final state is not."""
        for dry in (False,True):
            m=self.monitor(refresh_seconds=.03)
            m.progress=progress.BackupProgress(['100'],dry_run=dry)
            batches=[];ready=Event()
            def send(messages):
                """Collect heartbeat/final batches without contacting a broker."""
                batches.append(messages)
                if len(batches)>=2:ready.set()
                return True
            with patch.object(m,'_send',side_effect=send):
                try:
                    m.start();self.assertTrue(ready.wait(1));m.finish(7)
                finally:m.close()
            states=[x for b in batches for x in b if x['topic']==m.config.state_topic]
            results=[x for b in batches for x in b if x['topic']==m.config.result_topic]
            self.assertTrue(all(not x['retain'] for x in states))
            self.assertEqual(len(results),0 if dry else 1)
            self.assertEqual(states[-1]['payload']['exit_code'],7)
            self.assertEqual(states[-1]['payload']['dry_run'],dry)

    def test_observer_failure_cannot_change_child_result(self):
        """An optional parser failure cannot abort real subprocess streaming."""
        with contextlib.redirect_stdout(io.StringIO()):
            rc=backup.run_command_stream([sys.executable,'-c','print("harmless")'],self.logger,
                    str(self.root/'out.log'),str(self.root/'out.err'),observer=MagicMock(side_effect=RuntimeError('bad parser')))
        self.assertEqual(rc,0)

    def fake_paho(self, body):
        """Install a temporary fake MQTT worker dependency, with no network capability."""
        package=self.root/'paho/mqtt';package.mkdir(parents=True)
        (self.root/'paho/__init__.py').write_text('');(package/'__init__.py').write_text('')
        (package/'publish.py').write_text(body)

    def test_real_worker_stdin_and_no_backup_side_effects(self):
        """The actual launcher routes a private worker before app parsing/preflight."""
        self.fake_paho('import os,json\ndef multiple(messages,**kw):\n open(os.environ["CAPTURE"],"w").write(json.dumps({"messages":messages,"options":kw}))\n')
        capture=self.root/'capture.json'
        m=self.monitor()
        with patch.dict(os.environ,{'PYTHONPATH':self.tmp.name,'CAPTURE':str(capture)}):
            self.assertTrue(m._send([{'topic':m.config.state_topic,'payload':{'status':'running'},'qos':1,'retain':False}]))
        result=json.loads(capture.read_text())
        self.assertEqual(result['options']['auth']['password'],'SECRET')
        self.assertFalse((ROOT/'logs').exists())
        self.assertEqual(json.loads(result['messages'][0]['payload'])['status'],'running')

    def test_real_stalled_worker_is_cancelled_and_reaped(self):
        """A stuck broker cannot hold the backup thread or outlive publisher cleanup."""
        self.fake_paho('import time\ndef multiple(*args,**kw):time.sleep(10)\n')
        m=self.monitor(publish_timeout=.15)
        with patch.dict(os.environ,{'PYTHONPATH':self.tmp.name}):
            started=time.monotonic()
            self.assertFalse(m._send([]))
            self.assertLess(time.monotonic()-started,2)
            self.assertIsNone(m._process)

    def test_finish_cancels_a_real_stalled_background_worker(self):
        """Final drain has a deadline and close reaps the background publishing child."""
        self.fake_paho('import time\ndef multiple(*args,**kw):time.sleep(10)\n')
        m=self.monitor(publish_timeout=5)
        with patch.dict(os.environ,{'PYTHONPATH':self.tmp.name}):
            try:
                m.start()
                until=time.monotonic()+2
                while m._process is None and time.monotonic()<until:time.sleep(.01)
                proc=m._process
                self.assertIsNotNone(proc)
                started=time.monotonic()
                m.finish(7)
                m.close()
                self.assertLess(time.monotonic()-started,2.5)
                self.assertIsNotNone(proc.poll())
            finally:m.close()

    def test_frozen_command_and_verified_tls_worker(self):
        """Frozen dispatch and inherited TLS settings use the isolated publisher path."""
        m=self.monitor();proc=MagicMock(returncode=0)
        with patch.object(sys,'frozen',True,create=True),patch.object(live.subprocess,'Popen',return_value=proc) as spawn:
            self.assertTrue(m._send([]))
        self.assertEqual(spawn.call_args.args[0],[sys.executable,live.WORKER_FLAG])
        self.assertNotIn('SECRET',str(spawn.call_args))
        fake=types.ModuleType('paho.mqtt.publish');fake.multiple=MagicMock()
        config=replace(self.config,tls=True,cafile='ca.pem')
        from dataclasses import asdict
        with patch.dict(sys.modules,{'paho.mqtt.publish':fake}),patch.object(sys,'argv',['pbs-backup',live.WORKER_FLAG]),patch.object(sys,'stdin',io.StringIO(json.dumps({'config':asdict(config),'messages':[]}))),patch.object(live.ssl,'create_default_context') as ctx:
            with self.assertRaises(SystemExit) as e:live.run_worker_if_requested()
        self.assertEqual(e.exception.code,0)
        ctx.assert_called_once_with(cafile='ca.pem')
        self.assertTrue(ctx.return_value.check_hostname)

    def test_app_streams_a_harmless_job_into_live_final_payload(self):
        """Exercise parser-to-runner-to-publisher wiring with a real harmless child."""
        args=self.args(('--live-enabled','--no-all','--vmid','100','101'))
        args.log_dir=self.tmp.name
        transcript=('INFO: Starting Backup of VM 100 (qemu)\n'
                    'INFO:  50% (1.0 GiB of 2.0 GiB) in 3s, read: 341.3 MiB/s, write: 100.0 MiB/s\n'
                    'INFO: Finished Backup of VM 100 (00:00:04)\n'
                    'INFO: Starting Backup of VM 101 (qemu)\n'
                    'ERROR: Backup of VM 101 failed - fixture failure\n')
        batches=[]
        with patch.object(app,'parse_args',return_value=args),patch.object(app,'is_root',return_value=True),patch.object(app.shutil,'which',return_value='/fake/vzdump'),patch.object(app.notifications,'mqtt',object()),patch.object(app,'build_vzdump_cmd',return_value=[sys.executable,'-c',f'import sys;print({transcript!r});sys.exit(7)']),patch.object(live.LiveMonitor,'_send',side_effect=lambda messages:batches.append(messages) or True),patch.object(app.notifications,'publish_backup_status') as publish,contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(app.main(),7)
        final=[m['payload'] for b in batches for m in b if m['topic'].endswith('/last_result')]
        self.assertEqual(len(final),1)
        self.assertEqual((final[0]['status'],final[0]['completed'],final[0]['total'],final[0]['failed']),('failure',2,2,1))
        self.assertEqual(publish.call_args.kwargs['rc'],7)
        for h in list(logging.getLogger('pbs_backup').handlers):h.close();logging.getLogger('pbs_backup').removeHandler(h)

    def test_app_interrupt_finalizes_live_and_re_raises(self):
        """An interrupt cleans up telemetry while preserving the original interruption."""
        args=self.args(('--live-enabled',));args.log_dir=self.tmp.name
        monitor=MagicMock();monitor.start.return_value=True
        with patch.object(app,'parse_args',return_value=args),patch.object(app,'is_root',return_value=True),patch.object(app.shutil,'which',return_value='/fake/vzdump'),patch.object(app.notifications,'mqtt',object()),patch.object(app,'create_monitor',return_value=monitor),patch.object(app,'run_command_stream',side_effect=KeyboardInterrupt),contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(KeyboardInterrupt):app.main()
        monitor.finish.assert_called_once_with(130,interrupted=True)
        monitor.close.assert_called_once()
        for h in list(logging.getLogger('pbs_backup').handlers):h.close();logging.getLogger('pbs_backup').removeHandler(h)

    def test_app_live_failure_preserves_backup_and_notifications(self):
        """Live startup/outage must preserve the original rc and final MQTT policy."""
        args=self.args(('--live-enabled',))
        args.log_dir=self.tmp.name
        with patch.object(app,'parse_args',return_value=args),patch.object(app,'is_root',return_value=True),patch.object(app.shutil,'which',return_value='/fake/vzdump'),patch.object(app.notifications,'mqtt',object()),patch.object(app,'create_monitor',side_effect=OSError('telemetry unavailable')),patch.object(app,'run_command_stream',return_value=7),patch.object(app.notifications,'publish_backup_status') as publish,contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(app.main(),7)
            self.assertEqual(publish.call_args.kwargs['rc'],7)
        for h in list(logging.getLogger('pbs_backup').handlers):h.close();logging.getLogger('pbs_backup').removeHandler(h)


if __name__=='__main__':unittest.main()
