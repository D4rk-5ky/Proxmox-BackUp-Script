# Proxmox output used by live progress

Source review date: 2026-11-23. These are upstream master sources, not a guarantee of identical output on every installed PVE version. The parser observes the existing combined stdout/stderr stream. It does not run another backup, attach to QEMU, replace vzdump hooks or alter backup arguments to obtain telemetry.

## VM progress

[Official QEMU backup plugin, query_backup_status_loop](https://github.com/proxmox/qemu-server/blob/master/src/PVE/VZDump/QemuServer.pm) calculates per-VM percent from transferred bytes and a target that can reflect dirty data for incremental backups. It prints integer percentage, processed/target sizes, elapsed time, and read/write rates. Read reflects processed bytes; write subtracts reused/zero bytes. Displayed sizes and rates are rounded. Progress lines are throttled and can be absent between percentage changes. Validation and other final work can continue after transfer reaches 100%.

The parser reads this structure, tolerating leading severity, VMID and timestamps. It accepts B, KiB/MiB/GiB/TiB/PiB/EiB and corresponding decimal units, plus compact day/hour/minute/second durations. Unrecognized formats remain unknown. The target is the amount reported for that backup operation; it is not assumed to equal virtual disk capacity. It ignores summary lines and unrelated percentages so sparse/reused data cannot be counted twice.

## Guest boundaries and counts

[Official vzdump lifecycle and selection](https://github.com/proxmox/pve-manager/blob/master/PVE/VZDump.pm) emits a guest start, a successful guest finish, or a guest failure. A failure can happen before a start line. Guest work is ordered per task. Cleanup, protection or pruning can fail after data transfer, so transfer percentage alone cannot establish guest success. Only a successful finish records that guest as successful; failure records a failed attempt.

Explicit resolved VMIDs give the expected total without another query. For all-guest mode, the existing read-only pvesh inventory helper counts local QEMU/LXC IDs after explicit exclusions, with a 30-second query timeout. This is labelled `total_source: inventory_snapshot`; it is a plan observed before vzdump resolves its own task list. Guest creation/migration, host defaults, hooks or task selection can change the actual work. An additional observed guest expands the expected set and marks `selection_changed: true`. Missing finish lines are never converted to invented successes or skips. Query failure leaves the total null and does not stop or broaden the backup. Existing only-running filtering still fails closed if its required inventory query fails.

The overview `4/5` means the fourth guest is active out of five expected guests. `completed` means guests with an observed final success/failure line, not successful guests alone. `succeeded` and `failed` separate the results. The guest table includes VMID, name, kind, last percent and observed outcome.

Overall percentage weights guests equally: `(finished guests + current VM percentage / 100) / expected guests * 100`. It describes guest work progress, not byte-weighted progress or time remaining. A failed guest counts as an attempted, finished item; job failure remains explicit. Current transfer 100% contributes at most 99.9% of its guest until an actual finish/failure. An unknown active percentage contributes zero and sets `progress_is_lower_bound`. Do not use progress percentage as a maintenance trigger.

## Container limitations

[Official LXC backup plugin](https://github.com/proxmox/pve-container/blob/master/src/PVE/VZDump/LXC.pm) delegates PBS file backups to proxmox-backup-client. Non-PBS archives can use tar, and suspend mode includes rsync phases. These paths do not supply the QEMU percentage/byte-target format.

[Official PBS upload writer](https://github.com/proxmox/proxmox-backup/blob/master/pbs-client/src/backup_writer.rs) provides per-archive totals, average speed and reused-data summaries after upload. Those summaries are not a live known-length VM transfer counter. The adapter therefore reports container percentage and rates as null during work, while still showing current guest, phase and confirmed completion. It does not invent a denominator, estimate progress from elapsed time, or count archive summaries as QEMU live bytes.

## Refresh-window rates

`LIVE.refresh_seconds` controls the periodic snapshot/heartbeat. At each snapshot, the logical processing rate is the increase in observed QEMU processed bytes divided by the actual elapsed monotonic time since the prior snapshot. It is shown in MiB/s (1 MiB = 1,048,576 bytes). The estimated write rate integrates the source write rate over the corresponding source elapsed interval, then averages the resulting byte estimate over the actual live refresh window. It remains an estimate because source rates and sizes are rounded.

Neither value measures exact network traffic. Deduplication, compression, reuse, buffering and sparse blocks make network bytes different from logical work. If no new recognized progress sample arrives during a refresh, rates are null, rather than replaying an old speed or claiming zero throughput. `rate_window_seconds` and `rate_sample_age_seconds` expose the measurement interval and freshness. A burst after a silent interval can produce a bursty observation-based rate. Container work is not included in these logical QEMU byte counters. The last observed per-guest source read/write rates are available in guest attributes for comparison; they are not the refresh average.

## Output and testing limits

Quiet vzdump output, early failure, unsupported formats or missing lifecycle lines can leave counts/percentages incomplete. Logs still preserve the original output. A command with rc=0 but incomplete observed guest results has live status `incomplete`; the original app exit code and existing completion message remain governed by vzdump's actual rc. These are deliberately different facts.

Offline tests use synthetic transcripts matching the reviewed formatting code, chunked streams, fake clocks, fake publisher dependencies and harmless Python children. No live Proxmox/PBS or MQTT/HA system was contacted. Confirm the included dashboard against an actual non-production backup on the PVE versions you deploy.
