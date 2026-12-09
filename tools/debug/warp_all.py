"""warp_all.py: warp to every scene in tools/debug/scenes.tsv from a cold boot and check each one landed.

    python -X utf8 tools/debug/warp_all.py [--rom ROM] [--only REGEX] [-j 4] [--out work/qa/warp_all] [--states]
Per scene: <out>/<scene>/warp.png (the proof shot, 240 frames after landing) and log.txt; then <out>/summary.tsv
(scene, result, landed frame, loaded script id) and contact sheets <out>/sheet*.png of all proof shots.
Every run boots on a fresh copy of work/saves/blank.dsv (the game's own formatted, empty save), or of
work/saves/NAME.dsv when the scene's params say sav=NAME (regenerate with tools/debug/make_saves.py).
--states also saves work/states/<scene>.dst at the proof frame (regenerate them all after engine/font changes).
Exit 1 if any scene failed to land, loaded the wrong script id, or hit a Lua error."""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

ROM = ROOT / "rom/Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"


def scenes():
    lines = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()[1:]
    return [ln.split("\t") for ln in lines if ln.strip()]


def run(rom, out, name, states, sav="blank", frames=3000):
    d = out / name
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(rom), "--out", str(d),
           "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{name}'", "--var", "EXIT_AFTER=1",
           "--frames", str(frames), "--timeout", "600"]
    if sav != "none":    # none: no save file at all (the run gets its own empty battery dir)
        cmd += ["--sav", str(ROOT / f"work/saves/{sav}.dsv")]
    if states:
        (ROOT / "work/states").mkdir(parents=True, exist_ok=True)
        cmd += ["--state-out", str(ROOT / f"work/states/{name}.dst")]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (d / "log.txt").read_text(encoding="utf-8", errors="replace") if (d / "log.txt").exists() else ""
    landed = re.search(r"WARP_LANDED f(\d+)", log)
    sid = re.search(r"WARP_SCRIPT_ID (0x[0-9A-F]+)", log)
    fail = re.search(r"WARP_FAIL (.*)", log)
    if fail:
        res = "FAIL " + fail.group(1)
    elif p.returncode != 0:
        res = f"FAIL exit {p.returncode}: " + (p.stdout + p.stderr).strip().splitlines()[-1][:120]
    elif not landed:
        res = "FAIL never landed"
    elif not (d / "warp.png").exists():
        res = "FAIL no proof shot"
    else:
        res = "ok"
    return name, res, landed.group(1) if landed else "", sid.group(1) if sid else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default=str(ROM))
    ap.add_argument("--only", default="")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--out", default=str(ROOT / "work/qa/warp_all"))
    ap.add_argument("--states", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    # select=N scenes page through a room script to its theme selector first: give them more frames
    todo = [(s[0], (re.search(r"\bsav=(\w+)", s[2]) or [None, "blank"])[1], 9000 if "select=" in s[2] else 3000)
            for s in scenes() if re.search(a.only, s[0])]
    with ThreadPoolExecutor(a.j) as ex:
        rows = list(ex.map(lambda t: run(a.rom, out, t[0], a.states, t[1], t[2]), todo))
    (out / "summary.tsv").write_text("scene\tresult\tlanded\tscript_id\n" +
                                     "".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
    sheet(out, [r[0] for r in rows])
    bad = [r for r in rows if r[1] != "ok"]
    for r in bad:
        print("\t".join(r))
    print(f"{len(rows) - len(bad)}/{len(rows)} scenes ok; summary {out / 'summary.tsv'}")
    sys.exit(1 if bad else 0)


def sheet(out, names):
    """copy each proof shot to <out>/proof/<scene>.png (sheet tiles are labelled by file name) and sheet them"""
    (out / "proof").mkdir(exist_ok=True)
    shots = []
    for n in names:
        if (out / n / "warp.png").exists():
            shutil.copy(out / n / "warp.png", out / "proof" / f"{n}.png")
            shots.append(str(out / "proof" / f"{n}.png"))
    if shots:
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), *shots, "--cols", "8",
                        "--max", "40", "--div", "2", "--out", str(out / "sheet.png")], check=False)


if __name__ == "__main__":
    main()
