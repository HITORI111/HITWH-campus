"""Build both ZIPs on an Apple silicon Mac, or build a native ZIP per CI runner."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from verify_release import check_player, windows_test

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".engine/Godot.app/Contents/MacOS/Godot"
ASSET = "Godot_v4.8-stable_export_templates.tpz"
BASE = "https://github.com/godotengine/godot-builds/releases/download/4.8-stable/"
WIN_EDITOR = "Godot_v4.8-stable_win64.exe.zip"
WIN_DIGEST = "a7e86c1dcbf8a1846f5f26c3d35a2bdd222459b5fc74c52f13f4422941e38001"
SHA256 = "b8469c093e25fab3b78c8e3e12474cd962550116ba363eac7bb83adc9c730c78"
PRESET = """[preset.0]

name="Windows Desktop"
platform="Windows Desktop"
runnable=true
export_filter="all_resources"
include_filter="*.bin,*.card,*.json"
exclude_filter=""
script_export_mode=2

[preset.0.options]

custom_template/release="{template}"
debug/export_console_wrapper=0
binary_format/embed_pck=false
binary_format/architecture="x86_64"
application/modify_resources=false
application/export_angle=1
application/export_d3d12=1
application/d3d12_agility_sdk_multiarch=true
codesign/enable=false
"""


def version():
    project = (ROOT / "game/project.godot").read_text(encoding="utf-8")
    value = re.search(r'^config/version="([0-9]+\.[0-9]+(?:\.[0-9]+)?)"$', project, re.M)
    if not value:
        raise ValueError("Set config/version in game/project.godot, e.g. 0.7")
    return value[1]


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def fetch(asset, checksum):
    cache = ROOT / ".engine"
    cache.mkdir(exist_ok=True)
    archive = cache / asset
    if not archive.exists():
        partial = archive.with_suffix(".part")
        subprocess.run(["curl", "-q", "-fsSL", "--retry", "4", "--connect-timeout", "30",
                        BASE + asset, "-o", partial], check=True)
        if digest(partial) != checksum:
            raise RuntimeError(f"Failed to verify {asset}")
        partial.replace(archive)
    elif digest(archive) != checksum:
        raise RuntimeError(f"Unexpected contents in {archive}")
    return archive


def editor(work):
    if os.name != "nt":
        subprocess.run([ROOT / "tools/prepare_engine.sh"], cwd=ROOT, check=True)
        return ENGINE
    with zipfile.ZipFile(fetch(WIN_EDITOR, WIN_DIGEST)) as files:
        files.extractall(work / "engine")
    return next((work / "engine").glob("*_console.exe"))


def templates(work):
    # Never modify the user's installed Godot export templates.
    if "GODOT_TPZ" in os.environ:
        archive = Path(os.environ["GODOT_TPZ"])
        if digest(archive) != SHA256:
            raise RuntimeError(f"Expected the official 4.8 standard templates: {archive}")
    else:
        archive = fetch(ASSET, SHA256)
    target = work / "templates"
    target.mkdir()
    with zipfile.ZipFile(archive) as files:
        for member in files.namelist():
            name = Path(member).name
            if name == "windows_release_x86_64.exe" or name.lower().endswith(".x86_64.dll"):
                with files.open(member) as src, (target / name).open("wb") as dest:
                    shutil.copyfileobj(src, dest)
    exe = target / "windows_release_x86_64.exe"
    if not exe.is_file():
        raise RuntimeError("Windows x64 template not found")
    return exe


def package_mac(work, folder, release):
    output = work / "mac"
    env = dict(os.environ, HITWH_PACKAGE_DIR=str(output))
    subprocess.run(["zsh", ROOT / "tools/package.sh"], cwd=ROOT, env=env, check=True)
    bundle = output / "威海校园.app"
    zip_path = folder / f"HITWH-{release}-macOS-arm64.zip"
    subprocess.run(["ditto", "-c", "-k", "--keepParent", "--norsrc", bundle, zip_path], check=True)
    extracted = work / "Mac 解压"
    subprocess.run(["ditto", "-x", "-k", zip_path, extracted], check=True)
    app = extracted / bundle.name
    subprocess.run(["codesign", "--verify", "--deep", "--strict", app], check=True)
    resources = app / "Contents/Resources/game"
    for file in resources.rglob("*"):
        if file.is_file() and digest(file) != digest(ROOT / "game" / file.relative_to(resources)):
            raise ValueError(f"Mac archive contains a stale file: {file}")
    check_player([app / "Contents/MacOS/Weihai"], work, "macOS arm64")
    return zip_path, resources


def package_windows(work, source, folder, release, engine):
    template = templates(work)
    project = work / "project"
    # Work on a private staging copy so import cannot write into the checkout.
    for pattern in ("project.godot", "campus.tscn", "scripts/*.gd", "scripts/*.gdshader",
                    "scripts/*.gdshaderinc", "data/*.json", "data/*.bin", "data/cards/*.card"):
        for path in source.glob(pattern):
            if path.name in {"geometry.bin", "terrain.bin", "trees.bin"}:
                continue
            target = project / path.relative_to(source)
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(path, target)
    (project / "export_presets.cfg").write_text(
        PRESET.format(template=template.as_posix().replace('"', '\\"')), encoding="utf-8")
    build = work / f"HITWH-{release}"
    build.mkdir()
    exe = build / "HITWH.exe"
    args = [engine, "--headless", "--path", project.as_posix()]
    for step in (["--import"], ["--export-release", "Windows Desktop", exe.as_posix()]):
        result = subprocess.run(args + step, cwd=work, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=300)
        log = result.stdout.decode("utf-8", "replace")
        if result.returncode or re.search(r"(SCRIPT ERROR|ERROR):", log):
            print(log[-6000:])
            raise RuntimeError("Godot failed to import or export")
    if digest(exe) != digest(template) or len(list(build.rglob("*.exe"))) != 1:
        raise RuntimeError("Expected a single unmodified Windows x86_64 release player")
    for doc in ("GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt", "NOTO-SANS-SC-LICENSE.txt"):
        shutil.copy2(ROOT / "docs" / doc, build / doc)
    guide = (ROOT / "docs/PLAY.md").read_text(encoding="utf-8")
    (build / "README.txt").write_bytes(guide.replace("\n", "\r\n").encode("utf-8-sig"))
    zip_path = folder / f"HITWH-{release}-Windows-x64.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as files:
        for f in sorted(build.rglob("*")):
            if f.is_file():
                files.write(f, f.relative_to(work).as_posix())
    if os.name == "nt":
        windows_test(zip_path)
        return zip_path
    unpacked = work / "Windows 解压"
    with zipfile.ZipFile(zip_path) as files:
        files.extractall(unpacked)
    pck = unpacked / build.name / "HITWH.pck"
    check_player([ENGINE, "--main-pack", pck], unpacked, "Windows resource pack on macOS")
    return zip_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/releases")
    parser.add_argument("--tag", help="Require this tag to match the project version")
    parser.add_argument("--version", action="store_true")
    parser.add_argument("--target", choices=("both", "macos", "windows"), default="both")
    args = parser.parse_args()
    release = version()
    if args.tag and args.tag != "v" + release:
        parser.error(f"Tag must match config/version: v{release}")
    if args.version:
        print(release)
        return
    if os.name == "nt":
        if args.target != "windows":
            parser.error("Use --target windows on Windows x64")
        sys.stdout.reconfigure(encoding="utf-8")
    elif platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("Use Apple silicon macOS or Windows x64")
    # The public checkout omits baked data. Both native CI jobs use this entry point.
    if not (ROOT / "tools/public_tree.py").exists():
        from rebuild import check_index, rebuild
        if os.getenv("GITHUB_ACTIONS"):
            check_index()
        rebuild()
        if os.getenv("GITHUB_ACTIONS"):
            dirty = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
            if dirty:
                raise SystemExit("Build changed source files or created unignored files:\n" +
                                 dirty.decode("utf-8", "replace"))
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hitwh-build-") as tmp, \
            tempfile.TemporaryDirectory(dir=output.parent, prefix="hitwh-pair-") as pair:
        work, stage = Path(tmp), Path(pair)
        engine = editor(work)
        if not subprocess.check_output([engine, "--version"], text=True).strip().startswith("4.8.stable.official."):
            parser.error("Expected official Godot 4.8 stable")
        archives = []
        source = ROOT / "game"
        if args.target != "windows":
            mac, source = package_mac(work, stage, release)
            archives.append(mac)
        if args.target != "macos":
            archives.append(package_windows(work, source, stage, release, engine))
        sums = stage / ("SHA256SUMS.txt" if args.target == "both" else args.target + ".sha256")
        sums.write_bytes("".join(f"{digest(f)}  {f.name}\n" for f in archives).encode("ascii"))
        output.mkdir(parents=True, exist_ok=True)
        for file in [*archives, sums]:
            file.replace(output / file.name)
        print((output / sums.name).read_text(encoding="ascii"))


if __name__ == "__main__":
    main()
