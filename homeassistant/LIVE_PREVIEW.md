# Live Proxmox backup preview

The live channel observes actual vzdump execution. It adds one Home Assistant MQTT device with 16 sensors, a per-guest results table and diagnostics. It reuses the existing broker, port, credentials, QoS and TLS settings. It has its own enable switch, topics and dry-run policy. The original completion automation is configured separately in README.md and pbs-backup.yaml.

## Enable and check discovery safely

Keep the complete application and package together. Configure the existing storage and MQTT settings in config.toml, then edit these existing sections (do not append duplicate tables):

```toml
[BACKUP]
dry_run = true

[LIVE]
enabled = true
device_id = "pve1_backup"
on_dry_run = true
refresh_seconds = 5
expire_after = 45
publish_timeout = 5
```

Keep MQTT.enabled=true and choose your real broker/topic settings. Run `sudo ./pbs-backup`. This deliberately previews without backing anything up. It checks discovery, state delivery and expected inventory counts; **it cannot demonstrate real VM percentage/rate without executing a backup**. The live status says dry-run, guest measurements stay unknown, and no retained real result is replaced. It does not enable the separate dry_run_mqtt/email test notifications.

For real execution, review the command, then set BACKUP.dry_run=false. Set LIVE.on_dry_run=false if future previews should be silent. Leave LIVE.enabled=true to observe actual backups. MQTT.on_success can stay false: it controls existing completion-success messages, not live state. The live device can show real success while the completion automation remains silent by policy.

Paste [live-dashboard.yaml](live-dashboard.yaml) as a manual Home Assistant dashboard card. It uses built-in entities, gauge and Markdown cards. With device_id=pve1_backup, suggested entity names start sensor.pbs_live_pve1_backup_. Confirm the assigned names in HA; collisions and manual renames can change them. For another identity, replace every pve1_backup occurrence in the card. An empty ID auto-generates a stable pbs_<hash> identity from the node and resolved config path; the app logs that identity/topic at startup.

## What the values mean

- Guest overview 4/5 means guest four is active out of five expected. Finished guests counts success/failure terminal lines; Successful and Failed distinguish them. At the end, overview shows finished/expected.
- Current VM transfer is the percentage emitted by the QEMU backup plugin. It is not assumed to cover later validation/cleanup/pruning. Only the actual guest finish confirms success.
- Overall guest progress weights guests equally, using finished attempts plus the current VM fraction. It is not weighted by disk size or predicted duration. Unknown current progress contributes a lower bound.
- Logical processing rate averages observed QEMU byte deltas over the actual refresh interval. Estimated write rate integrates the rounded source write rates. Both use MiB/s, not exact network throughput. Missing/newly silent samples display unknown.
- Container file backups do not provide the QEMU progress contract; their percentage/rates remain unknown until an observed finish establishes completion. All guest observations remain in status/last-result attributes.
- Total is a resolved explicit selection, or an all-guest inventory snapshot. The latter can differ after guest changes, host defaults or hooks. Unknown inventory leaves total unknown and the actual backup still proceeds.
- Live status incomplete with exit_code=0 means the command succeeded but observed guest results do not establish full coverage. The existing completion event and process exit code still report the real vzdump rc. Do not use either gauge or this retained live result to advance job chains.

See [PROXMOX_OUTPUT.md](../PROXMOX_OUTPUT.md) for the inspected official Proxmox code, calculations and parser limits.

## Topics, retention and stale state

With the example identity and default prefix:

```text
proxmox/backup/live/pve1_backup/state
proxmox/backup/live/pve1_backup/last_result
homeassistant/sensor/pbs_live_pve1_backup_<field>/config
```

State is non-retained. Discovery and the final real-run last_result are retained. A dry-run never publishes last_result. The completion event still uses exactly MQTT.topic and its existing schema/policy. No live packet uses that topic or requests verification/GC. If explicitly configured live topics conflict with the completion topic, the app warns and disables live telemetry for that invocation.

Live sensors expire after LIVE.expire_after seconds without state. Expiry is normal while idle; the dashboard then labels and displays the retained last real-run result. During a running job, missing heartbeats mean current status is unknown. Non-retained running state avoids replaying old running packets as fresh heartbeats. Discovery refreshes every 300 seconds during execution. Disabling/renaming discovery does not remove old retained discovery configurations automatically.

Publishing runs in a background daemon with killable subprocess batches. LIVE.publish_timeout bounds each batch, including connection/DNS; failed running batches retry at later refreshes. Final delivery is best effort: final drain waits at most one second, and cleanup can add up to 1.2 seconds. Broker receipt/HA rendering is not guaranteed. Live errors never replace backup exit status. Credentials go over private stdin, never publisher argv or logs.

A local per-identity lock in the configured log directory prevents concurrent observers from overwriting the same local identity. It locks telemetry only; vzdump still owns backup concurrency. A second observer skips telemetry and the existing backup behavior proceeds. Use distinct IDs for distinct simultaneous jobs, especially with different log directories/hosts. Lock files remain for safe reuse and are not packaged.

`--help` describes all LIVE flags, including positive/negative booleans. `--version` and builder `--version` expose the release. The complete config.example.toml lists every app option and default.

Official HA references: [MQTT discovery](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery), [MQTT sensors and expiry](https://www.home-assistant.io/integrations/sensor.mqtt/). This package supplies files only; no live HA configuration is installed. Offline tests are listed in VERIFICATION.md. Validate on a non-production backup first.
