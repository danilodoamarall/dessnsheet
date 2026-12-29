#!/usr/bin/env bash
# Lays out the Linux release folder. In-app updates need the app at bin/compound-design beside install.json,
# and replace the folder whole.
set -euo pipefail

target="${1:?usage: package-linux.sh <cargo-target-dir> <package-directory>}"
dest="${2:?usage: package-linux.sh <cargo-target-dir> <package-directory>}"
native="$(cd "$(dirname "$0")/.." && pwd)"

mkdir -p "$dest/bin"
install -m755 "$target/compound-design" "$dest/bin/compound-design"
# `compound-design-mcp` runs `compound-design mcp`: one copy of the engine in the folder.
install -m755 "$target/compound-design-mcp-launcher" "$dest/bin/compound-design-mcp"
# Where both were before 1.0.5. Desktop entries and agent configs still name these.
ln -sfn bin/compound-design "$dest/compound-design"
ln -sfn bin/compound-design-mcp "$dest/compound-design-mcp"
install -m644 "$native/scripts/linux-install.json" "$dest/install.json"
install -m644 "$native/apps/compound-design/icons/icon.png" "$dest/compound-design.png"
cp -R "$native/apps/compound-design/icons/linux" "$dest/icons"
install -m755 "$native/scripts/install-linux-desktop.sh" "$dest/install-desktop.sh"
bash "$native/scripts/package-licenses.sh" "$dest"
bash "$native/scripts/list-files.sh" "$dest"
