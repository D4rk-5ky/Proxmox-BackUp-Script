# Release verification — 0.0.9

Date: 2026-11-30. Prerelease based on cleaned Next commit `ad58faed4204b2d33297968b0a05091b6032956d`; exactly one patch step from 0.0.8. No application behavior changed; only version metadata, release documentation and packaging evidence changed.

## Performed checks

- 87 existing offline unit tests passed on Python 3.11.18 in an isolated Debian 12 filesystem with networking disabled. Existing mocked tests use harmless child commands; no live backup/service was accessed.
- The unmodified `build.py` produced a native x86-64 PyInstaller onedir bundle. Resolved dependencies and the verified official image digest are in BUILD_INFO.json. Build paths are generic /src, /out and /usr/local.
- Frozen --help and --version passed. A network-disabled frozen dry-run using the complete example config, explicit dummy storage/guest, disabled notifications and a fake vzdump returned zero without invoking that fake backup command. Runtime smoke logs are private work files, not release assets.
- All 92 generated bundle files plus 638 decompressed Python members / 18,205 code objects were scanned for the original private identities/build directory and current workstation username; no matches. Public dependency attribution is retained. No historical .pyc cache is included. Required runtime Python bytecode remains inside the executable distribution.
- ELF version inspection found maximum required GLIBC symbol 2.35; the conservative supported baseline is the tested Debian 12/glibc 2.36 environment. This is not certification of every distribution or Proxmox version.
- Archive packaging verifies safe relative member names, complete file coverage, executable modes, bytes, ZIP CRC, and SHA-256 manifests. Both archives are extracted and compared to their input trees. The extracted binary is rechecked with --help/--version and its embedded privacy scan; the extracted source is checked for syntax and version.
- All original 0.0.8 file paths are retained. Application/test source bytes remain unchanged except pbs_backup/__init__.py's version. The previous manifests/verification are retained under provenance/releases/0.0.8. The active prior-source manifest refers to the exact cleaned Git parent, not an unavailable original ZIP. Root release checksums cover the source tree excluding themselves.

## Limits

No live Proxmox/PBS backup or restore, MQTT broker/TLS delivery, mail routing or Home Assistant execution was tested. x86-64 Linux only; ARM and older glibc are unsupported. The complete executable directory including _internal is required. Real config.toml remains external. Old GitHub pull-request refs/cached objects from the earlier privacy cleanup are outside this release's reach and were not removed.
