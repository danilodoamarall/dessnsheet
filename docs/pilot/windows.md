# Windows pilot 2

The desktop app is 2.0.0. The installer identifies this pilot as 2.0.0.2. It uses
the current user's Start menu and uninstall registry, installs to
`%LOCALAPPDATA%\Programs\Compound Design Pilot`, and keeps the original portable
installation separate. Only files in the packaging manifest are removed on
uninstall. The library under `%APPDATA%\Compound Design` and agent settings
remain available. Close running copies and connected agents before updating.
Use only one edition at a time with a given library.

## First launch

A new profile uses the system's primary supported language. The welcome screen
offers appearance settings and an optional agent connection. Detection reads
known local paths. It never runs an agent. An explicit click configures the
selected client. VS Code and GitHub Copilot use the same configuration.
Fresh installations with no existing server configuration prefer the bundled
launcher. Restart the selected client to reload its configuration.

Home offers four editable examples. Each press creates a new document in the
current library or project. Examples contain fictional data and work offline.
Their buttons and charts are design elements without a live backend.

## Build locally

Use Windows x64, the Rust version in `apps/native/rust-toolchain.toml`, Node 24,
Python 3.11 or newer, Git and NSIS 3.13. Build in a fresh output directory.
No GitHub Actions job or signing service is used by the following steps.

```powershell
cd extensions/browser-capture
npm ci
npm run build
cd ../../apps/native
cargo fetch --locked
cargo test --workspace --locked
cargo build --locked --bin compound-design --bin compound-design-mcp
python scripts/smoke-pilot.py target/debug/compound-design.exe target/first-use
cargo build --locked --release --bin compound-design --bin compound-design-mcp
python scripts/package-windows.py --output target/pilot-2
```

The smoke script needs Rune's debug or tooling-enabled build. It uses an
isolated profile, checks the generated Codex connection by invoking its actual
launcher and database arguments, verifies that a separate client's file is
unchanged, and checks five independent documents including a second dashboard.
Do not pass the regular release binary to the headless test.

The packager accepts `--makensis` and `--binaries` for custom paths. It checks
PE architecture and the Visual C++ runtime dependency, rebuilds notices from
checksum-verified Cargo archives, and generates an installer, a portable ZIP and
SHA256SUMS.txt. Check for missing notices in the build summary.

## Installer validation

Run in a disposable Windows test account with no existing pilot registration.
The script refuses an existing test folder or shortcut. It installs silently,
checks every installed file against the ZIP, tests rollback and uninstall
refusal with a locked file, reinstalls, and verifies that uninstall preserves
a user-created sentinel.

```powershell
./scripts/check-windows-pilot.ps1 -Artifacts target/pilot-2 -TestRoot "$env:TEMP\compound-install-qa"
```

Manually verify the welcome screens and create a copy of each example. Confirm
that the optional agent can edit one and export PNG. Verify other platforms
separately. This pilot has no trusted publisher signature. Never disable a
security policy to install it.
