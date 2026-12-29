#!/usr/bin/env bash
set -euo pipefail

native="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bash package-licenses.sh <package-directory>}"
mkdir -p "$dest/licenses"
install -m644 "$native/../../LICENSE" "$native/crates/compound-design-shaders/data/LICENSE-paper-shaders" "$dest/"
install -m644 "$native/notices/LICENSE-rune" "$native/notices/LICENSE-rune-text" "$dest/licenses/"
install -m644 "$native/../site/public/fonts/allo-license.txt" "$dest/licenses/"
for notice in \
  apps/compound-design/fonts/OFL.txt \
  apps/compound-design/fonts/SheetInterfaceCJK-OFL.txt \
  crates/compound-design-kits/LICENSE-bundled.txt \
  apps/compound-design/icons/agents/README.md \
  apps/compound-design/icons/agents/LICENSE-Devicon \
  apps/compound-design/icons/agents/LICENSE-LobeHub \
  crates/compound-design-icons/data/LICENSE-hugeicons.md \
  crates/compound-design-icons/data/LICENSE-lucide \
  crates/compound-design-icons/data/LICENSE-phosphor \
  crates/compound-design-render/fonts/OFL.txt \
  vendor/grafta-figfile/LICENSE
do
  mkdir -p "$dest/licenses/${notice%/*}"
  install -m644 "$native/$notice" "$dest/licenses/$notice"
done
