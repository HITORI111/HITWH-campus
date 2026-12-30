"""Guard the public development baseline and source checkout identity."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "DEVELOPMENT_BASELINE.md"
EXPECTED_REMOTE = "github.com/HITORI111/HITWH-campus"
REQUIRED_FILES = (
    "game/project.godot",
    "game/scripts/build_info.gd",
    "game/scripts/campus_color.gdshaderinc",
    "game/scripts/indoor.gdshader",
    "tools/rebuild.py",
    "tools/render_audit.py",
)


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def fail(message: str) -> None:
    raise SystemExit("BASELINE CHECK FAILED: " + message)


def normalize_remote(value: str) -> str:
    value = value.strip()
    if value.startswith("git@"):
        return value.split(":", 1)[1].removesuffix(".git")
    parsed = urlsplit(value)
    return (parsed.netloc + parsed.path).removesuffix(".git")


def recorded() -> tuple[str, str, str]:
    if not DOC.is_file():
        fail(f"missing {DOC.relative_to(ROOT)}")
    text = DOC.read_text(encoding="utf-8")
    tag = re.search(r"基线标签 \| `([^`]+)`", text)
    commit = re.search(r"基线提交 \| `([0-9a-f]{40})`", text)
    version = re.search(r"项目版本 \| `([^`]+)`", text)
    if not tag or not commit or not version:
        fail("baseline document is missing tag, commit or version")
    return tag.group(1), commit.group(1), version.group(1)


def check(require_clean: bool, exact: bool) -> None:
    tag, baseline, version = recorded()
    remote = normalize_remote(git("remote", "get-url", "origin"))
    if remote != EXPECTED_REMOTE:
        fail(f"origin is {remote}, expected {EXPECTED_REMOTE}")
    try:
        tag_sha = git("rev-list", "-n", "1", tag)
    except subprocess.CalledProcessError:
        # GitHub Actions checkout usually omits tags. The recorded commit is
        # still part of the checked-out history, so validate that SHA directly.
        try:
            git("cat-file", "-e", baseline + "^{commit}")
        except subprocess.CalledProcessError:
            fail(f"missing baseline tag {tag} and commit {baseline} is unavailable")
        tag_sha = baseline
    if tag_sha != baseline:
        fail(f"tag {tag} points to {tag_sha}, expected {baseline}")
    head = git("rev-parse", "HEAD")
    if exact:
        if head != baseline:
            fail(f"HEAD is {head}, expected exact baseline {baseline}")
    else:
        result = subprocess.run(["git", "merge-base", "--is-ancestor", baseline, head], cwd=ROOT)
        if result.returncode:
            fail(f"HEAD {head} is not based on baseline {baseline}")
    project = ROOT / "game" / "project.godot"
    match = re.search(r'^config/version="([^"]+)"$', project.read_text(encoding="utf-8"), re.M)
    if not match or match.group(1) != version:
        fail(f"project version is {match.group(1) if match else 'missing'}, expected {version}")
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).is_file()]
    if missing:
        fail("missing required files: " + ", ".join(missing))
    if require_clean:
        status = git("status", "--porcelain")
        if status:
            fail("worktree is dirty:\n" + status)
    print(f"BASELINE OK: {tag} {baseline[:12]} HEAD {head[:12]} version {version}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-worktree", action="store_true", help="check that HEAD descends from the baseline")
    parser.add_argument("--exact", action="store_true", help="require HEAD to equal the exact baseline commit")
    parser.add_argument("--require-clean", action="store_true", help="reject uncommitted changes")
    args = parser.parse_args()
    if not args.check_worktree and not args.exact:
        parser.error("choose --check-worktree or --exact")
    check(args.require_clean, args.exact)
