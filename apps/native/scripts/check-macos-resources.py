#!/usr/bin/env python3
"""Inspect the macOS packaging sources without building or signing anything.

Run with Python 3.11+, PyYAML and Bash (Git for Windows is supported).
Only the JSON report is written to stdout. No Apple tools or keys are used.
"""

import json
import os
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tomllib
import zlib
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
NATIVE = SCRIPTS.parent
APP = NATIVE / "apps/compound-design"
ICONS = APP / "icons"
WORKFLOWS = NATIVE.parents[1] / ".github/workflows"
ARCHES = {"macos-arm64": "arm64", "macos-x64": "x86_64"}
SLOTS = {"icp4": 16, "icp5": 32, "icp6": 64, "ic07": 128, "ic08": 256, "ic09": 512,
         "ic10": 1024, "ic11": 32, "ic12": 64, "ic13": 256, "ic14": 512}


class CheckFailed(Exception):
    pass


def check(condition, message):
    if not condition:
        raise CheckFailed(message)


def read(path):
    return path.read_text(encoding="utf-8")


def bash_syntax():
    bash = shutil.which("bash")
    if os.name == "nt":
        git = shutil.which("git")
        check(git, "Git for Windows is required")
        bash = Path(git).resolve().parents[1] / "bin/bash.exe"
        check(bash.is_file(), "Git Bash is required")
    check(bash, "Bash is required")
    scripts = ["bundle-macos.sh", "sign-macos.sh", "package-licenses.sh"]
    for name in scripts:
        # Parse only, with no startup scripts and no output from the shell.
        result = subprocess.run([bash, "--noprofile", "--norc", "-n", "-s"], input=read(SCRIPTS / name),
                                env={k: v for k, v in os.environ.items() if k in ("PATH", "SystemRoot", "SYSTEMROOT")},
                                text=True, capture_output=True, timeout=20)
        check(result.returncode == 0 and not result.stderr.strip(), f"Bash syntax error in {name}")
    return len(scripts)


def plists(bundle, signing, version):
    match = re.search(r'^cat > "\$app/Contents/Info.plist" <<PLIST\n(.*?)\nPLIST$', bundle, re.M | re.S)
    check(match, "Missing release plist template")
    xml = match[1].replace("$version", version)
    check("$" not in xml, "Unresolved release plist substitution")
    release = plistlib.loads(xml.encode())
    dev = plistlib.loads((APP / "Info-Dev.plist").read_bytes())
    for data, suffix, name, executable, scheme in [
        (release, "", "Compound Design", "Compound Design", "compound-design"),
        (dev, ".dev", "Compound Design Dev", "compound-design", "compound-design-dev"),
    ]:
        identity = "design.compound.desktop" + suffix
        expected = {"CFBundleIdentifier": identity, "CFBundleName": name, "CFBundleDisplayName": name,
                    "CFBundleExecutable": executable, "CFBundlePackageType": "APPL", "CFBundleIconFile": "icon",
                    "LSMinimumSystemVersion": "13.0", "NSHighResolutionCapable": True,
                    "CFBundleURLTypes": [{"CFBundleURLName": identity + ".design", "CFBundleTypeRole": "Editor",
                                          "CFBundleURLSchemes": [scheme]}]}
        for key, value in expected.items():
            check(data.get(key) == value, f"{name} plist mismatch: {key}")
        check(f'cp "$target/compound-design" "$app/Contents/MacOS/{executable}"' in bundle,
              f"{name} executable is not copied")
    for key in ("CFBundleVersion", "CFBundleShortVersionString"):
        check(release.get(key) == version and f'plutil -extract {key} raw "$plist")" == "$VERSION"' in signing,
              f"Release version mismatch: {key}")
    check("Info-Dev.plist" in read(APP / "build.rs") and "design.compound.desktop.dev" in bundle,
          "Missing debug bundle identity")
    check(bundle.count('cp "$target/compound-design-mcp-launcher" "$app/Contents/MacOS/compound-design-mcp"') == 2,
          "Missing MCP launcher in a bundle")
    check(bundle.count('cp "$here/apps/compound-design/icons/icon.icns" "$app/Contents/Resources/icon.icns"') == 2,
          "Missing ICNS in a bundle")
    return {"release": release["CFBundleIdentifier"], "development": dev["CFBundleIdentifier"],
            "minimum_macos": release["LSMinimumSystemVersion"]}


def png(data, width, height):
    check(data.startswith(b"\x89PNG\r\n\x1a\n"), "Invalid PNG signature")
    offset, compressed, ended = 8, bytearray(), False
    channels = None
    while offset < len(data):
        size, tag = struct.unpack_from(">I4s", data, offset)
        end = offset + 8 + size
        check(end + 4 <= len(data), "Truncated PNG chunk")
        check(zlib.crc32(data[offset+4:end]) == struct.unpack_from(">I", data, end)[0], "Bad PNG checksum")
        payload = data[offset+8:end]
        if tag == b"IHDR":
            check(offset == 8 and size == 13, "Unexpected PNG header")
            w, h, bits, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
            check((w, h, bits, compression, filtering, interlace) == (width, height, 8, 0, 0, 0),
                  "Unexpected PNG dimensions or encoding")
            channels = {2: 3, 6: 4}[color]
        elif tag == b"IDAT":
            compressed.extend(payload)
        elif tag == b"IEND":
            check(end + 4 == len(data) and size == 0, "Unexpected data after PNG")
            ended = True
        offset = end + 4
    check(channels and ended and compressed, "Missing PNG data")
    stride = 1 + width * channels
    decoder = zlib.decompressobj()
    rows = decoder.decompress(compressed, stride * height + 1)
    check(decoder.eof and not decoder.unused_data and len(rows) == stride * height and max(rows[::stride]) <= 4,
          "Invalid compressed PNG scanlines")


def icons(bundle):
    data = (ICONS / "icon.icns").read_bytes()
    check(struct.unpack_from(">4sI", data) == (b"icns", len(data)), "ICNS header or length mismatch")
    offset, seen = 8, set()
    while offset < len(data):
        slot, size = struct.unpack_from(">4sI", data, offset)
        slot = slot.decode("ascii")
        check(slot in SLOTS and slot not in seen and 8 < size <= len(data) - offset, "Invalid ICNS table")
        png(data[offset+8:offset+size], SLOTS[slot], SLOTS[slot])
        seen.add(slot)
        offset += size
    check(seen == set(SLOTS), "Incomplete ICNS icon set")
    png((ICONS / "icon.png").read_bytes(), 1024, 1024)
    layered = ICONS / "AppIcon.icon"
    layers = [layer for group in json.loads(read(layered / "icon.json"))["groups"] for layer in group["layers"]]
    check(layers and "--app-icon AppIcon" in bundle and "CFBundleIconName string AppIcon" in bundle,
          "Missing modern icon binding")
    for layer in layers:
        image = layer["image-name"]
        check(Path(image).name == image and layer["name"] == "Compound Design", "Invalid layered icon reference")
        png((layered / "Assets" / image).read_bytes(), 1024, 1024)
    return {"icns_entries": len(seen), "pixel_sizes": sorted(set(SLOTS.values())), "modern_layers": len(layers)}


def resources(bundle):
    dmg = SCRIPTS / "dmg"
    settings = read(dmg / "settings.py")
    compile(settings, "settings.py", "exec")
    check('"Compound Design.app"' in settings and '"/Applications"' in settings and '"background.png"' in settings,
          "Unexpected DMG layout")
    for suffix, scale in (("", 1), ("@2x", 2)):
        png((dmg / f"background{suffix}.png").read_bytes(), 1440 * scale, 900 * scale)
    wheels = [line for line in read(dmg / "requirements.txt").splitlines() if line and not line.startswith("#")]
    check(wheels and all(re.fullmatch(r"[\w-]+==[\d.]+ --hash=sha256:[a-f0-9]{64}", line) for line in wheels)
          and "--require-hashes" in bundle, "DMG dependencies must be pinned with hashes")
    source = read(SCRIPTS / "package-licenses.sh")
    files = re.findall(r'"\$native/([^"$]+)"', source)
    files += re.findall(r"^  ((?:apps|crates|vendor)/[^\s]+)", source, re.M)
    check(len(set(files)) >= 16 and all((NATIVE / name).is_file() and (NATIVE / name).stat().st_size for name in files),
          "Missing package notices")
    return {"license_files": len(files), "dmg_backgrounds": 2, "pinned_wheels": len(wheels)}


def workflows(signing):
    import yaml

    def load(name):
        # BaseLoader keeps GitHub's 'on' key as a string. No workflow expressions run.
        return yaml.load(read(WORKFLOWS / name), Loader=yaml.BaseLoader)

    sign = load("sign-desktop.yml")
    validation = load("platform-validation.yml")
    release = load("release.yml")
    for flow in (sign, validation):
        check(set(flow["on"]) == {"workflow_dispatch"} and flow["permissions"] == {"contents": "read"},
              "Expected a manual, read-only workflow")
    platforms = validation["jobs"]["validate"]["strategy"]["matrix"]["platform"]
    actual = {p["name"]: p["arch"] for p in platforms if p["name"].startswith("macos-")}
    candidates = sign["on"]["workflow_dispatch"]["inputs"]["platform"]["options"]
    check(actual == ARCHES and all(key in candidates for key in ARCHES), "Missing architecture matrix")
    targets = {row["artifact"]: row.get("target") for row in release["jobs"]["build"]["strategy"]["matrix"]["include"]}
    check(targets["macos-x64"] == "x86_64-apple-darwin" and targets["macos-arm64"] is None,
          "Unexpected release target")
    build = sign["jobs"]["build"]
    setup = next(s for s in build["steps"] if s.get("uses") == "./.github/actions/setup-native")
    check("macos-x64' && 'x86_64-apple-darwin'" in setup["with"]["target"] and "macos-latest" in build["runs-on"],
          "Unexpected signing build target")
    check(any('mv "apps/native/target/bundle/Compound Design.app" candidate/' in s.get("run", "")
              for s in build["steps"]), "Missing bundle handoff")
    mac = sign["jobs"]["macos"]
    check(mac["environment"] == "desktop-macos" and any(
        step.get("with", {}).get("path") == "candidate" and "needs.build.outputs.artifact-id" in step["with"]["artifact-ids"]
        for step in mac["steps"]), "Signing input must come from this build")
    step = next(s for s in mac["steps"] if s.get("run") == "bash apps/native/scripts/sign-macos.sh")
    check("inputs.platform" in step["env"]["PLATFORM"] and "needs.prepare.outputs.version" in step["env"]["VERSION"],
          "Signing job platform or version mismatch")
    for target, arch in ARCHES.items():
        check(f"{target}) arch={arch} ;;" in signing, "Architecture mismatch in signing script")
    for token in ('app="$GITHUB_WORKSPACE/candidate/Compound Design.app"', 'helper="$app/Contents/MacOS/compound-design-mcp"',
                  '"$app/Contents/MacOS/Compound Design"', 'CFBundleIdentifier raw "$plist")" == design.compound.desktop',
                  'CFBundleExecutable raw "$plist")" == "Compound Design"', 'lipo -archs "$binary"',
                  'sign --options runtime "$helper"', 'sign --options runtime "$app"',
                  'notarize "$work/submission.zip" "$app"', 'notarize "$dmg" "$dmg"',
                  'dmg="$GITHUB_WORKSPACE/out/Compound-Design-$PLATFORM.dmg"'):
        check(token in signing, "Signing script does not match the expected bundle or verification steps")
    check(any(s.get("with", {}).get("path") == "out/Compound-Design-${{ inputs.platform }}.dmg"
              for s in mac["steps"]), "Unexpected signed DMG path")
    return {"architecture_mapping": actual, "workflows_checked": 3}


def main():
    version = tomllib.loads(read(NATIVE / "Cargo.toml"))["workspace"]["package"]["version"]
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid workspace version")
    locked = {p["name"]: p["version"] for p in tomllib.loads(read(NATIVE / "Cargo.lock"))["package"]}
    check(all(locked.get(name) == version for name in ("compound-design", "compound-design-mcp-launcher",
                                                       "compound-design-updates")), "Stale macOS package versions")
    bundle, signing = read(SCRIPTS / "bundle-macos.sh"), read(SCRIPTS / "sign-macos.sh")
    return {"validation": "static", "status": "passed", "workspace_version": version,
            "bash_scripts": bash_syntax(), "plists": plists(bundle, signing, version),
            "icons": icons(bundle), "resources": resources(bundle), "actions": workflows(signing),
            "not_executed": ["compilation", "Mach-O inspection", "DMG mounting", "code signing",
                             "notarization", "Gatekeeper", "desktop launch"]}


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except Exception as error:
        # Never include environment variables, source text or absolute paths in a report.
        reason = str(error) if isinstance(error, CheckFailed) else type(error).__name__
        print(json.dumps({"validation": "static", "status": "failed", "error": reason}))
        sys.exit(1)
