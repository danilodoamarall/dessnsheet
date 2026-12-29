#!/usr/bin/env python3
"""Build the release fixtures used by bench-native.py from a clean Git baseline."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from benchmark_base import baseline

ROOT = Path(__file__).resolve().parents[1]


def build(source, dest, motion):
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run(["bash", "scripts/build-web.sh"], cwd=source, check=True,
                   env=dict(os.environ, CARGO_TARGET_DIR=str(dest / "target")))
    commands = [
        (["test", "--lib", "--no-run"], {"compound_design": "compound-design-test", "compound_design_server": "compound_design_server-test"}),
        (["build"], {"compound-design-mcp": "compound-design-mcp"}),
    ]
    if motion:
        commands.append((["build", "--features", "compound-design/tooling"], {"compound-design": "compound-design-tooling"}))
    for args, targets in commands:
        packages = ["-p", "compound-design"]
        if "--features" not in args:
            packages.extend(["-p", "compound-design-server"])
        output = subprocess.check_output([
            "cargo", *args, "--locked", "--release", *packages,
            "--message-format=json-render-diagnostics",
        ], cwd=source, env=dict(os.environ, CARGO_TARGET_DIR=str(dest / "target")))
        for line in output.splitlines():
            item = json.loads(line)
            if item.get("executable") and item["target"]["name"] in targets:
                shutil.copy2(item["executable"], dest / targets.pop(item["target"]["name"]))
        if targets:
            raise RuntimeError(f"Missing Cargo targets: {list(targets)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--motion", action="store_true", help="also build Rune's headless replay tools")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        build(baseline(Path(folder)), args.output / "base", args.motion)
    build(ROOT, args.output / "head", args.motion)


if __name__ == "__main__":
    main()
