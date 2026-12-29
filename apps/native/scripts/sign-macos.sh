#!/usr/bin/env bash
# Sign a same-run, prebuilt bundle on a fresh, protected macOS runner.
set -euo pipefail
set +x
umask 077
[[ "${RUNNER_ENVIRONMENT:-}" == github-hosted && "${RUNNER_OS:-}" == macOS ]] || {
  echo "Use the protected GitHub-hosted macOS signing job." >&2
  exit 1
}
: "${APPLE_TEAM_ID:?Missing APPLE_TEAM_ID}"
: "${APPLE_CERTIFICATE_SHA1:?Missing APPLE_CERTIFICATE_SHA1}"
: "${APPLE_CERTIFICATE_P12_BASE64:?Missing APPLE_CERTIFICATE_P12_BASE64}"
: "${APPLE_CERTIFICATE_PASSWORD:?Missing APPLE_CERTIFICATE_PASSWORD}"
: "${ASC_ISSUER_ID:?Missing ASC_ISSUER_ID}"
: "${ASC_KEY_ID:?Missing ASC_KEY_ID}"
: "${ASC_API_KEY_BASE64:?Missing ASC_API_KEY_BASE64}"
: "${VERSION:?Missing VERSION}"
case "$PLATFORM" in
  macos-arm64) arch=arm64 ;;
  macos-x64) arch=x86_64 ;;
  *) echo "Invalid macOS platform" >&2; exit 1 ;;
esac
[[ "$APPLE_CERTIFICATE_SHA1" =~ ^[A-F0-9]{40}$ && "$APPLE_TEAM_ID" =~ ^[A-Z0-9]{10}$ ]]

app="$GITHUB_WORKSPACE/candidate/Compound Design.app"
plist="$app/Contents/Info.plist"
[[ "$(plutil -extract CFBundleIdentifier raw "$plist")" == design.compound.desktop ]]
[[ "$(plutil -extract CFBundleExecutable raw "$plist")" == "Compound Design" ]]
[[ "$(plutil -extract CFBundleShortVersionString raw "$plist")" == "$VERSION" ]]
[[ "$(plutil -extract CFBundleVersion raw "$plist")" == "$VERSION" ]]
[[ -z "$(find "$app" -type l -print -quit)" ]]
[[ "$(find "$app/Contents/MacOS" -type f | wc -l)" -eq 2 ]]
helper="$app/Contents/MacOS/compound-design-mcp"
for binary in "$helper" "$app/Contents/MacOS/Compound Design"; do
  [[ "$(lipo -archs "$binary")" == "$arch" ]]
  # Upload/download artifacts do not preserve executable bits.
  chmod 755 "$binary"
done

work="$(mktemp -d "$RUNNER_TEMP/compound-sign.XXXXXXXX")"
keychain="$work/signing.keychain-db"
mount="$work/check"
mounted=false
cleanup() {
  security delete-keychain "$keychain" >/dev/null 2>&1 || true
  rm -f "$work/identity.p12" "$work/notary.p8"
  if [[ "$mounted" == true ]]; then
    hdiutil detach -quiet -force "$mount" || return 1
  fi
  rm -rf -- "$work"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
printf '%s' "$APPLE_CERTIFICATE_P12_BASE64" | /usr/bin/base64 -D > "$work/identity.p12"
printf '%s' "$ASC_API_KEY_BASE64" | /usr/bin/base64 -D > "$work/notary.p8"
unset APPLE_CERTIFICATE_P12_BASE64 ASC_API_KEY_BASE64
password="$(openssl rand -hex 32)"
security create-keychain -p "$password" "$keychain"
security set-keychain-settings -lut 7200 "$keychain"
security unlock-keychain -p "$password" "$keychain"
security import "$work/identity.p12" -k "$keychain" -P "$APPLE_CERTIFICATE_PASSWORD" -T /usr/bin/codesign
unset APPLE_CERTIFICATE_PASSWORD
rm -f "$work/identity.p12"
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$password" "$keychain" >/dev/null
unset password
security find-identity -v -p codesigning "$keychain" |
  grep -F "$APPLE_CERTIFICATE_SHA1" | grep -F 'Developer ID Application:' | grep -F "($APPLE_TEAM_ID)" >/dev/null

sign() {
  codesign --keychain "$keychain" --force --timestamp --sign "$APPLE_CERTIFICATE_SHA1" "$@"
}
verify_signature() {
  local details
  codesign --verify --strict --verbose=2 "$1"
  details="$(codesign --display --verbose=4 "$1" 2>&1)"
  grep -q '^Authority=Developer ID Application:' <<< "$details"
  grep -Fxq "TeamIdentifier=$APPLE_TEAM_ID" <<< "$details"
  grep -q '^Timestamp=' <<< "$details"
  if [[ "$2" == executable ]]; then
    grep -Eq 'flags=.*runtime' <<< "$details"
  fi
}
notarize() {
  xcrun notarytool submit "$1" --wait --timeout 30m --output-format plist \
    --key "$work/notary.p8" --key-id "$ASC_KEY_ID" --issuer "$ASC_ISSUER_ID" > "$work/result.plist"
  [[ "$(plutil -extract status raw "$work/result.plist")" == Accepted ]] || {
    echo "Apple did not accept submission $(plutil -extract id raw "$work/result.plist")." >&2
    exit 1
  }
  xcrun stapler staple "$2"
  xcrun stapler validate "$2"
}

# Sign inside out. Never use --deep to choose code for signing.
sign --options runtime "$helper"
sign --options runtime "$app"
verify_signature "$helper" executable
verify_signature "$app" executable
codesign --verify --deep --strict "$app"
ditto -c -k --keepParent "$app" "$work/submission.zip"
notarize "$work/submission.zip" "$app"
spctl --assess --type execute --verbose=2 "$app"

mkdir "$work/image" "$mount" "$GITHUB_WORKSPACE/out"
ditto "$app" "$work/image/Compound Design.app"
ln -s /Applications "$work/image/Applications"
dmg="$GITHUB_WORKSPACE/out/Compound-Design-$PLATFORM.dmg"
hdiutil create -quiet -format UDZO -volname "Compound Design" -srcfolder "$work/image" "$dmg"
sign --identifier design.compound.desktop.dmg "$dmg"
verify_signature "$dmg" image
notarize "$dmg" "$dmg"
codesign --verify --strict "$dmg"
spctl --assess --type open --context context:primary-signature --verbose=2 "$dmg"
hdiutil attach -quiet -readonly -nobrowse -mountpoint "$mount" "$dmg"
mounted=true
[[ "$(readlink "$mount/Applications")" == /Applications ]]
codesign --verify --deep --strict "$mount/Compound Design.app"
xcrun stapler validate "$mount/Compound Design.app"
spctl --assess --type execute --verbose=2 "$mount/Compound Design.app"
hdiutil detach -quiet "$mount"
mounted=false
