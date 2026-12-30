"""Photograph fixed views on two Godot backends. Run after tools/rebuild.py."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from rebuild import ROOT, environment

METHODS = ("mobile", "gl_compatibility")
INDOORS = ("in_m_M204.rear", "in_n_N335.rear", "in_food_dining1",
           "in_food_dining2", "in_d6w_corridor.main", "in_lib_atrium")
EXTERIORS = {
    "hero": {"camera": ["hero", 4.31, 95, -.066, .269, 0, 57]},
    "snowhall": {"camera": ["snowhall", 5.32, 106.75, -.042, .32, 0, 68], "season": 3},
    "avenue": {"camera": ["avenue", -319, -292, 0, .101, 0, 68]},
}


def capture(godot, out):
    out.mkdir(parents=True)
    views = out / "views.json"
    views.write_text(json.dumps(EXTERIORS), encoding="utf-8")
    shots = ",".join("=" + key.split("_", 2)[2] for key in INDOORS)
    for method in METHODS:
        folder = out / method
        folder.mkdir()
        env = dict(os.environ, CAMPUS_QA=str(folder), CAMPUS_FRONT_VIEWS=str(views))
        for name, options in (
            ("indoors", ["--indoor", "--photos", "--short-photos",
                         "--indoors=m,n,food,d6w,lib", "--shots=" + shots]),
            ("outside", ["--scout", "facades"]),
        ):
            print("Capturing", method, name, flush=True)
            log = folder / (name + ".log")
            args = [godot, "--path", str(ROOT / "game"), "--rendering-method", method,
                    "--resolution", "1280x720", "--fixed-fps", "60", "--quit-after", "2400",
                    "--log-file", str(log), "--", "--verify", *options]
            result = subprocess.run(args, env=env, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, timeout=180)
            output = result.stdout.decode("utf-8", "replace")
            if log.exists():
                output += "\n" + log.read_text(encoding="utf-8", errors="replace")
            if (result.returncode or "FAILURES: 0" not in output or "ERROR:" in output
                    or "RENDERER " + method not in output):
                raise RuntimeError(f"Check backend and errors in {log}\n{output[-1700:]}")


def compare(out):
    import numpy as np
    from PIL import Image

    failed = []
    for key in (*INDOORS, *EXTERIORS):
        images = []
        for method in METHODS:
            path = out / method / (key + ".png")
            with Image.open(path) as image:
                if image.size != (1280, 720):
                    raise ValueError(f"Unexpected viewport at {path}: {image.size}")
                # Exclude the optional build identity. These are display codes,
                # not scene irradiance. Moving foliage makes exact hashes fragile.
                images.append(np.asarray(image.convert("RGB"), dtype=np.float32)[40:])
        a, b = images
        delta = abs(a.mean() - b.mean())
        error = np.abs(a - b).mean()
        print(f"{key:25s} mobile={a.mean():5.1f} compat={b.mean():5.1f} MAE={error:4.1f}")
        # Loose regression limits for the fixed daytime poses. Check both
        # paths, so two equally black frames cannot pass this test.
        if key in INDOORS:
            ok = delta < 12 and error < 19 and all(100 < im.mean() < 211 for im in images)
        elif key == "avenue":
            ok = all(im[:210, 95:350, 1].mean() > 39 for im in images)
        else:
            ok = all((im.min(axis=2) >= 247).mean() < .035 for im in images)
        if not ok or min(im.std() for im in images) < 12:
            failed.append(key)
    if failed:
        raise SystemExit("Review rendered views: " + ", ".join(failed))
    print("Daylight checks passed. Inspect the PNGs for composition and material quality.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new capture directory outside the project")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--godot", help="Godot executable with both graphics backends")
    group.add_argument("--compare", action="store_true", help="check an existing capture pair")
    args = parser.parse_args()
    folder = args.out.resolve()
    if args.godot:
        python = environment()
        capture(args.godot, folder)
        sys.exit(subprocess.call([python, "-B", __file__, "--compare", str(folder)]))
    compare(folder)
