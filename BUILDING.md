# Build the Linux executable in a Python 3 virtual environment

Run these commands from the project directory on Linux with the same CPU architecture as the target. For the included x86-64 bundle, use Debian 12 / glibc 2.36 or a compatible build environment no newer than the target. Python 3.11 is the tested build interpreter. The target still needs Proxmox tools; the bundle supplies Python and its dependencies.

## Install build prerequisites

On Debian/Proxmox, install missing system prerequisites using the system package manager:

```bash
sudo apt-get update
sudo apt-get install python3 python3-venv python3-pip binutils
```

These are operating-system packages, not pip dependencies. Do not install the Python packages into the host's system Python. PyInstaller needs binutils for native binary inspection.

## Create and activate the venv

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r dependencies.txt
python -m pip check
```

`dependencies.txt` includes Paho MQTT, PyInstaller and Tomli; pip resolves their transitive dependencies. Tomli is collected even on Python versions with built-in TOML support. `requirements.txt` remains the runtime-only list, and `requirements-build.txt` forwards to `dependencies.txt` for existing build callers.

## Test and build

```bash
python -B -m unittest discover -s tests -v
python build.py --help
python build.py --version
python build.py --output-dir dist --work-dir build
./dist/pbs-backup/pbs-backup --help
./dist/pbs-backup/pbs-backup --version
```

The existing builder creates an onedir bundle at `dist/pbs-backup/` and cleans its temporary work subdirectory on exit. It refuses to overwrite an existing bundle because it might contain private deployment settings. For another build, use a fresh output directory, such as `--output-dir dist-rebuild`; inspect any old bundle before removing it. Do not run a real backup as a build test.

Keep the entire `pbs-backup/` directory, including `_internal/`, together. The builder copies only public deployment files and does not include `.venv/`, private `config.toml`, source Git metadata or real logs.

## Package the tested executable

For version 0.0.11 on x86-64 Linux:

```bash
mkdir -p binaries
tar -C dist -czf binaries/Proxmox-BackUp-Script-0.0.11-linux-x86_64.tar.gz pbs-backup
(cd binaries && sha256sum Proxmox-BackUp-Script-*-linux-x86_64.tar.gz > SHA256SUMS)
deactivate
```

Only the finished archive and checksum belong in `binaries/`. `.venv/`, `venv/`, `.build-venv/`, `build/`, `dist/`, alternate `dist-*/` directories, specs, caches and logs are ignored. They are not source files and must not be force-added. Build metadata and test limits for the supplied archive are recorded in `BUILD_INFO.json` and `VERIFICATION.md`.

## Download and use the supplied bundle

The Next branch contains [the 0.0.11 executable archive](binaries/Proxmox-BackUp-Script-0.0.11-linux-x86_64.tar.gz) and [its checksum](binaries/SHA256SUMS). Download both files, then:

```bash
sha256sum -c SHA256SUMS --ignore-missing
tar -xzf Proxmox-BackUp-Script-0.0.11-linux-x86_64.tar.gz
cd pbs-backup
./pbs-backup --help
./pbs-backup --version
cp -n config.example.toml config.toml
chmod 600 config.toml
```

Configure the private TOML before running `sudo ./pbs-backup` on a suitable Proxmox host. The template enables dry-run and leaves required destinations empty. Follow the README for all settings. Live backup/restore and notification delivery need non-production testing before deployment. Review the full liability disclaimer in README.md and LEGAL.md.
