"""tour.py: the dialogue tour (phase 8). Warp to every script scene from a cold boot, page through its text, shoot each
line and log which strings ran (text coverage).

    python -X utf8 tools/tour.py [--rom build/seitokai_en.nds] [--only REGEX] [-j 3] [--out work/qa/tour] [--mash 40]

Per scene <out>/<scene>/: t<frame>.png (one shot 2 frames before each A press: tools/debug/warp.lua SHOT_TEXT),
log.txt with "TEXT <key>" lines (tools/lua/textlog.lua), and sheet*.png: the message box (bottom screen, name plate
included) of every changed shot, 40 per page, for visual QA (qa_gate.py init ... --glob "*sheet*.png").
A presses wait for each message to type out (warp.lua + textlog.lua TL_MSG_AT). Frames per scene: 1500 +
max(mash, 40 + 2.4 * bytes) per string of the file. <out>/summary.tsv: scene,
result, strings in the file, of those shown (keys from build/strings.tsv, written first by tools/strings.py).
A chooses the default option at every choice: other branches need their own runs (text coverage lists them).
Coverage: python -X utf8 $SKILL/scripts/textcover.py <out> build/strings.tsv --waive docs/text_unshown.tsv
Exit 1 if any scene failed to land or hit an emulator error.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "debug"))
from skill import SKILL  # noqa: E402

import insert  # noqa: E402
import strings  # noqa: E402
import warp_all  # noqa: E402

BOX = "0,302,256,82"   # message box + name plate on the bottom screen (y 110..192 of 192)


def run(rom, out, scene, sav, frames, mash, keys):
    d = out / scene
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(rom), "--out", str(d),
           "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'",
           "--var", f"MASH_TEXT={mash}", "--var", "SHOT_TEXT=1",
           "--script", str(ROOT / "tools/lua/textlog.lua"),
           "--frames", str(frames), "--timeout", "3600"]
    if sav != "none":
        cmd += ["--sav", str(ROOT / f"work/saves/{sav}.dsv")]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = (d / "log.txt").read_text(encoding="utf-8", errors="replace") if (d / "log.txt").exists() else ""
    fail = re.search(r"WARP_FAIL (.*)", log)
    if fail:
        res = "FAIL " + fail.group(1)
    elif p.returncode != 0:
        res = f"FAIL exit {p.returncode}: " + ((p.stdout + p.stderr).strip().splitlines() or [""])[-1][:120]
    elif "WARP_LANDED" not in log:
        res = "FAIL never landed"
    else:
        res = "ok"
    shots = sorted(d.glob("t*.png"))
    if shots:
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(d / "t*.png"),
                        "--crop", BOX, "--div", "1", "--cols", "4", "--max", "40", "--changed", "0.01",
                        "--out", str(d / "sheet.png")], capture_output=True, check=False)
    seen = {int(k, 16) for k in re.findall(r"^TEXT ([0-9A-F]+)", log, re.M)}
    shown = sum(1 for k in keys if k in seen)
    return scene, res, str(len(keys)), str(shown)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=str(ROOT / "build/seitokai_en.nds"))
    ap.add_argument("--only", default="")
    ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--out", default=str(ROOT / "work/qa/tour"))
    ap.add_argument("--mash", type=int, default=40)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    strings.main()
    docs = insert.load_docs()
    keys, budget = {}, {}   # script source -> [key of each string], frames to page through it
    for source, ents in docs:
        rs = list(strings.rows([(source, ents)]))
        keys[source] = [k for _, k, _ in rs]
        budget[source] = int(1500 + sum(max(a.mash, 40 + 2.4 * n) for _, _, n in rs))
    todo = []
    for s in warp_all.scenes():
        if s[1] != "script" or not re.search(a.only, s[0]):
            continue
        src = s[3].strip()
        sav = (re.search(r"\bsav=(\w+)", s[2]) or [None, "blank"])[1]
        todo.append((s[0], sav, keys.get(src, []), budget.get(src, 3000)))
    with ThreadPoolExecutor(a.j) as ex:
        rows = list(ex.map(lambda t: run(a.rom, out, t[0], t[1], t[3], a.mash, t[2]), todo))
    (out / "summary.tsv").write_text("scene\tresult\tstrings\tshown\n" + "".join("\t".join(r) + "\n" for r in rows),
                                     encoding="utf-8")
    bad = [r for r in rows if r[1] != "ok"]
    for r in bad:
        print("\t".join(r))
    print(f"{len(rows) - len(bad)}/{len(rows)} scenes ok, {sum(int(r[3]) for r in rows)}/"
          f"{sum(int(r[2]) for r in rows)} strings of the toured files shown; summary {out / 'summary.tsv'}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
