"""Optional HA telemetry, adapted from the supplied live-preview template.

Memory-only updates stay on the job thread. A daemon sends snapshots through a
killable worker; credentials travel on stdin. Completion notifications retain
those in notifications.py and are never replaced by this channel.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import fcntl
import hashlib
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
from threading import Event, Lock, Thread
import time
import uuid

from . import __version__
from .backup import query_local_guests
from .progress import BackupProgress

WORKER_FLAG = '--pbs-live-worker'


def make_device_id(config_path: str) -> str:
    """Stable identity per node and real config path; never hash config contents."""
    identity = json.dumps([os.uname().nodename, str(Path(config_path).resolve())])
    return 'pbs_' + hashlib.sha256(identity.encode()).hexdigest()[:12]


@dataclass(frozen=True)
class LiveConfig:
    host: str
    port: int
    username: str
    password: str = field(repr=False)
    tls: bool
    cafile: str
    insecure: bool
    qos: int
    client_id: str
    device_id: str
    topic_prefix: str
    discovery: bool = True
    discovery_prefix: str = 'homeassistant'
    refresh_seconds: int = 5
    publish_timeout: int = 5
    expire_after: int = 45

    @property
    def state_topic(self):
        """Non-retained live state, isolated from the completion event topic."""
        return f'{self.topic_prefix.rstrip("/")}/{self.device_id}/state'

    @property
    def result_topic(self):
        """Retained final real-run result for idle inspection, never automation input."""
        return f'{self.topic_prefix.rstrip("/")}/{self.device_id}/last_result'


def discovery_messages(config: LiveConfig) -> list:
    """HA device/sensor discovery with expiry, unknown numbers and status attributes."""
    if not config.discovery:
        return []
    fields = [('status', 'Status', None), ('guest_overview', 'Guest overview', None),
              ('current_item', 'Current guest', None), ('current_percent', 'Current guest progress', '%'),
              ('progress_percent', 'Overall guest progress', '%'), ('completed', 'Finished guests', None),
              ('total', 'Expected guests', None), ('succeeded', 'Successful guests', None),
              ('failed', 'Failed guests', None), ('phase', 'Phase', None),
              ('processed_bytes', 'Logical bytes processed', 'B'),
              ('processed_mib_per_second', 'Logical processing rate', 'MiB/s'),
              ('write_mib_per_second', 'Estimated backup write rate', 'MiB/s'),
              ('runtime_seconds', 'Runtime', 's'), ('last_heartbeat', 'Last heartbeat', None),
              ('last_result', 'Last result', None)]
    messages = []
    for key, label, unit in fields:
        result = key == 'last_result'
        value = 'status' if result else key
        identifier = f'pbs_live_{config.device_id}_{key}'
        payload = dict(name=label, unique_id=identifier, default_entity_id=f'sensor.{identifier}',
                       device=dict(identifiers=[f'pbs_live_{config.device_id}'], name=f'Proxmox backup {config.device_id}',
                                   manufacturer='Proxmox-BackUp-Script', model='Backup live preview', sw_version=__version__),
                       origin=dict(name='pbs-backup', sw_version=__version__),
                       state_topic=config.result_topic if result else config.state_topic, qos=config.qos,
                       value_template='{{ value_json.' + value + " if value_json." + value + " is not none else 'unknown' }}")
        if key in ('current_item', 'phase'):
            payload['value_template'] = '{{ value_json.' + value + '[:255] }}'
        if key in ('status', 'last_result'):
            payload['json_attributes_topic'] = payload['state_topic']
        if not result:
            payload['expire_after'] = config.expire_after
        if unit:
            payload['unit_of_measurement'] = unit
        if key == 'last_heartbeat':
            payload['device_class'] = 'timestamp'
        messages.append(dict(topic=f'{config.discovery_prefix.rstrip("/")}/sensor/{identifier}/config',
                             payload=payload, qos=config.qos, retain=True))
    return messages


class LiveMonitor:
    """Own telemetry only; the existing vzdump process retains backup ownership."""

    def __init__(self, config: LiveConfig, progress: BackupProgress, logger, log_dir: str, storage: str = ""):
        self.config, self.progress, self.logger = config, progress, logger
        self.storage = storage
        self._lockfile = Path(log_dir) / f'.live-{config.device_id}.lock'
        self._owner = None
        self._stop, self._wake = Event(), Event()
        self._mutex = Lock()
        self._process = None
        self._thread = None
        self._finished = False
        self._last_delivery = 'not_started'
        self.run_id = str(uuid.uuid4())

    def start(self) -> bool:
        """Nonblocking per-identity telemetry lock; never stop another backup job."""
        self._owner = self._lockfile.open('a')
        try:
            fcntl.flock(self._owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self._owner.close()
            self._owner = None
            self.logger.warning('Live identity is already owned; this invocation sends no live telemetry.')
            return False
        self._thread = Thread(target=self._worker, daemon=True, name='pbs-live')
        try:
            self._thread.start()
        except Exception:
            self.close()
            raise
        self.logger.info('Live preview: device=%s state=%s refresh=%ss', self.config.device_id,
                         self.config.state_topic, self.config.refresh_seconds)
        return True

    def feed(self, output: str) -> None:
        """Local output observation; no worker waits or network calls."""
        self.progress.feed(output)

    def finish(self, rc: int, *, interrupted=False) -> None:
        """Bound the final best-effort drain to one second, preserving the job code."""
        try:
            self.progress.finish(rc, interrupted=interrupted)
            self._finished = True
            self._wake.set()
            if self._thread is not None and self._thread.is_alive():
                self._thread.join(timeout=1)
                if self._thread.is_alive():
                    self.logger.warning('Final live telemetry delivery is unconfirmed; backup result is unchanged.')
            if self._last_delivery == 'failed':
                self.logger.warning('Live telemetry delivery failed; backup result is unchanged.')
        except Exception:
            self.logger.warning('Could not finalize live telemetry; backup result is unchanged.')

    def close(self) -> None:
        """Cancel only our publisher, reap it, release ownership without deleting locks."""
        self._stop.set()
        self._wake.set()
        with self._mutex:
            proc = self._process
            if proc is not None:
                try:
                    proc.kill()
                except OSError:
                    pass
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=1.2)
        if self._owner is not None:
            self._owner.close()
            self._owner = None

    def _send(self, messages: list) -> bool:
        """Template's bounded subprocess transport; stdout/stderr never expose secrets."""
        request = json.dumps(dict(config=asdict(self.config), messages=messages), allow_nan=False)
        launcher = Path(__file__).resolve().parent.parent / 'pbs-backup'
        command = ([sys.executable, WORKER_FLAG] if getattr(sys, 'frozen', False) else
                   [sys.executable, '-B', str(launcher), WORKER_FLAG])
        proc = None
        try:
            with self._mutex:
                if self._stop.is_set():
                    return False
                proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL, text=True, encoding='utf-8')
                self._process = proc
            proc.communicate(input=request, timeout=self.config.publish_timeout)
            return proc.returncode == 0
        except Exception:
            if proc is not None:
                try:
                    proc.kill()
                    proc.communicate(timeout=1)
                except (OSError, subprocess.TimeoutExpired):
                    pass
            return False
        finally:
            with self._mutex:
                if self._process is proc:
                    self._process = None

    def _worker(self) -> None:
        """Publish on a fixed refresh schedule, including during silent child output."""
        discovery_due = 0
        try:
            while not self._stop.is_set():
                finished = self._finished
                state = dict(schema_version=1, job='pbs-backup', name='Proxmox backup',
                             device_id=self.config.device_id, run_id=self.run_id,
                             version=__version__, node=os.uname().nodename, storage=self.storage, **self.progress.snapshot())
                messages = []
                now = time.monotonic()
                if now >= discovery_due:
                    messages.extend(discovery_messages(self.config))
                messages.append(dict(topic=self.config.state_topic, payload=state, qos=self.config.qos, retain=False))
                if finished and not state['dry_run']:
                    messages.append(dict(topic=self.config.result_topic, payload=state, qos=self.config.qos, retain=True))
                ok = self._send(messages)
                self._last_delivery = 'sent' if ok else 'failed'
                if ok:
                    discovery_due = time.monotonic() + 300
                if finished:
                    return
                # Account for publish duration; never overlap batches or busy-loop.
                delay = max(0.05, self.config.refresh_seconds - (time.monotonic() - now))
                self._wake.wait(delay)
                self._wake.clear()
        except Exception:
            self._last_delivery = 'failed'


def create_monitor(args, logger):
    """Reuse broker config and guest selection; inventory failure affects telemetry only."""
    if not args.live_enabled or not args.mqtt_enabled or (args.dry_run and not args.live_on_dry_run):
        return None
    if args.quiet:
        logger.warning('Quiet vzdump output can leave live percentages and guest counts incomplete.')
    guest_ids = None
    total_source = 'unknown'
    if not args.all:
        guest_ids = sorted(set(args.vmid), key=int)
        total_source = 'explicit_selection'
    else:
        try:
            guest_ids = [str(row['vmid']) for row in query_local_guests()
                         if str(row['vmid']) not in set(args.exclude)]
            total_source = 'inventory_snapshot'
        except (ValueError, KeyError, OSError, subprocess.SubprocessError):
            logger.warning('Live guest count unavailable; backup selection and execution are unchanged.')
    device_id = args.live_device_id or make_device_id(args.config)
    config = LiveConfig(host=args.mqtt_host, port=args.mqtt_port, username=args.mqtt_user,
                        password=args.mqtt_pass, tls=args.mqtt_tls, cafile=args.mqtt_cafile,
                        insecure=args.mqtt_insecure, qos=args.mqtt_qos,
                        client_id=f'{args.mqtt_client_id or "pbs-backup"}-live-{os.getpid()}',
                        device_id=device_id, topic_prefix=args.live_topic_prefix,
                        discovery=args.live_discovery, discovery_prefix=args.live_discovery_prefix,
                        refresh_seconds=args.live_refresh_seconds, publish_timeout=args.live_publish_timeout,
                        expire_after=args.live_expire_after)
    if args.mqtt_topic in (config.state_topic, config.result_topic):
        logger.warning('Live topic conflicts with completion topic; live telemetry disabled.')
        return None
    return LiveMonitor(config, BackupProgress(guest_ids, total_source=total_source, dry_run=args.dry_run), logger, args.log_dir, args.storage)


def run_worker_if_requested() -> bool:
    """Private stdin-only publisher hook, reached before parser/root/log/backup work."""
    if sys.argv[1:] != [WORKER_FLAG]:
        return False
    try:
        request = json.load(sys.stdin)
        config = LiveConfig(**request['config'])
        from paho.mqtt.publish import multiple
        context = None
        if config.tls:
            context = ssl.create_default_context(cafile=config.cafile or None)
            context.check_hostname = not config.insecure
        auth = dict(username=config.username, password=config.password) if config.username else None
        messages = [{**item, 'payload': json.dumps(item['payload'], allow_nan=False)} for item in request['messages']]
        multiple(messages, hostname=config.host, port=config.port, client_id=config.client_id,
                 auth=auth, tls=context)
    except Exception:
        raise SystemExit(1) from None
    raise SystemExit(0)
