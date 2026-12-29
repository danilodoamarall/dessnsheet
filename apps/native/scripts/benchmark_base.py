"""Read a trusted, already migrated Git revision for local benchmark comparisons."""

import os
from pathlib import Path
import subprocess
import tempfile


def baseline(folder):
    """Both builds must have the same product identity, schema, and test entry points."""
    revision = os.environ.get("COMPOUND_DESIGN_BENCH_BASE")
    if not revision:
        raise SystemExit("Set COMPOUND_DESIGN_BENCH_BASE to a trusted migrated commit with benchmarks.")
    repo = Path(__file__).resolve().parents[3]
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", revision + "^{commit}"], cwd=repo, text=True,
    ).strip()
    print(f"Benchmark baseline {commit}")
    with tempfile.TemporaryFile() as archive:
        subprocess.run(["git", "archive", commit, "apps/native", "skills", "extensions"],
                       cwd=repo, stdout=archive, check=True)
        archive.seek(0)
        subprocess.run(["tar", "-xf", "-"], cwd=folder, stdin=archive, check=True)
    native = Path(folder) / "apps/native"
    if not (native / "apps/compound-design/src/benchmarks.rs").is_file():
        raise SystemExit("The benchmark baseline must already contain the Compound Design application and fixtures.")
    return native
