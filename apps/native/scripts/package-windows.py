"""Build the portable Windows pilot and its per-user NSIS installer (Python 3.11+, NSIS 3.13)."""
from pathlib import Path, PureWindowsPath
from zipfile import ZIP_DEFLATED, ZipFile
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys


NATIVE = Path(__file__).resolve().parents[1]
ROOT = NATIVE.parents[1]
DOCS = ROOT / "docs/pilot"
STEM = "Compound-Design-2.0.0-piloto.2-windows-x64"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def check_pe(path):
    with path.open("rb") as f:
        if f.read(2) != b"MZ":
            raise ValueError(f"Not an executable: {path}")
        f.seek(60)
        f.seek(struct.unpack("<I", f.read(4))[0])
        if f.read(6) != b"PE\0\0\x64\x86":
            raise ValueError(f"Expected Windows AMD64: {path}")
    # Match the native release guard. A clean machine may have no VC++ runtime.
    if b"vcruntime140" in path.read_bytes().lower():
        raise ValueError(f"Dynamic Visual C++ dependency: {path}")


def payload(binaries, notices):
    extension = ROOT / "extensions/browser-capture"
    dist = extension / "dist"
    if json.loads((dist / "manifest.json").read_bytes()) != json.loads((extension / "manifest.json").read_bytes()):
        raise ValueError("Rebuild Web Capture before packaging.")
    files = {
        "Compound Design.exe": binaries / "compound-design.exe",
        "compound-design-mcp.exe": binaries / "compound-design-mcp.exe",
        "LICENSE": ROOT / "LICENSE",
        "LICENSE-paper-shaders": NATIVE / "crates/compound-design-shaders/data/LICENSE-paper-shaders",
        "licenses/LICENSE-rune": NATIVE / "notices/LICENSE-rune",
        "licenses/LICENSE-rune-text": NATIVE / "notices/LICENSE-rune-text",
        "licenses/allo-license.txt": ROOT / "apps/site/public/fonts/allo-license.txt",
        "licenses/THIRD-PARTY-RUST.txt": notices / "THIRD-PARTY-RUST.txt",
        "licenses/LICENSE-quickjs-ng": notices / "LICENSE-quickjs-ng",
        "Web Capture/CAPTURA-CHROME.txt": DOCS / "CAPTURA-CHROME.txt",
        "Web Capture/LICENSE": ROOT / "LICENSE",
    }
    for name in ("LEIA-ME.txt", "PROMPT-IDE.txt", "Painel.html"):
        files[name] = DOCS / name
    for name in ("capture.js", "background.js", "picker.js", "manifest.json", "blocked.html",
                 "Allo-Latin.woff2", "allo-license.txt", "16.png", "32.png", "48.png", "128.png"):
        files[f"Web Capture/{name}"] = dist / name
    for path in (
        "apps/compound-design/fonts/OFL.txt",
        "apps/compound-design/fonts/SheetInterfaceCJK-OFL.txt",
        "apps/compound-design/icons/agents/README.md",
        "apps/compound-design/icons/agents/LICENSE-Devicon",
        "apps/compound-design/icons/agents/LICENSE-LobeHub",
        "crates/compound-design-kits/LICENSE-bundled.txt",
        "crates/compound-design-icons/data/LICENSE-hugeicons.md",
        "crates/compound-design-icons/data/LICENSE-lucide",
        "crates/compound-design-icons/data/LICENSE-phosphor",
        "crates/compound-design-render/fonts/OFL.txt",
        "vendor/grafta-figfile/LICENSE",
    ):
        files[f"licenses/{path}"] = NATIVE / path
    for name, src in files.items():
        if src.is_symlink() or not src.is_file() or not src.stat().st_size:
            raise ValueError(f"Missing or unsafe artifact: {src}")
        if name.endswith(".exe"):
            check_pe(src)
    return files


def nsis_manifest(files):
    """One allowlist for both installation and removal. No recursive delete."""
    dirs = set()
    for name in files:
        dirs.update(PureWindowsPath(name).parents)
    size = sum((file.stat().st_size + 1023) // 1024 for file in files.values())
    lines = [f"!define SIZE_KIB {size}", "!macro ExtractPayload"]
    for i, name in enumerate(files):
        lines.append(f'File /oname=new{i} "${{STAGE}}\\Compound Design\\{PureWindowsPath(name)}"')
    lines.extend(["!macroend", "!macro PrepareDirectories"])
    for directory in sorted(dirs):
        if directory.parts:
            lines.append(f'CreateDirectory "$INSTDIR\\{directory}"')
    lines.extend(["!macroend", "!macro Payload ACTION"])
    for i, name in enumerate(files):
        lines.append(f'!insertmacro ${{ACTION}} {i} "{PureWindowsPath(name)}"')
    lines.extend(["!macroend", "!macro RemoveEmptyDirectories"])
    for directory in sorted(dirs, key=lambda d: (-len(d.parts), str(d))):
        if directory.parts:
            lines.append(f'RMDir "$INSTDIR\\{directory}"')
    return "\n".join([*lines, "!macroend", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binaries", type=Path, default=NATIVE / "target/release")
    parser.add_argument("--makensis", type=Path, default=shutil.which("makensis"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.makensis:
        parser.error("Provide --makensis or add NSIS to PATH.")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("Choose a new or empty output folder.")
    with TemporaryDirectory(prefix="cd-pilot-", dir=output) as tmp:
        stage = Path(tmp)
        notices = stage / "notices"
        subprocess.run([sys.executable, NATIVE / "scripts/pilot-notices.py", notices], check=True)
        files = payload(args.binaries.resolve(), notices)
        portable = stage / (STEM + ".zip")
        setup = stage / (STEM + "-Setup.exe")
        with ZipFile(portable, "x", ZIP_DEFLATED, compresslevel=5) as archive:
            for name, src in files.items():
                dest = stage / "Compound Design" / name
                dest.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(src, dest)
                archive.write(dest, "Compound Design/" + name)
        with ZipFile(portable) as archive:
            if archive.testzip() is not None or len(archive.namelist()) != len(files):
                raise ValueError("Invalid portable ZIP")
        (stage / "payload.nsh").write_text(nsis_manifest(files), encoding="utf-8-sig")
        subprocess.run([args.makensis.resolve(), "/V2", "/INPUTCHARSET", "UTF8",
                        f"/DSTAGE={stage}", f"/DOUTPUT={setup}", NATIVE / "scripts/windows-pilot.nsi"], check=True)
        hashes = [f"{digest(p)}  {p.name}\n" for p in (setup, portable)]
        (stage / "SHA256SUMS.txt").write_bytes("".join(hashes).encode())
        for file in (portable, setup, stage / "SHA256SUMS.txt"):
            file.rename(output / file.name)
        print("".join(hashes), end="")


if __name__ == "__main__":
    main()
