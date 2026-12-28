"""Exercise the extracted native player, not an editor-only test scene."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile


def check_player(command, cwd, label):
    with tempfile.TemporaryDirectory(prefix="hitwh-qa-") as logs:
        log = Path(logs) / "engine.log"
        args = [*command, "--headless", "--fixed-fps", "60", "--quit-after", "9000",
                "--log-file", log.as_posix(), "--", "--verify", "--ridge-width", "--all-stops"]
        result = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=420)
        output = result.stdout.decode("utf-8", "replace")
        report = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
        text = output + "\n" + report
        checks = (r"(?m)^WORLD LOADED \d+", r"(?m)^Indoor 33 / 33 sites,",
                  r"(?m)^DINING:", r"(?m)^CLASS: M104", r"(?m)^TRANSIT: 85 lift arrivals, 8 escalator rides",
                  r"(?m)^SAVE:", r"(?m)^TRANSITIONS ", r"(?m)^FAILURES: 0\s*$")
        if (result.returncode or not all(re.search(pattern, text) for pattern in checks)
                or re.search(r"(?im)^(?:SCRIPT |FATAL )?ERROR:|^FAILURES: [1-9]", text)):
            print(text[-14000:])
            raise RuntimeError(f"{label} failed or missing completion markers ({result.returncode})")
        print(label, "OK")
        for line in (report or output).splitlines():
            if line.startswith(("WORLD LOADED ", "Indoor ", "FAILURES:", "SAVE:", "TRANSITIONS ", "TRANSIT:", "CLASS:", "DINING:")):
                print(line)


def windows_test(archive):
    if os.name != "nt":
        raise SystemExit("This verification requires a Windows x64 runner.")
    # Exercise paths containing spaces and Chinese characters. A shortcut
    # may have a different working directory from the extracted executable.
    with tempfile.TemporaryDirectory(prefix="HITWH-") as tmp:
        root = Path(tmp) / "校园漫游 试玩"
        with zipfile.ZipFile(archive) as files:
            for entry in files.namelist():
                if not (root / entry).resolve().is_relative_to(root.resolve()):
                    raise ValueError("Archive member is outside the release folder")
            files.extractall(root)
        players = list(root.rglob("*.exe"))
        if len(players) != 1 or players[0].name != "HITWH.exe" or not players[0].with_suffix(".pck").is_file():
            raise RuntimeError("Expected one HITWH.exe next to HITWH.pck")
        check_player([players[0]], tmp, "Windows x64 native player")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    windows_test(args.archive)
