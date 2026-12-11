"""tour.py: the dialogue tour (phase 8). Warp to every script scene from a cold boot, page through its text, shoot each
line and log which strings ran (text coverage).

    python -X utf8 tools/tour.py [--rom build/seitokai_en.nds] [--only REGEX] [-j 3] [--out work/qa/tour] [--mash 40]
        [--resume]   (a killed run: re-run with --resume; scenes done on the same ROM file are reused)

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
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "debug"))
from skill import SKILL  # noqa: E402

import insert  # noqa: E402
import strings  # noqa: E402
import warp_all  # noqa: E402

PICK = 0   # --pick
CHOICE = None   # --choice (default: PICK)
EYE = SWITCH = None   # --eye, --switch (default: PICK)
SWITCH_FIXED = False  # --switch-fixed
FORCE_IF = None   # --if
DEBUGGER = False   # --debugger


def branch_files(pick, force_if):
    """sources (_Data/Script/...dat) with a Choice, eye contact or Switch (--pick) or an If (--if); None: no
    filter"""
    if not pick and force_if is None:
        return None
    import extract
    import script as sc
    want = ({sc.CHOICE, 0xB8, 0x73} if pick else set()) | ({0x02} if force_if is not None else set())
    rom = extract.load_rom()
    return {p for p, data in extract.nitro_files(rom, "_Data/Script/").items() if p.endswith(".dat")
            and any(op in want for _, s in sc.parse_file(p, data) for op, _ in s.cmds)}
BOX = "0,302,256,82"  # message box + name plate on the bottom screen (y 110..192 of 192)


def tally(d, p_rc, p_out, keys):
    """(result, strings, shown) of a scene from its log and the emulator's exit code (None: reused run)."""
    log = (d / "log.txt").read_text(encoding="utf-8", errors="replace") if (d / "log.txt").exists() else ""
    fail = re.search(r"WARP_FAIL (.*)", log)
    if fail:
        res = "FAIL " + fail.group(1)
    elif p_rc:
        res = f"FAIL exit {p_rc}: " + (p_out.strip().splitlines() or [""])[-1][:120]
    elif "WARP_LANDED" not in log:
        res = "FAIL never landed"
    else:
        res = "ok"
    seen = {int(k, 16) for k in re.findall(r"^TEXT ([0-9A-F]+)", log, re.M)}
    return res, str(len(keys)), str(sum(1 for k in keys if k in seen))


def done(d, rom):
    """A finished run of this ROM: --resume reuses it (stamp written after the run, sheets made)."""
    st = d / "_done.txt"
    return st.exists() and st.read_text(encoding="utf-8").strip() == str(Path(rom).stat().st_size) + " " + \
        str(Path(rom).stat().st_mtime_ns)


def touch_files():
    """sources with LoadLiteTouch (op BE: Chara/*/01_3_000): the script waits in a touch mode (TOUCH button) until
    the heroine is touched, then reloads and a Switch on the touch result (source 0x2D) picks the branch"""
    import extract
    import script as sc
    rom = extract.load_rom()
    return {p for p, data in extract.nitro_files(rom, "_Data/Script/").items() if p.endswith(".dat")
            and any(op == 0xBE for _, s in sc.parse_file(p, data) for op, _ in s.cmds)}


def run(rom, out, scene, sav, frames, mash, keys, resume=False, touch=False):
    d = out / scene
    if resume and done(d, rom):
        return (scene,) + tally(d, 0, "", keys)
    # touch-mode scenes: tap the heroine every 900 frames (tools/lua/taps.lua; one tap ends the touch mode)
    taps = ";".join(f"{f}:128,60" for f in range(3000, frames, 900)) if touch else ""
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(rom), "--out", str(d),
           "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'",
           "--var", f"MASH_TEXT={mash}", "--var", "SHOT_TEXT=1", *(["--var", f"CHOICE_PICK={PICK if CHOICE is None else CHOICE if len(CHOICE) == 1 else repr(CHOICE)}", "--var", f"EYE_PICK={PICK if EYE is None else EYE}",
             "--var", f"SWITCH_PICK={PICK if SWITCH is None else SWITCH}",
             *(["--var", "SWITCH_FIXED=true"] if SWITCH_FIXED else [])] if PICK else []),
           *(["--var", f"IF_FORCE={FORCE_IF}" if len(FORCE_IF) == 1 else f"IF_FORCE='{FORCE_IF}'"]
             if FORCE_IF is not None else []),
           "--script", str(ROOT / "tools/lua/textlog.lua"), "--script", str(ROOT / "tools/lua/branchpick.lua"),
           "--frames", str(frames), "--timeout", "3600",
           # branch forcing needs the interpreter: under the JIT, exec hooks miss calls (seen: Switch 0x0207F764
           # and an If at f1252 never fired on chara_03_01_3_000, both fire with --debugger)
           *(["--debugger"] if DEBUGGER or PICK or FORCE_IF is not None else []),
           *(["--script", str(ROOT / "tools/lua/taps.lua"), "--var", f"TAPS='{taps}'"] if taps else [])]
    if sav != "none":
        cmd += ["--sav", str(ROOT / f"work/saves/{sav}.dsv")]
    for f in list(d.glob("t*.png")) + list(d.glob("sheet*.png")) + [d / "_done.txt"]:
        f.unlink(missing_ok=True)   # a killed or older run's shots must not mix into this one's sheets
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    shots = sorted(d.glob("t*.png"))
    if shots:
        subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(d / "t*.png"),
                        "--crop", BOX, "--div", "1", "--cols", "4", "--max", "40", "--changed", "0.01",
                        "--out", str(d / "sheet.png")], capture_output=True, check=False)
    r = tally(d, p.returncode, p.stdout + p.stderr, keys)
    if r[0] == "ok":
        rs = Path(rom).stat()
        (d / "_done.txt").write_text(f"{rs.st_size} {rs.st_mtime_ns}\n", encoding="utf-8")
    return (scene,) + r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=str(ROOT / "build/seitokai_en.nds"))
    ap.add_argument("--only", default="")
    ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--out", default=str(ROOT / "work/qa/tour"))
    ap.add_argument("--mash", type=int, default=40)
    ap.add_argument("--resume", action="store_true",
                    help="reuse scenes already toured ok on this same ROM file (size + mtime stamp)")
    ap.add_argument("--pick", type=int, default=0,
                    help="take option N (0-based, wraps) at every choice, eye contact (op B8, "
                         "tools/lua/branchpick.lua EYE_PICK) and Switch (op 73, SWITCH_PICK, rotating); only "
                         "scenes whose file has one")
    ap.add_argument("--choice", type=lambda s: s if re.fullmatch(r"\d+", s) else
                    ap.error("--choice takes digits, e.g. 0 or 20"),
                    help="with --pick: take option N at choices instead of --pick's N, or with several digits "
                         "(20) digit i at the i-th choice, cycling. A Room's propose/leave-it Choice comes only "
                         "after an eye-contact branch, so --pick 1 / 3 always left it and --pick 2 never got "
                         "there: --pick 1 --choice 0 reaches the proposal")
    ap.add_argument("--eye", type=int, help="with --pick: EYE_PICK instead of --pick's N; -1 leaves eye contact "
                                            "unpicked (Room/0404_00's proposal is reached only that way)")
    ap.add_argument("--switch", type=int, help="with --pick: SWITCH_PICK instead of --pick's N (Room/1004_00 "
                                               "needs eye entry 0 then Switch entry 1)")
    ap.add_argument("--switch-fixed", action="store_true",
                    help="Switch entry --switch at every Switch, no rotation (branchpick.lua SWITCH_FIXED)")
    ap.add_argument("--if", dest="force_if", type=lambda s: s if re.fullmatch(r"[01]+", s) else
                    ap.error("--if takes 0, 1 or a pattern such as 001"),
                    help="force every If (op 02) condition to 0 or 1 (branchpick.lua IF_FORCE), or with a pattern "
                         "such as 001 the i-th If to digit i, cycling; only scenes whose file has an If")
    ap.add_argument("--debugger", action="store_true",
                    help="run DeSmuME's interpreter (emu.py --debugger): under the JIT the textlog hook misses some "
                         "lines, often a scene's first (always on with --pick/--if)")
    ap.add_argument("--gaps", help="file of string ids still unshown (textcover.py's NEVER SHOWN ids, one a line): "
                                   "only scenes whose file has one")
    a = ap.parse_args()
    global PICK, FORCE_IF, DEBUGGER, CHOICE, EYE, SWITCH, SWITCH_FIXED
    PICK, FORCE_IF, DEBUGGER, CHOICE, EYE, SWITCH = a.pick, a.force_if, a.debugger, a.choice, a.eye, a.switch
    SWITCH_FIXED = a.switch_fixed
    branchy = branch_files(a.pick, a.force_if)
    if a.gaps:
        gap = {"_Data/Script/" + i.strip().split("#")[0].rsplit(":", 1)[0] + ".dat"
               for i in Path(a.gaps).read_text(encoding="utf-8").split() if ":" in i}
        branchy = gap if branchy is None else branchy & gap
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    strings.main()
    docs = insert.load_docs()
    touchy = touch_files()
    keys, budget = {}, {}   # script source -> [key of each string], frames to page through it
    for source, ents in docs:
        if branchy is not None and source not in branchy:
            continue
        rs = list(strings.rows([(source, ents)]))
        keys[source] = [k for _, k, _ in rs]
        # branch runs loop back through the scene (eye contact rotation): twice the frames
        budget[source] = int(1500 + (1 if branchy is None else 2) * sum(max(a.mash, 40 + 2.4 * n) for _, _, n in rs))
    todo = []
    for s in warp_all.scenes():
        if s[1] != "script" or not re.search(a.only, s[0]):
            continue
        src = s[3].strip()
        if branchy is not None and src not in keys:
            continue
        sav = (re.search(r"\bsav=(\w+)", s[2]) or [None, "blank"])[1]
        todo.append((s[0], sav, keys.get(src, []), budget.get(src, 3000), src in touchy))
    rows = []
    with ThreadPoolExecutor(a.j) as ex:
        futs = [ex.submit(run, a.rom, out, t[0], t[1], t[3], a.mash, t[2], a.resume, t[4]) for t in todo]
        for f in as_completed(futs):
            rows.append(f.result())
            print(f"[{len(rows)}/{len(todo)}] " + "\t".join(rows[-1]), flush=True)
    rows.sort()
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
