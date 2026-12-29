#!/usr/bin/env bash
# Run from the extracted release to add Compound Design to the current user's app menu.
set -euo pipefail

app_dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"
if [[ ! -x "$app_dir/bin/compound-design" ]]; then
  printf 'Run this script from the extracted Compound Design release.\n' >&2
  exit 1
fi

data_dir="${XDG_DATA_HOME:-$HOME/.local/share}"
app_id=design.compound
for icon in "$app_dir"/icons/*.png; do
  size="${icon##*/}"
  size="${size%.png}"
  icon_dir="$data_dir/icons/hicolor/${size}x${size}/apps"
  mkdir -p "$icon_dir"
  install -m644 "$icon" "$icon_dir/$app_id.png"
done
touch "$data_dir/icons/hicolor"

# Exec is parsed first as a desktop-entry string, then as a quoted argument.
exec_path="$(printf '%s' "$app_dir/bin/compound-design" | sed -e 's/[\\`"$]/\\&/g' -e 's/%/%%/g' -e 's/\\/\\\\/g')"
exec_path="${exec_path//$'\n'/\\n}"
exec_path="${exec_path//$'\r'/\\r}"
exec_path="${exec_path//$'\t'/\\t}"
mkdir -p "$data_dir/applications"
cat > "$data_dir/applications/$app_id.desktop" <<ENTRY
[Desktop Entry]
Type=Application
Name=Compound Design
Exec="$exec_path"
Icon=$app_id
StartupWMClass=$app_id
Terminal=false
Categories=Graphics;
ENTRY

printf 'Compound Design was added to your app menu.\n'
if [[ -n "${DISPLAY:-}" && -z "${WAYLAND_DISPLAY:-}" ]] \
  && ! PATH="$PATH:/usr/sbin:/sbin" ldconfig -p 2>/dev/null | grep -F 'libxkbcommon-x11.so.0 ' >/dev/null; then
  printf 'X11 needs libxkbcommon-x11.so.0. On Debian or Ubuntu, install libxkbcommon-x11-0 before launching Compound Design.\n' >&2
fi
