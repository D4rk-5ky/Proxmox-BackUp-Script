"""Read-only vzdump output observations; unknown measurements stay unknown.

Formats and limitations are documented in PROXMOX_OUTPUT.md. Percentages are
per guest; overall progress weights each selected guest equally, not by size.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re
from threading import Lock
import time
from typing import Optional

from .logging_utils import is_error_line

# Accept both ordinary CLI lines and guest-ID/timestamp-prefixed task logs.
PREFIX = re.compile(r"^\s*(?:(?:\d+:|\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?)\s+)*(?:INFO|WARN|ERROR|FATAL|CRITICAL|TASK ERROR):\s*", re.I)
SIZE = r"([0-9]+(?:\.[0-9]+)?)\s*(B|[KMGTPE]i?B)"
QEMU_PROGRESS = re.compile(r"^\s*(\d{1,3})%\s+\(" + SIZE + r"\s+of\s+" + SIZE + r"\)\s+in\s+(.+?),\s+read:\s*" + SIZE + r"/s,\s+write:\s*" + SIZE + r"/s\s*$")
START = re.compile(r"^Starting Backup of VM (\d+) \((qemu|lxc)\)")
FINISH = re.compile(r"^Finished Backup of VM (\d+)\b")
FAIL = re.compile(r"^Backup of VM (\d+) failed\s*-\s*(.*)")


def byte_value(number: str, unit: str) -> int:
    """Decode binary or decimal displayed units; displayed numbers are rounded."""
    power = 'BKMGTPE'.index(unit[0])
    return int(float(number) * ((1024 if 'i' in unit else 1000) ** power))


def duration_seconds(value: str) -> Optional[int]:
    """Decode Proxmox's compact duration (e.g. 1h 2m 3s), otherwise unknown."""
    if not re.fullmatch(r"(?:\d+[dhms]\s*)+", value):
        return None
    return sum(int(n) * {'d': 86400, 'h': 3600, 'm': 60, 's': 1}[u]
               for n, u in re.findall(r"(\d+)([dhms])", value))


class BackupProgress:
    """Thread-safe observations shared by the stream reader and live publisher."""

    def __init__(self, guest_ids=None, *, total_source="unknown", dry_run=False, clock=time.monotonic):
        self._lock = Lock()
        self._clock = clock
        self._start = self._sample_time = clock()
        self._end = None
        self._buffer = ''
        self._guests = {}
        self._planned = None if guest_ids is None else set(map(str, guest_ids))
        self._total_source = total_source
        self._selection_changed = False
        self._current = None
        self._status = 'dry-run' if dry_run else 'running'
        self._rc = None
        self._dry_run = dry_run
        self._phase = 'preview' if dry_run else 'waiting for vzdump'
        self._stderr = ''
        self._last_observation = None
        self._sequence = self._sample_sequence = 0
        self._sample_bytes = self._sample_write = 0
        self._has_bytes = False

    def _guest(self, vmid):
        """Create one row per VMID and reconcile unexpected observed guests."""
        if vmid not in self._guests:
            self._guests[vmid] = dict(vmid=vmid, name='', type='', status='pending',
                                      percent=None, processed_bytes=0, target_bytes=None,
                                      write_bytes_estimate=0.0, source_read_bps=None,
                                      source_write_bps=None, elapsed_seconds=0, error='')
        if self._planned is not None and vmid not in self._planned:
            self._planned.add(vmid)
            self._selection_changed = True
        return self._guests[vmid]

    def feed(self, output: str) -> None:
        """Assemble arbitrary stream chunks/CR lines without blocking or networking."""
        with self._lock:
            if self._end is not None:
                return
            self._buffer += output.replace('\r', '\n')
            lines = self._buffer.split('\n')
            self._buffer = lines.pop()
            # Bound telemetry memory for an unrecognizable giant output line.
            if len(self._buffer) > 65536:
                self._buffer = self._buffer[-65536:]
            for line in lines:
                self._line(line)

    def _line(self, line: str) -> None:
        """Recognize anchored lifecycle/transfer lines, ignoring unrelated percentages."""
        text = PREFIX.sub('', line).strip()
        match = START.match(text)
        if match:
            vmid, kind = match.groups()
            row = self._guest(vmid)
            self._current = vmid
            row.update(type=kind, status='running')
            self._phase = 'preparing guest'
            return
        match = FINISH.match(text) or FAIL.match(text)
        if match:
            vmid = match[1]
            row = self._guest(vmid)
            failed = FAIL.match(text)
            row['status'] = 'failed' if failed else 'success'
            if failed:
                row['error'] = failed[2][-1000:]
            else:
                row['percent'] = 100
            self._phase = 'between guests'
            self._current = None
            if failed:
                self._stderr = (self._stderr + line + '\n')[-4000:]
            return
        if is_error_line(line):
            self._stderr = (self._stderr + line + '\n')[-4000:]
        if self._current is None:
            return
        row = self._guests[self._current]
        if text.startswith(('VM Name:', 'CT Name:')):
            row['name'] = text.split(':', 1)[1].strip()[:255]
        match = QEMU_PROGRESS.match(text)
        if match and row['type'] == 'qemu':
            percent, n, unit, total_n, total_unit, elapsed, rn, ru, wn, wu = match.groups()
            if int(percent) > 100:
                return
            count = byte_value(n, unit)
            seconds = duration_seconds(elapsed)
            # Duplicate/out-of-order rounded counters cannot create negative rates.
            if count < row['processed_bytes'] or seconds is None or seconds < row['elapsed_seconds']:
                return
            write_bps = byte_value(wn, wu)
            row['write_bytes_estimate'] += write_bps * (seconds - row['elapsed_seconds'])
            row.update(percent=int(percent), processed_bytes=count, target_bytes=byte_value(total_n, total_unit),
                       source_read_bps=byte_value(rn, ru), source_write_bps=write_bps, elapsed_seconds=seconds)
            self._last_observation = self._clock()
            self._sequence += 1
            self._has_bytes = True
            self._phase = 'finalizing guest' if int(percent) == 100 else 'backing up guest'
        elif text.startswith('Waiting for server to finish'):
            self._phase = 'validating guest'
        elif row['type'] == 'lxc' and (text.startswith('Upload ') or 'creating' in text.lower()):
            self._phase = 'backing up container (percentage unavailable)'

    def finish(self, rc: int, *, interrupted=False) -> None:
        """Freeze observations; never invent guest completions from the command rc."""
        with self._lock:
            if self._end is not None:
                return
            if self._buffer:
                self._line(self._buffer)
                self._buffer = ''
            self._end = self._clock()
            self._rc = rc
            known = sum(row['status'] in ('success', 'failed') for row in self._guests.values())
            incomplete = self._planned is None or known < len(self._planned) or any(r['status'] == 'failed' for r in self._guests.values())
            self._status = ('dry-run' if self._dry_run else 'interrupted' if interrupted else
                            'failure' if rc else 'incomplete' if incomplete else 'success')
            self._phase = 'preview finished; no backup executed' if self._dry_run else 'finished'

    def snapshot(self) -> dict:
        """Sample byte deltas over the actual refresh interval; stale rates stay null."""
        with self._lock:
            now = self._clock()
            rows = [dict(row) for row in self._guests.values()]
            completed = sum(row['status'] in ('success', 'failed') for row in rows)
            total = None if self._planned is None else len(self._planned)
            current = self._guests.get(self._current)
            fraction = 0 if current is None or current['percent'] is None else min(current['percent'], 99.9) / 100
            percent = round(100 * (completed + fraction) / total, 2) if total else None
            processed = sum(row['processed_bytes'] for row in rows)
            written = sum(row['write_bytes_estimate'] for row in rows)
            elapsed = now - self._sample_time
            fresh = self._sequence != self._sample_sequence
            rate = (processed - self._sample_bytes) / elapsed if fresh and elapsed > 0 else None
            write_rate = (written - self._sample_write) / elapsed if fresh and elapsed > 0 else None
            self._sample_time, self._sample_bytes, self._sample_write = now, processed, written
            self._sample_sequence = self._sequence
            index = completed + 1 if current else None
            return dict(status=self._status, success=None if self._status in ('running', 'dry-run') else self._status == 'success',
                        exit_code=self._rc, dry_run=self._dry_run, phase=self._phase,
                        completed=completed, total=total, succeeded=sum(r['status'] == 'success' for r in rows),
                        failed=sum(r['status'] == 'failed' for r in rows), current_index=index,
                        guest_overview=f"{index if index is not None else completed}/{total if total is not None else '?'}",
                        current_item='' if current is None else f"{current['vmid']} {current['name']}".strip(),
                        current_percent=current['percent'] if current else None, progress_percent=percent,
                        progress_is_lower_bound=bool(current and current['percent'] is None),
                        total_source=self._total_source, selection_changed=self._selection_changed,
                        processed_bytes=processed if self._has_bytes else None,
                        processed_mib_per_second=None if rate is None else round(rate / 1048576, 3),
                        write_mib_per_second=None if write_rate is None else round(write_rate / 1048576, 3),
                        rate_window_seconds=round(max(0, elapsed), 3),
                        rate_sample_age_seconds=None if self._last_observation is None else round(max(0, now - self._last_observation), 3),
                        rate_kind='observed logical bytes; write estimate from rounded vzdump rates; not network traffic',
                        runtime_seconds=round(max(0, (self._end if self._end is not None else now) - self._start), 2),
                        last_heartbeat=datetime.now(timezone.utc).isoformat(), guests=rows, stderr=self._stderr,
                        error='' if not self._rc else f'Backup command returned {self._rc}; see local logs.')
