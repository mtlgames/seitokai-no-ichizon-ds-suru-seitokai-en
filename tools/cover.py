"""cover.py: the text-coverage chain (phase 8). Every run logs into work/qa/cover/<pass>/<scene>/log.txt; textcover.py
reads them all together.

    python -X utf8 tools/cover.py [--passes trial,pick1,pick2,pick3,if1,if0] [-j 3]

  tour     copies the dialogue tour's logs (work/qa/tour/*/log.txt) into work/qa/cover/tour
  trial    tools/trialcover.py: every trial pack unit with every RandJump branch
  trialN   (N >= 2) the same, only the units that still hold unshown text (--gaps), into work/qa/cover/trialN
  pickN    tools/tour.py --pick N (choice option N, eye contact N, rotating) on scenes that still have unshown text
  pickNcK  --pick N --choice K: eye/switch pick N but choice option K (a Room's proposal Choice follows an eye
           branch, so pick1/pick3 always took option 1 there); K may be a pattern (001: digit i at the i-th
           choice); pickNcKiV also forces Ifs (V = 0, 1 or a pattern)
  ifV     tools/tour.py --if V (every If forced) on scenes that still have unshown text
  dbg      tools/tour.py --debugger: the plain tour again under the interpreter (the JIT's exec hooks miss lines,
           often a scene's first; pick/if passes always use the interpreter), scenes with unshown text only
  X-tag    a pass again into its own dir, e.g. dbg-c, pick1-c (re-runs after a textlog.lua fix: before 2026-12-11
           textlog hashed the Choice's option objects, +0x1C, instead of its option texts, +0x20, so no Choice option
           was ever logged)
Each pass resumes (--resume); the gap list is recomputed before each tour pass (work/qa/cover/gaps.txt).
Ends with the textcover report: python -X utf8 $SKILL/scripts/textcover.py work/qa/cover build/strings.tsv
    --waive docs/text_unshown.tsv
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

COVER = ROOT / "work/qa/cover"
PY = [sys.executable, "-X", "utf8"]


def textcover():
    # all of work/qa, as release.py counts it: the tour and trial re-runs of a later RC live outside work/qa/cover
    p = subprocess.run(PY + [str(Path(SKILL) / "scripts/textcover.py"), str(ROOT / "work/qa"), str(ROOT / "build/strings.tsv"),
                             "--waive", str(ROOT / "docs/text_unshown.tsv")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    ids = [ln.split()[2] for ln in p.stdout.splitlines() if ln.startswith("NEVER SHOWN")]
    (COVER / "gaps.txt").write_text("".join(i + "\n" for i in ids), encoding="utf-8")
    tail = (p.stdout.strip().splitlines() or [""])[-1]
    print("textcover:", tail, flush=True)
    return p.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--passes", default="tour,trial,pick1,pick2,pick3,if1,if0")
    ap.add_argument("-j", type=int, default=3)
    a = ap.parse_args()
    COVER.mkdir(parents=True, exist_ok=True)
    if not (ROOT / "docs/text_unshown.tsv").exists():
        (ROOT / "docs/text_unshown.tsv").write_text("", encoding="utf-8")
    for ps in a.passes.split(","):
        print("pass", ps, flush=True)
        if ps == "tour":
            for log in (ROOT / "work/qa/tour").glob("*/log.txt"):
                d = COVER / "tour" / log.parent.name
                d.mkdir(parents=True, exist_ok=True)
                shutil.copy2(log, d / "log.txt")
        elif ps == "trial":
            subprocess.run(PY + [str(ROOT / "tools/trialcover.py"), "-j", str(a.j), "--resume"])
        elif ps.startswith("trial"):   # trial2, trial3..: only the units still holding unshown text, logs kept apart
            textcover()
            subprocess.run(PY + [str(ROOT / "tools/trialcover.py"), "-j", str(a.j), "--resume",
                                 "--gaps", str(COVER / "gaps.txt"), "--out", str(COVER / ps)])
        else:
            textcover()
            kind = ps.split("-")[0]   # "pick1-c": --pick 1 again, logs in work/qa/cover/pick1-c
            # "pick1c0": --pick 1 --choice 0 (eye/switch pick 1, choice option 0); "pick1c001i1": also --if 1
            pk = re.fullmatch(r"pick(\d+)(?:c(\d+))?(?:i([01]+))?", kind)
            opt = ((["--pick", pk[1]] + (["--choice", pk[2]] if pk[2] else []) + (["--if", pk[3]] if pk[3] else []))
                   if pk else ["--debugger"] if kind == "dbg" else ["--if", kind[2:]])
            subprocess.run(PY + [str(ROOT / "tools/tour.py"), *opt, "--gaps", str(COVER / "gaps.txt"),
                                 "--out", str(COVER / ps), "-j", str(a.j), "--resume"])
    sys.exit(textcover())


if __name__ == "__main__":
    main()
