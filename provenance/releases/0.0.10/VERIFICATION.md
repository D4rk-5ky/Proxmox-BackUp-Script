# Verification — 0.0.10

Date: 2026-12-02. Based on cleaned Next commit `4538cdcff536914141fee233e8feb84936da723c`. One patch increment from 0.0.9. Backup/runtime behavior is unchanged; the builder diagnostic now points to the new dependency list and build guide.

## Checks performed

- Created a fresh Python 3.11.18 venv at /src/.venv in an isolated Debian 12 filesystem. System site packages are not inherited. Installed dependencies.txt and confirmed `pip check` reports no broken requirements. The old requirements-build.txt alias also resolves successfully without network access after installation.
- Ran the documented existing test suite in that venv with networking disabled: **87 tests passed**. Built using `python build.py --output-dir dist --work-dir build`. The temporary build parent contains no remaining scratch directories.
- The native Linux x86-64 executable passes --help/--version. A network-disabled dry-run with a fake vzdump, explicit dummy storage/guest and disabled notifications returned zero without invoking the backup command.
- Privacy inspection covered 92 generated bundle files, 659 decompressed Python members and 18536 code objects. No known original private identity/build path or current workstation username was found. Generic /src paths and public third-party attribution are retained. Required bundled runtime bytecode is not a historical project cache.
- Maximum required GLIBC symbol: 2.35. Supported baseline remains the tested Debian 12 / glibc 2.36 environment. No ARM or older-glibc claim.
- Git ignore checks cover .venv/, venv/, .build-venv/, build/, dist/ and dist-*/. The source manifest and staged file inventory exclude those directories, .git, caches, specs, private settings and logs. Only the tested executable archive and its checksum are included under binaries/.
- Archive verification checks names, full file coverage, bytes, modes, gzip/tar extraction, source ZIP CRC and SHA-256. The extracted executable is checked again with --help/--version. No source path from 0.0.9 is removed; previous build/verification/manifests are preserved under provenance/releases/0.0.9.

## Limits

No live Proxmox/PBS backup or restore, MQTT/TLS, email routing or Home Assistant delivery was tested. Install the entire executable folder and review/configure its external config.toml before running on a non-production Proxmox host. BUILD_INFO.json records dependency versions and the isolated build image. Old PR refs/caches retaining pre-cleanup history are outside this build update.
