"""Rebuild the public Godot project from its checked-in inputs."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "game/data"
CACHE = ROOT / ".bake-cache"
TOOLS = ROOT / "tools"
FONT = "NotoSansSC.ttf.bin"
BINARIES = ("basins botany canopy contact detail edge height inscription interiors land "
            "meadow pavement people population render spectators spray vista wildlife woodland").split()
INDEXES = ("evidence field-notes grove interiors people population render residents "
           "spectators visibility wildlife world").split()
OUTPUTS = [DATA / (name + ".bin") for name in BINARIES] + [
    DATA / (name + ".json") for name in INDEXES]
STEPS = ("bake.py", "people.py", "animals.py", "promenades.py", "interiors/audit.py")


def generated_rules():
    return ["game/data/*.bin", "!game/data/" + FONT, "game/data/*.tmp",
            "game/data/studies.json", "sources/ning-shell.npz", "HITWH-Campus.html",
            "docs/v6/buildings.json", "docs/v6/vista.json",
            *("game/data/" + name + ".json" for name in INDEXES)]


def check_baseline_ancestry():
    """Reject stale development copies when the baseline guard is available."""
    guard = ROOT / "tools" / "verify_baseline.py"
    if not guard.is_file():
        return
    subprocess.run([sys.executable, "-B", guard, "--check-worktree"], cwd=ROOT, check=True)


def check_index():
    # Inspect the index, so git add -f cannot silently bring generated data back.
    import fnmatch
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    rules = [r for r in generated_rules() if not r.startswith("!")]
    bad = [p for p in tracked if p != "game/data/" + FONT and
           (any(fnmatch.fnmatchcase(p, r) for r in rules) or
            p.startswith(("dist/", ".engine/", ".bake-cache/", "game/.godot/", ".venv/", "references/")))]
    if bad:
        raise SystemExit("Remove build outputs or private files from the index:\n" + "\n".join(bad))
    if "game/data/" + FONT not in tracked:
        raise SystemExit("Missing tracked font: " + FONT)
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    if not set(generated_rules()).issubset(ignored):
        raise SystemExit("Update .gitignore to match generated_rules() in tools/rebuild.py")


def python_for_bake():
    # Hosted runners can default to a newer Python than the pinned SciPy wheels.
    if os.environ.get("RUNNER_TOOL_CACHE"):
        base = Path(os.environ["RUNNER_TOOL_CACHE"]) / "Python"
        suffix = "*/python.exe" if os.name == "nt" else "*/bin/python3"
        for minor in (11, 12, 10):
            for candidate in sorted(base.glob(f"3.{minor}.*/{suffix}"), reverse=True):
                if candidate.is_file():
                    return candidate
    if (3, 9) <= sys.version_info[:2] <= (3, 12):
        return Path(sys.executable)
    for name in ("python3.11", "python3.12", "python3.10", "python3.9"):
        if shutil.which(name):
            return Path(shutil.which(name))
    raise SystemExit("Install Python 3.11 and run it with tools/rebuild.py")


def environment():
    base = python_for_bake()
    requirements = TOOLS / "requirements.txt"
    version = subprocess.check_output([base, "--version"])
    key = hashlib.sha256(version + requirements.read_bytes()).hexdigest()[:12]
    folder = CACHE / ("python-" + key)
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    ready = folder / ".ready"
    if not (ready.exists() and python.is_file()):
        subprocess.run([base, "-m", "venv", folder], check=True)
        subprocess.run([python, "-m", "pip", "install", "--only-binary=:all:",
                        "-r", requirements], check=True)
        ready.touch()
    return python


def fingerprint(paths):
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest()


def rebuild(force=False):
    if not (ROOT / "sources/guide.json").is_file():
        raise SystemExit("Use the public source tree with sources/guide.json.")
    for path in (DATA / "studies.json", DATA / "studies.bin", ROOT / "sources/ning-shell.npz"):
        if path.exists():
            raise SystemExit("Keep custom layouts under dist/ and outside release inputs: " + path.name)
    inputs = [p for folder in (TOOLS, ROOT / "sources") for p in folder.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    inputs += [p for p in DATA.glob("*.json") if p not in OUTPUTS]
    inputs.append(DATA / FONT)
    stamp = CACHE / "resources.sha256"
    key = fingerprint(inputs)
    if not force and stamp.exists() and all(p.is_file() for p in OUTPUTS):
        if stamp.read_text().strip() == key + fingerprint(OUTPUTS):
            print("Campus resources up to date.")
            return
    if not any(shutil.which(name) for name in ("c++", "g++", "clang++", "cl")):
        raise SystemExit("Missing C++17 compiler. See README.md for macOS / Windows setup.")
    python = environment()
    stamp.unlink(missing_ok=True)
    for script in STEPS:
        print("Building", script, flush=True)
        subprocess.run([python, "-X", "utf8", "-B", TOOLS / script], cwd=ROOT, check=True)
    missing = [p.name for p in OUTPUTS if not p.is_file() or not p.stat().st_size]
    if missing:
        raise SystemExit("Missing outputs: " + ", ".join(missing))
    if fingerprint(inputs) != key:
        raise SystemExit("Build inputs changed. Run tools/rebuild.py again.")
    stamp.write_text(key + fingerprint(OUTPUTS) + "\n")
    print(f"Built {len(OUTPUTS)} files in game/data.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    ops = parser.add_mutually_exclusive_group()
    ops.add_argument("--check", action="store_true", help="check staged files without building")
    ops.add_argument("--force", action="store_true", help="regenerate even if cached")
    args = parser.parse_args()
    if args.check:
        check_baseline_ancestry()
        check_index()
    else:
        if args.force:
            os.environ["HITWH_FRESH"] = "1"
        rebuild(args.force)
