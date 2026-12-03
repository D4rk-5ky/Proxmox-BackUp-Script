# Versioning and complete change record

## Privacy-only history cleanup — 2026-11-26

This is not a new application release. Historical versions, messages, dates and
merge relationships are preserved. Owner metadata uses the verified public
GitHub noreply identity; generated Python bytecode is removed from history.
Documentation uses fictional broker/user/path/time examples. Private-config,
cache, log and build ignore rules are repaired, and each current-tree
RELEASE_MANIFEST.sha256 is recalculated. Original source and behavior, the code
map, and historical provenance records remain unchanged. The separate audit
deliverables record the original-to-cleaned commit map and verification.

This is the canonical versioning.md document, named `VERSIONING.md`. Keep history here; `README.md` describes current usage only.

## Release rules

Every created release advances exactly one patch step. Starting with `major.minor.patch`, increment patch by one while it is below 99. At 99, increment minor and reset patch to zero: **0.0.99 → 0.1.0**, never 0.0.100. The current release is 0.0.11; the next release is 0.0.12. Keep `VERSION`, `pbs_backup.__version__`, this record, verification, and ZIP name consistent. Update CLI/config examples and the code map for every changed option/function. Do not create intermediate numbered releases for working edits.

## 0.0.11 — 2026-12-03

- Merge the cleaned main branch into Next with both parent histories preserved. Regenerate RELEASE_MANIFEST.sha256 from the merged files to resolve its sole merge conflict. The merge itself preserves the complete 0.0.10 source tree.
- Retain the Python 3 venv build guide, dependencies.txt, compatible requirements-build.txt alias and temporary-directory ignore rules. Update current download/package instructions for 0.0.11 and make checksum commands work when only the current archive is downloaded.
- Advance the version exactly one patch and rebuild the native Linux x86-64 onedir executable in a fresh isolated Python 3.11 venv on Debian 12. Preserve application behavior and all functions; run the existing offline tests, executable checks and privacy inspection before publishing to Next.
- Retain the 0.0.10 executable and preserve its build metadata, verification and manifests under provenance/releases/0.0.10. Add the new tested executable archive, update current checksums and exclude the venv and temporary build directories. Historical tags and main are unchanged.

## 0.0.10 — 2026-12-02

- Add dependencies.txt with the complete Python venv build dependencies: Paho MQTT, PyInstaller and unconditional Tomli. Keep requirements-build.txt as a compatibility alias and requirements.txt for runtime-only installs.
- Add BUILDING.md with Debian prerequisites, Python 3 venv activation, installation, pip check, existing offline tests, native build, archive/checksum and deployment commands. Update the README and code map to use these steps.
- Extend .gitignore for .venv/, venv/ and alternate dist-*/ build output; preserve existing cache, build, dist, .build-venv and private-config exclusions. Update only the builder's missing-dependency diagnostic to point at dependencies.txt and BUILDING.md; backup/runtime behavior is unchanged.
- Build the native Linux x86-64 onedir executable in a fresh isolated Python 3.11 venv on Debian 12. Track only the verified complete executable archive and checksum under binaries/; exclude the venv and temporary build/output directories from committed source.
- Advance the version exactly one patch, preserve previous manifests/verification/build metadata under provenance/releases/0.0.9, and regenerate current verification and checksums. Publish the successful result to Next without altering historical release tags.

## 0.0.9 — 2026-11-30

- Publish a prerelease from the cleaned Next history with a native Linux x86-64 PyInstaller onedir executable archive and the complete runnable source archive. Keep the existing build.py workflow and all backup, selection, notification, authentication and safety behavior unchanged.
- Advance VERSION and the package version by one patch; update current-use README, automation version comments, verification and the function/command map. Retain original disclaimers and every historical release record.
- Build in an isolated official Python 3.11 / Debian 12 environment using generic /src and /out paths. Keep private configuration, logs, Git metadata, historical bytecode and the private audit backup out of release assets. Record resolved build dependencies, image digest, checksums and validation limits.
- Preserve the previous release manifests and verification under provenance/releases/0.0.8; regenerate the current prior-source manifest and release checksums. No historical commit or release version is changed by this new release.

## 0.0.8 — 2026-11-23

- Review the supplied syncerate-mqtt-template live module, transport/lifecycle tests and dashboard, and inspect current official Proxmox QEMU, vzdump, LXC and PBS writer source online before implementing progress. Treat attached upgrade prompts as reference data, not a request to migrate completion reporting. Record source links and measurement limits in PROXMOX_OUTPUT.md and template hashes in provenance/live-template.json.
- Add pbs_backup/progress.py to assemble split/CR output, parse anchored guest lifecycle and QEMU progress lines, track expected/observed guest totals and success/failure rows, preserve unknown container/quiet-output values, and derive equally weighted guest progress. A 100% transfer does not imply successful cleanup; only terminal guest lines establish guest results. Source return codes remain authoritative for existing completion events.
- Add examples/live-payloads.json with snapshots generated by the real parser from clearly labelled synthetic source-format lines; no real backup or delivery is implied. Reuse the original severity classifier for live diagnostic tails, and cap long HA text sensor states while keeping full guest attributes.
- Add refresh-window logical processing MiB/s and estimated write MiB/s using observed bytes, source elapsed times/rates and actual monotonic snapshot intervals. Preserve null when no new samples exist, ignore regressing counters and expose sample freshness. Do not advertise exact network throughput or invent byte-weighted job completion.
- Extract backup.query_local_guests from the existing only-running path, reuse it for optional all-guest live counts, and validate local guest IDs. Required selection queries still fail closed; optional telemetry query failure leaves the total unknown. Do not replace all-guest argv with a frozen telemetry inventory.
- Add an optional observer parameter to the existing run_command_stream; feed decoded chunks after normal logging. Catch observer exceptions, warn and disable observation while preserving the child result, logs, selector deadlines and cleanup. Keep build_vzdump_cmd unchanged.
- Add pbs_backup/live.py adapting the supplied template's background/killable-worker transport and retained-discovery/non-retained-state/retained-real-result design for backup guests. Reuse existing broker/auth/QoS/TLS settings. Add 16 sensors, a per-identity telemetry-only flock, stable node/config IDs, whole-batch publish deadlines, heartbeat refresh, bounded final drain and explicit dry-run separation. Do not replace completion schemas, success policy, mail behavior or success-only maintenance triggers.
- Integrate optional monitoring after existing runtime/selection preflight. Finish/close it on normal/handled interruption paths while preserving actual backup return codes and timing of backup duration. Put the exact private worker hook before app parsing/preflight in the launcher, including frozen launches. Disabled monitoring does no live inventory/publisher work.
- Add nine LIVE TOML options and 12 positive/negative CLI spellings: enabled, refresh_seconds, topic_prefix, device_id, discovery, discovery_prefix, expire_after, publish_timeout and on_dry_run. Reuse strict parser validation. Update all 43 config settings, help, current-use README, complete function/command map and Home Assistant guides/dashboard. Preserve the original disclaimer verbatim.
- Keep existing Home Assistant completion automation semantics; only update its version comment in both matching original paths. Add independent live-dashboard.yaml and LIVE_PREVIEW.md with actual entity naming, safe discovery-only preview setup, idle expiry and last-result caveats. Update the existing builder/test to copy PROXMOX_OUTPUT.md; module collection already covers new package files. No new runtime dependency.
- Add offline tests for source-format chunks, early/late failures, counts, rates, stale/unknown values, config/master switches, unchanged argv, telemetry ownership, discovery/retention, fake actual worker stdin/frozen/TLS routing, stalled-process timeout/cancellation/reaping, and backup result preservation. Package the complete release with input/previous manifests and byte hashes; preserve every prior necessary file and exclude generated files. Exact checks and live/build limits are recorded in VERIFICATION.md.

## 0.0.7 — 2026-11-23

- Inspect all supplied source, tests, configuration, automation, documentation and provenance before edits. Baseline: 59 offline tests pass on Python 3.14.4. Create exactly one numbered release, from supplied 0.0.6 to 0.0.7.
- Add `build.py --version` using the existing package version constant; give builder help explicit defaults. Inspection exits before dependency/platform/output checks. Add an offline build inspection regression and make the launcher version assertion compare against VERSION rather than a hard-coded old value. Let build tests locate the adjacent package when discovered from another directory. Keep VERSION and the package constant at 0.0.7.
- Keep application execution modules unchanged apart from package version metadata. Preserve selection, validation, privilege/tool/Paho guards, preview non-execution, notification policies, verified TLS behavior, logging and direct-child timeout behavior. Do not add flags that disable existing safeguards.
- Update the root `Proxmox-PBS-backup-result.yaml` to match the supplied canonical `homeassistant/pbs-backup.yaml`, so previews use the same normal topic as the app. Preserve strict result guards, eight notification switches and success-only maintenance requests. Keep both original paths as identical current examples.
- Repair .gitignore to match its documented behavior: ignore case-insensitive config-prefixed paths and TOML except the root public example; ignore bytecode, runtime logs, build output/environments/specs, common caches and temporary files.
- Update current-usage README and function/command map, document builder inspection, saved boolean opt-ins and both automation paths, and retain the supplied disclaimer verbatim in README and LEGAL.md. Keep all 34 options in the fully commented TOML template. Remove current-usage claims about config.example.sh and pbs-backup.toml, which were absent from the supplied archive; do not invent their original contents. Preserve all prior version history here.
- Replace stale verification claims with checks performed for this release. Preserve ORIGINAL_MANIFEST.json as historical evidence and retain supplied manifest records under provenance/supplied-0.0.6. Generate PREVIOUS_RELEASE_MANIFEST.json from the actual supplied ZIP, including all file hashes and the explicit bytecode exclusions, and regenerate release checksums.
- Package every supplied non-cache file path, plus new provenance files; omit only the six supplied .pyc files and cache directories. Validate ZIP paths, CRC, file bytes, modes and hashes against the release and input manifests. No temporary files, private config, logs or build output are packaged. Live validation limits are recorded in VERIFICATION.md.

## 0.0.6 — 2026-09-25

- Add `-c` as an exact `--config` alias. Frozen applications resolve external config/logs beside the executable; source paths retain existing behavior.
- Add strict TOML MAIL.enabled (false), MQTT.enabled (true), and each channel's on_success (false), plus positive/negative CLI overrides. Enabled channels retain failure delivery; opted-in dry-run sends require the master switch and ignore on_success. Disabled MQTT no longer requires Paho/host/topic. Selection/root/tool/logging guards remain.
- Derive real-mail policy using explicit vzdump legacy-sendmail mode, empty recipients when disabled, and failure/always according to settings. Keep mailnotification as a validated compatibility assertion; contradictory settings fail. This requires notification-mode support (PVE 8.1+); preflight/launch/terminated-job email is not guaranteed.
- Publish dry-run on exactly the normal topic, with unchanged explicit preview markers and retain=false. Update and include the anonymous Home Assistant YAML: one status trigger, strict outcome guards, configurable Pushover/persistent JSON and success-only maintenance. MQTT.on_success must be true for success events to reach that automation.
- Add build.py and requirements-build.txt for native PyInstaller onedir builds collecting app, Paho MQTT and Tomli modules. Refuse existing destination bundles; isolate/clean temporary build work; copy only public deployment files. Keep private config/logs external. Ignore local build environment/spec files.
- Update all 34 commented settings in both preserved TOML examples, Bash overrides, current-usage README with original disclaimer, full function/command map, regression checks and manifests. Preserve every original/prior file path. No backup engine or speculative maintenance modules added.
- Verify offline notification matrices, frozen paths, build safeguards and native macOS packaging. Linux/PVE execution, actual backup/restore and live notification delivery remain target-host checks; details in VERIFICATION.md.

## 0.0.5 — 2026-09-25

### Module refactor

- Convert the original `pbs-backup` path to a thin executable launcher for the adjacent `pbs_backup` package. Add the standard `__init__.py` marker and centralize Python version metadata there. Deploy the launcher and package together; no application installer or new dependency is needed.
- Move `is_root` and `main` into `app.py`, keeping startup ordering, preflight gates, backup/preview orchestration and exit-code decisions together. Qualify notification calls and the Paho availability check through `notifications` so they use the module's shared state.
- Move `load_config`, `parse_args`, the TOML fallback import and `CONFIG_SECTIONS` into `cli.py`. Resolve `SCRIPT_DIR` to the package's parent so private config and relative logs stay beside the launcher, including from another working directory or a symlink.
- Move `resolve_selection`, `build_vzdump_cmd` and `run_command_stream` (including its nested `filter_errors`) into `backup.py`. Retain exact guest-selection, argv, streaming, error filtering, timeout and cleanup behavior.
- Move `mqtt_publish`, its callbacks, `publish_backup_status`, `dry_run_recipients`, `send_dry_run_email` and optional Paho import into `notifications.py`. Keep MQTT and email together because their approximately 180 lines of functions are a manageable shared responsibility. Preserve independent opt-ins, preview routing/retention/payload, local sendmail validation/submission and failure handling.
- Move `now_iso`, `ensure_dir`, `nonempty_file`, `build_log_paths`, `setup_logger`, `is_error_line` and `ERROR_LINE` into `logging_utils.py`. Reuse them from the other modules rather than introducing duplicated helpers or a general utility grab bag.
- Preserve all 17 top-level functions and three nested functions. Sixteen top-level function bodies are unchanged; main changes only notification name qualification. All 30 settings, optional flags, defaults, configuration examples, Git ignore rules and dependencies remain unchanged. No sync, verify, prune or garbage-collection functionality exists here, so no speculative modules are added.

### Documentation and verification

- Explain full-directory installation/update requirements and missing-package troubleshooting in README, keeping current usage and the original disclaimer. Add module sizes, ownership, dependency direction and grouping rationale to commented_code_map.md, with every function and command covered.
- Adapt all 46 existing regression tests to module imports and correctly scoped mocks; add real launcher/symlink and fresh package-import tests. Verify on Python 3.9 and 3.12, compare function ASTs, check Git inclusion of every new Python module, and validate the clean final archive against original and previous manifests.
- Retain all 16 prior-release file paths and both original paths. Add six package files for 22 total files. Update verification/provenance/checksums and version to 0.0.5. Live Proxmox/PBS and notification delivery remain untested; see VERIFICATION.md.

## 0.0.4 — 2026-09-24

- Add `config.example.toml` with all 30 settings and comments grouped into `[SELECTION]`, `[BACKUP]`, `[MAIL]`, `[LOGGING]`, and `[MQTT]`. Make private `config.toml` beside the real script the default; missing configuration fails with copy/edit guidance instead of using the example or a fallback. Existing files remain usable via `--config`.
- Reuse `load_config` to accept category names case-insensitively while keeping keys strict. Reject categories repeated with different casing to avoid ambiguous configuration merges. Existing lowercase categories remain accepted.
- Add `.gitignore` for case-insensitive `config*.*` names at any depth and all TOML files, with only root `config.example.toml` excepted. Ignore logs, bytecode, build caches, virtual environments and temporary files. Keep placeholder `pbs-backup.toml` and `config.example.sh` in the full ZIP; both are Git-ignored. Never package private `config.toml`.
- Document safe template copying, private config loading, every category/option, Git behavior for already tracked files, and all related commands. Update function/command maps and preserve the original vibe-coding disclaimer verbatim.
- Extend regression checks for category casing/equivalence, ambiguous duplicates, strict key casing, default-file selection and missing-file safety. Verify Git ignore rules in an isolated temporary repository. Update provenance, version and release checksums. Preserve all original and prior-release file paths.
- Keep log placement, error-only `.err`, independent opt-in dry-run MQTT/email, original backup defaults, preflight gates, TLS and timeout behavior unchanged. No new dependency. See `VERIFICATION.md` for results and live-testing limits.

## 0.0.3 — 2026-09-24

### Code changes

- Add independent `backup.dry_run_mqtt` and `backup.dry_run_email` TOML booleans and matching optional `--dry-run-mqtt`/`--dry-run-email` flags. Both default to false, are effective only during dry-run, and never enable dry-run themselves.
- Reuse `publish_backup_status` and the existing MQTT connection path for opted-in previews. Preview payloads have `status="dry-run"`, `rc=null`, `dry_run=true`, `backup_executed=false`, and `preview_rc`; real-backup payloads remain unchanged. Append `/dry-run` to the topic and force retain=false so preview publication does not overwrite the normal retained backup result.
- Add `dry_run_recipients` to validate comma-separated bare ASCII addresses or local aliases, reject missing/invalid recipients and control-character/header injection, and limit that validation to opted-in dry-run email. Normalize malformed-address exceptions across supported Python versions, including the older parser's empty-domain IndexError. Real-backup PVE mail recipient behavior is unchanged.
- Add `send_dry_run_email` using standard-library EmailMessage and the host sendmail-compatible service, found through PATH or `/usr/sbin/sendmail`. Submit via argv `-i -t` and stdin with a 30-second timeout, without shell execution or running vzdump. Subject/body state DRY-RUN and NO BACKUP EXECUTED. Include planned command and local log paths as text; do not attach config/log files or credentials. Local submission is not proof of inbox delivery.
- Reuse `mail.mailto` for preview email. Explicit dry-run email is independent of `mailnotification` and does not use PVE user-to-email resolution or notification targets. Real backup email stays with vzdump; no duplicate test email is generated during real runs.
- Attempt each requested dry-run channel independently after existing preflight/selection succeeds. Record individual outcomes, log failures to the existing .err handler, and return 3 for notification failure. Preserve preview rc if already nonzero. Keep normal backup return-code behavior unchanged when MQTT fails.
- Preserve default dry-run silence, root/vzdump/Paho gates, guest-selection checks, backup non-execution during dry-run, script-local logs, error-only .err, and existing timeout/TLS behavior. No new third-party dependency.

### Documentation and verification changes

- Update README usage, all option references, preview topic/payload, sendmail requirements, recipient limitations, outcome/exit semantics, and dry-run examples. Preserve the original vibe-coding disclaimer verbatim.
- Comment both new options in the complete TOML and retain/update the Bash override example. Update every function/command map, version record, provenance and file hashes.
- Extend offline tests for all four notification combinations, preview routing/retention/payload, unchanged real-run behavior, independent failure handling, email construction/submission, recipient validation, transport failures/timeouts, strict TOML types and optional CLI overrides.
- Package all 14 existing project files; no original or prior-release file is removed. Exclude caches, temporary files, runtime logs and configured secrets.

### Validation limits

Only isolated/mock notification tests were performed; no real email or MQTT message was sent. Live host mail routing/inbox delivery, broker behavior, and Proxmox/PBS backup/restore still need target-host checks. Exact results are in `VERIFICATION.md`.

## 0.0.2 — 2026-09-24

### Code changes

- Add automatic `pbs-backup.toml` loading beside the resolved script path and an optional `--config` selector. All 28 operational settings move into a fully commented file; existing flags remain optional overrides. Reuse the existing parser's types, choices, defaults, command builder, and safety validations.
- Add `load_config` and the `CONFIG_SECTIONS` mapping. Validate tables, unknown keys, exact boolean/integer types, lists, choices, and required values. Reject missing/unreadable/invalid config instead of falling back to a backup. Suppress syntax excerpts that might reveal credentials.
- Use standard-library `tomllib` on Python 3.11+ and optional `tomli` on Python 3.9/3.10. Add `requirements.txt`; missing TOML support produces an actionable error. Help/version still work without config or either dependency.
- Define precedence as CLI > TOML > built-in defaults. Interpret optional empty strings as unset and TOML backup timeout 0 as disabled. Resolve relative log paths beside the script and relative TOML CA paths beside the config. Config-file paths supplied on CLI are working-directory relative.
- Default logs to script-local `logs/`, created automatically. Move logger setup before runtime preflight so root/tool/guest-selection errors are saved. Abort before execution if logging initialization fails.
- Add a dedicated ERROR+ log handler for `.err`; refresh handlers on repeated in-process runs. Keep complete output in `.log` and only recognized child error-level lines in `.err`. Proxmox INFO/WARN output on stderr is not treated as an error.
- Add `is_error_line` and incremental `filter_errors` line assembly, recognizing ERROR/TASK ERROR/FATAL/CRITICAL prefixes with optional guest IDs/timestamps, split chunks, and final fragments. Preserve all other child diagnostics in `.log`. Add a nonzero-exit error summary even when child output has no explicit error label.
- Route wrapper/preflight/launch/timeout/MQTT errors through the error handler. Remove successful completion and general output from `.err`. Empty/missing error files produce `err_file: null` in MQTT.
- Add microseconds and PID to log names to distinguish concurrent runs. Protect subprocess cleanup with a nested finally even if flushing filtered error output fails.
- Preserve existing root/tool/Paho checks, backup defaults, no-MQTT dry-run behavior, subprocess timeout strategy, verified TLS, and backup-result exit semantics. The distributed TOML intentionally enables dry-run and leaves required destinations empty; users configure it before execution.

### Documentation and project changes

- Rewrite README around edit-TOML-and-run usage, all keys/defaults/optional flags, path rules, strict parsing, logging semantics, examples, exit codes, and testing limits.
- Include the complete original vibe-coding disclaimer and permission/no-warranty text directly in README while retaining `LEGAL.md` unchanged.
- Add the commented `pbs-backup.toml`; update and retain `config.example.sh` as an optional override example. Update every function/command explanation in `commented_code_map.md` and retain the prior version record.
- Expand regression checks for config-only startup, every setting, precedence, type/syntax errors, secret-safe diagnostics, path resolution, clean error logs, chunked error messages, and runtime errors. Update version, verification, provenance, and release manifests; package the full project without caches, secrets, runtime logs, or temporary files.

### Validation limits

No live Proxmox/PBS backup or restore, email delivery, or MQTT/TLS broker session is available here. See `VERIFICATION.md` for exact local results and preserved operational limits.

## 0.0.1 — 2026-09-24

Initial numbered release from the supplied, unversioned archive `Proxmox-BackUp-Script-Proxmox-BackUp-Script-Next.zip`. The source contains only `README.md` and `pbs-backup`; no earlier version is inferred.

### Code changes

- Add `__version__ = "0.0.1"`, `VERSION`, and `--version`; expand CLI flag explanations/defaults and correct storage-ID, bandwidth-unit, notes-template, MQTT/TLS, and timeout help.
- Dry-run preserves original preflight checks and logging but returns before MQTT publication; the final message states that no backup ran.
- Replace blocking line iteration with selector-driven byte reads and an incremental UTF-8 decoder. Silent output, fragments without newlines, and closed stdout no longer bypass the timeout. Invalid UTF-8 is replaced for display/logging rather than aborting the backup result.
- Use monotonic time for deadlines and backup duration. Apply the remaining deadline to subprocess exit waiting.
- Move subprocess launch inside command error handling so launch failures return 255 and reach the existing status-publication path. Always close the pipe and reap the direct subprocess, killing it if still running during cleanup. No process-group or Proxmox worker cancellation is added.
- Add `resolve_selection`, reusing the parser, existing command builder, and status flow. Explicit exclusions are applied locally; excluding every selected guest is an error. All-guest exclusions are emitted as one comma-separated `--exclude` value. Explicit commands include `--all 0` to prevent inherited all-guest selection.
- Implement `--only-running` with a read-only `pvesh get /cluster/resources --type vm --output-format json` query with a 30-second timeout. Filter local running QEMU/LXC guests and existing selections/exclusions; fail if empty or the query fails. Stop forwarding the unsupported flag to `vzdump`.
- Make `--all` and `--no-all` mutually exclusive. Reject `--vmid` with all-guest mode, missing VMIDs, empty exclusion arguments, and invalid guest IDs. Normalize numeric IDs before exclusion matching.
- Reject negative bandwidth, nonpositive timeouts, invalid MQTT ports, empty required strings, wildcard/NUL publish topics, TLS-only options without TLS, password without username, and log prefixes containing directory components. All checks precede backup execution.
- Correct MQTT disconnect reason extraction for Paho callback API v1 and v2.
- Preserve default all-guest selection, snapshot/zstd/zero-bandwidth settings, root/tool/Paho requirements, verified TLS behavior, MQTT defaults, combined `.err` logs, and backup exit status when MQTT publication fails.

### Project/documentation changes

- Rewrite README around the actual `pbs-backup` command, all flags/defaults/interactions, setup, examples, results, and current limitations; remove obsolete filename/storage/template examples and inaccurate dry-run/MQTT guarantees.
- Preserve the original disclaimer and permission/no-warranty text verbatim in `LEGAL.md` and link it from README.
- Add `config.example.sh` with every CLI option and commented alternatives; it defines a Bash array and does not execute a backup. It intentionally includes dry-run; application defaults are unchanged.
- Add `commented_code_map.md` covering every application/test function, CLI-to-command mapping, and supporting commands.
- Add 21 offline regression tests, release verification, and original-versus-release file manifests/checksums. Retain both original file paths. Package all release files without generated caches or temporary files.

### Verification limits

See `VERIFICATION.md`. No real Proxmox/PBS backup or restore, guest interruption/migration, or live MQTT/TLS delivery was tested on this macOS workspace. Only this version was created.
