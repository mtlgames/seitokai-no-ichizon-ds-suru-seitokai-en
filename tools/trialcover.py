"""trialcover.py: text coverage of the trial (mini-game) packs. Warp to trial_NN, then touch the heroine over and over
while tools/lua/trialcover.lua swaps each unit the trial loads for the next one of a queue: every unit of
Trial/PackScriptNN with every RandJump branch (tools/lua/branchpick.lua). A presses and shots come from warp.lua
MASH_TEXT / SHOT_TEXT, as in tools/tour.py.

    python -X utf8 tools/trialcover.py [--rom build/seitokai_en.nds] [--only REGEX] [-j 3] [--out work/qa/cover/trial]
        [--if 0|1]   (also force every If's condition: a second pass for units whose text sits behind an If)

Per pack <out>/trial_NN/: log.txt (TEXT / UNIT lines), t*.png and sheet*.png (full frames, 20 a page: the box
moves by pack). `--resheet` rebuilds only the sheets.
Coverage: textcover.py <out-parent> build/strings.tsv (the tour and these runs together). Exit 1 if a run failed.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

import extract  # noqa: E402
import script as sc  # noqa: E402

# the trial's own end units: #998 fail, #999 clear (they end the trial), so they go last
LAST = (998, 999)


def units(data, name, only=None):
    """'idx:n,..' for trialcover.lua: every unit (or those in `only`) with its widest RandJump or Switch (1 if
    none), end units last"""
    out = []
    for idx, s in sc.parse_file(name, data):
        if only is not None and idx not in only:
            continue
        n = max([parts[0][0] for op, parts in s.cmds if op == 0x31] +
                [parts[0][3] for op, parts in s.cmds if op == 0x73] or [1])
        out.append((idx in LAST, idx, n))
    return ",".join(f"{i}:{n}" for _, i, n in sorted(out))


def make_sheet(d):
    """Full frames, 20 a page: the trial's message box moves by pack (a band across the middle, a rotated box down
    the left edge of the bottom screen...), so tools/tour.py's bottom-strip crop misses it."""
    for f in d.glob("sheet*.png"):
        f.unlink()
    if any(d.glob("t*.png")):
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(d / "t*.png"),
                        "--div", "1", "--cols", "5", "--max", "20", "--changed", "0.01",
                        "--out", str(d / "sheet.png")], capture_output=True, check=False)


def run(rom, out, nn, ulist, force_if, mash, resume=False):
    scene = f"trial_{nn:02d}"
    d = out / scene
    d.mkdir(parents=True, exist_ok=True)
    rs = Path(rom).stat()
    stamp = f"{rs.st_size} {rs.st_mtime_ns} {force_if}\n"
    if resume and (d / "_done.txt").exists() and (d / "_done.txt").read_text(encoding="utf-8") == stamp:
        log = (d / "log.txt").read_text(encoding="utf-8", errors="replace")
        return scene, "ok (reused)", ulist.count(":"), 0, len(re.findall(r"^TEXT ", log, re.M))
    (d / "_done.txt").unlink(missing_ok=True)
    for f in list(d.glob("t*.png")) + list(d.glob("sheet*.png")):
        f.unlink()
    n = ulist.count(":")
    q = sum(int(x.split(":")[1]) for x in ulist.split(","))
    # the trial ignores touches while a unit's text runs: trial_00 took ~400 frames a unit, trial_01 ~830
    frames = 1500 + 1000 * (q + 4) + 2000
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(rom), "--out", str(d),
           "--debugger", "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'",
           "--var", f"MASH_TEXT={mash}", "--var", "SHOT_TEXT=1",
           "--script", str(ROOT / "tools/lua/textlog.lua"),
           "--script", str(ROOT / "tools/lua/branchpick.lua"),
           "--script", str(ROOT / "tools/lua/trialcover.lua"), "--var", f"UNITS='{ulist}'",
           *(["--var", f"IF_FORCE={force_if}"] if force_if is not None else []),
           "--frames", str(frames), "--timeout", "3600"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    make_sheet(d)
    log = (d / "log.txt").read_text(encoding="utf-8", errors="replace") if (d / "log.txt").exists() else ""
    ok = "UNITS_DONE" in log and p.returncode == 0
    texts = len(re.findall(r"^TEXT ", log, re.M))
    res = "ok" if ok else f"FAIL exit {p.returncode}" + ("" if "UNITS_DONE" in log else ", queue not finished")
    if ok:
        (d / "_done.txt").write_text(stamp, encoding="utf-8")
    return scene, res, n, q, texts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=str(ROOT / "build/seitokai_en.nds"))
    ap.add_argument("--only", default="")
    ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--out", default=str(ROOT / "work/qa/cover/trial"))
    ap.add_argument("--if", dest="force_if", type=int, choices=(0, 1))
    ap.add_argument("--mash", type=int, default=40)
    ap.add_argument("--resume", action="store_true", help="reuse packs finished on this same ROM file and --if")
    ap.add_argument("--gaps", help="file of string ids still unshown (tools/cover.py's gaps.txt): queue only the "
                                   "units holding one, and skip packs with none")
    ap.add_argument("--resheet", action="store_true", help="only rebuild sheet*.png from the shots in <out>/trial_*")
    a = ap.parse_args()
    out = Path(a.out)
    if a.resheet:
        for d in sorted(out.glob("trial_*")):
            make_sheet(d)
            print(d.name, len(list(d.glob("sheet*.png"))), flush=True)
        return
    rom = extract.load_rom()
    gap = None
    if a.gaps:
        gap = {}
        for i in Path(a.gaps).read_text(encoding="utf-8").split():
            m = re.match(r"Trial/PackScript(\d+)#(\d+):", i)
            if m:
                gap.setdefault(int(m.group(1)), set()).add(int(m.group(2)))
    jobs = []
    for nn in range(23):
        if a.only and not re.search(a.only, f"trial_{nn:02d}"):
            continue
        if gap is not None and nn not in gap:
            continue
        name = f"_Data/Script/Trial/PackScript{nn:02d}.dat"
        jobs.append((nn, units(bytes(rom.getFileByName(name)), name, None if gap is None else gap[nn])))
    bad = 0
    with ThreadPoolExecutor(a.j) as ex:
        futs = [ex.submit(run, a.rom, out, nn, ul, a.force_if, a.mash, a.resume) for nn, ul in jobs]
        for fu in as_completed(futs):
            r = fu.result()
            bad += r[1] != "ok"
            print("\t".join(map(str, r)), flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
