# Release verification — 0.0.8

Date: 2026-11-23. Environment: Linux, Python 3.14.4. This advances exactly one patch from 0.0.7; next is 0.0.9. The version rollover remains 0.0.99 → 0.1.0.

## Reviewed inputs and online source

The existing project, previous workflow records, supplied syncerate-mqtt-template live publisher, examples, lifecycle tests and dashboard were reviewed. The attached upgrade prompt was treated as reference content, not authorization to migrate completion reporting. Template archive/module hashes and adaptation scope are recorded in provenance/live-template.json.

Official Proxmox QEMU backup, vzdump lifecycle/selection, LXC backup and PBS upload-writer code was inspected online. PROXMOX_OUTPUT.md links to the exact reviewed files and explains which measurements are supported. Home Assistant's current MQTT sensor/discovery documentation and Paho's 1.6.1 publish interface were also checked. These are source reviews, not execution on installed PVE/HA versions.

## Automated checks performed

- All **87 offline regression tests pass**, including the original 60 and 27 progress/live tests. Tests run without root/PVE/broker/email services, using mocks, fake Paho dependencies and harmless local Python children.
- All **13 Python sources compile in memory**: launcher, eight package sources, builder and three test files. All also pass Python 3.9 grammar parsing. Only Python 3.14.4 was actually executed; grammar checks do not establish runtime compatibility on older versions.
- App and builder --help/--version succeed from another directory with site-packages disabled; both expose 0.0.8. Missing config fails safely with exit 2. The private live worker is dispatched before app parsing, logs, root checks or backup work.
- The **56 public app CLI spellings** are present in README, code map and configuration comments. All **43 TOML settings** match CONFIG_SECTIONS exactly. Every **145 function definitions** across app/build/tests are mapped, including nested callbacks/helpers. All local Markdown links resolve. The complete supplied disclaimer remains in README; LEGAL.md is unchanged.
- **26 isolated Git ignore checks** confirm inclusion of public application files and exclusion of private config variants, TOML variants, logs, bytecode, build output, environments and temporary files. No user repository was staged or modified.

## Progress and lifecycle evidence

The tests cover fourth-of-five guest overview, equal guest weighting, explicit/inventory/unknown totals, unexpected inventory additions, failures before start and after transfer 100%, successful/failed terminal counts, split chunks/carriage returns/final fragments, decimal/binary units, incremental targets, compact durations, regressing counters, bounded text and detached snapshots.

Fake-clock tests verify the actual refresh-window calculation: logical processed-byte deltas and integrated rounded write-rate estimates are divided by actual elapsed monotonic time. No new recognized sample yields null rate. Container/unrecognized/quiet output does not invent percentages or byte counters. Dry-run and interrupted states remain distinct, and rc=0 without observed coverage yields live incomplete rather than fabricated guest success.

Live tests cover strict TOML/negative CLI flags, disabled/master/dry-run gating, reuse of resolved selection, nonfatal optional inventory failure, unchanged backup argv, stable identities, topic conflicts, discovery/expiry, non-retained state, retained real results, no retained preview result, independent heartbeat, local telemetry locks and cleanup after thread-start failure. Existing root/tool/Paho/selection/timeout guards continue to pass.

The actual launcher worker is tested with a temporary fake Paho package that captures stdin messages to a local file. Credentials are absent from publisher argv and discovery/state data. A real stalled fake publisher is killed/reaped on batch timeout and after bounded final drain. Frozen dispatch and inherited verified TLS configuration are checked with mocks. The actual app-to-stream-to-parser-to-publisher path is exercised with a harmless Python child emitting a synthetic backup-format transcript and returning 7; final live failure and original completion rc=7 are preserved. Interrupt finalization re-raises the original interruption and closes telemetry.

The existing build_vzdump_cmd function is AST-identical to the supplied implementation. Completion transport/recipient handling in notifications.py, logging_utils.py, dependency files, LEGAL.md and historical ORIGINAL_MANIFEST.json remain byte-identical. Both existing completion YAML files are identical; their parsed actions/guards are unchanged from the supplied canonical automation. Their version comments change only.

## Home Assistant checks

Both completion examples and the new live dashboard parse as YAML. **75 native-Jinja guard cases** retain strict success/failure/preview distinctions and success-only maintenance requests. **29 embedded YAML templates** compile. All **16 live discovery value templates** evaluate against actual parser snapshots; all dashboard entity references match the configured pve1_backup discovery IDs. The Markdown guest table renders for both live and retained-result views. Long current-item/phase sensor states are capped at 255 characters; full observations remain in attributes.

These checks use installed PyYAML and Jinja2, not Home Assistant's actual template/action engine. No HA/Pushover service call or maintenance command was sent.

## Source package and preservation

The final ZIP contains **39 files**. All **29 prior 0.0.7 paths** are retained, plus ten new files for progress/live code, tests, guides/dashboard, research, examples and provenance. Against the user's initial 0.0.6 ZIP, all **26 original non-cache paths** remain; only its six supplied .pyc files remain intentionally excluded. No necessary original file is removed.

The active PREVIOUS_RELEASE_MANIFEST.json records the actual 0.0.7 ZIP hash and every prior file's size/hash/update status. Its earlier active manifest/checksum records are preserved under provenance/releases/0.0.7/. Existing supplied-0.0.6 provenance remains unchanged. ORIGINAL_MANIFEST.json is historical evidence and is not represented as a new verification of unavailable earlier sources.

The final ZIP is CRC-checked and compared file-for-file/byte-for-byte with the release directory. Unique safe relative paths, correct root directory, executable modes and complete release SHA-256 coverage are verified. It is extracted fresh, all internal checksums checked, and the full test suite, compilation, CLI/config/documentation/Git/YAML/template checks rerun against the extracted files. Every input manifest status is compared with final bytes. The external ZIP .sha256 covers the entire archive; these are integrity checks, not signatures.

No private config.toml, bytecode, __pycache__, runtime logs/lock files, build cache/output, virtual environment or temporary files are included. examples/live-payloads.json is explicitly labelled synthetic data generated by the actual parser; it is not a real job result or evidence of broker delivery.

## What could not be fully tested

No live Proxmox/PBS backup or restore, PVE version-specific output, guest interruption/migration, storage permissions, actual network throughput, MQTT/TLS broker session, HA discovery/dashboard runtime, Pushover, email relay/inbox or downstream verify/GC listener was tested. Container file backup percentage is unsupported when the source output has no usable live denominator; it intentionally stays unknown. All-guest counts are inventory snapshots, not a promise that host defaults/hooks cannot alter work.

Native PyInstaller compilation was not performed because PyInstaller is unavailable. The real builder refuses safely with exit 2 before creating output. Offline build tests check dependencies, refusal to overwrite private deployments, copying of the new research/Home Assistant files, and cleanup/failure behavior. Module collection and frozen worker dispatch are checked without producing a native binary. Other Python runtime versions and platforms were not executed.

Existing operational limits remain: the backup timeout kills/reaps only the direct child, so PVE workers may continue; completion MQTT timeout does not bound its DNS/connect; local sendmail acceptance is not inbox delivery; preflight can stop before notification; logs are not rotated; retained/duplicate completion successes can replay maintenance. The separate live batch timeout includes network establishment, but final live delivery is best effort and may be cancelled after broker receipt. Idle expiry and an older retained result must not be mistaken for current success. Disk exhaustion, kernel I/O stalls and process-tree cancellation were not tested.
