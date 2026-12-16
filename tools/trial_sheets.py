"""trial_sheets.py: visual-QA sheets of the trial packs with one shot per line (phase 8). The trialcover runs
(work/qa/cover/trial*/trial_NN) shoot every A press over animated CGs: ~27k frames, ~13k unique even by white text
pixels. Their log.txt has "UNIT <a> <b> f<frame>" when the next unit starts, and the unit's TEXT keys in between,
so a segment [landing or UNIT frame, next UNIT or final frame) shows those keys. For each segment with a key no
earlier segment had, one shot per new key is kept (text_shots), full frame (the text box sits mid-screen or rotated
down the left edge, by pack).

    python -X utf8 tools/trial_sheets.py [--out work/qa/cover/trialnew]
    python -X utf8 $SKILL/scripts/qa_gate.py init work/qa/cover/trialnew/manifest.tsv work/qa/cover/trialnew \
        --glob "sheet*.png" --build build/seitokai_en.nds
    python -X utf8 tools/vqa_run.py work/qa/cover/trialnew/manifest.tsv work/qa/cover/trialnew/verdicts -j 2 --size 10

OUT/frames.tsv: f<NNNNN><TAB>shot<TAB>keys."""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

FRAME = re.compile(r"\bf(\d+)\b")


def segments(log: Path):
    """[(start, end, [keys])] in log order."""
    segs, start, keys = [], None, []
    for ln in log.read_text(encoding="utf-8", errors="replace").splitlines():
        w = ln.split()
        if not w:
            continue
        if w[0] == "TEXT" and len(w) > 1:
            keys.append(w[1])
        elif w[0] in ("WARP_LANDED", "UNIT") or ln.startswith("final frame"):
            f = int(w[-1]) if ln.startswith("final frame") else int(FRAME.search(ln).group(1))
            if start is not None or w[0] == "UNIT":
                segs.append((start or 0, f, keys))
                keys = []
            start = f
    return segs


def text_shots(seg, n):
    """n shots of a segment, in frame order, most likely to show its text: the text box is up only part of the
    unit, over a mostly still CG, so take the shots with the most near-white pixels far (> 40) from the segment's
    per-pixel median, skipping a shot identical to one already taken. Fewer than n shots: the last one repeats."""
    ims = [np.asarray(Image.open(p).convert("RGB"), dtype=np.int16) for p in seg]
    med = np.median(np.stack(ims), axis=0)
    # white glyph pixels that the median frame does not have (an empty band, still typing, scores ~0)
    score = [int(((np.abs(im - med).max(axis=2) > 40) & (im.min(axis=2) >= 200)).sum()) for im in ims]
    picked, hashes = [], set()
    for i in sorted(range(len(seg)), key=lambda i: -score[i]):
        h = ims[i].tobytes()
        if h in hashes:
            continue
        hashes.add(h)
        picked.append(i)
        if len(picked) == n:
            break
    picked.sort()
    return [seg[i] for i in picked] + [seg[picked[-1]]] * (n - len(picked))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(ROOT / "work/qa/cover/trialnew"))
    ap.add_argument("--src", default="work/qa/cover/trial*",
                    help="glob (from the repo root) of the trialcover run dirs to read; a re-shoot after a font "
                         "change names only its own runs, or old runs' shots of unchanged keys win")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in list(out.glob("f*.png")) + list(out.glob("sheet*.png")):
        f.unlink()
    # keys follow the English bytes: a run on an older build logs keys of lines since rewritten; skip those (their
    # shots show the old text), so every line is shot from a run that showed its current text
    current = {ln.split("\t")[1].strip() for ln in (ROOT / "build/strings.tsv").read_text(encoding="utf-8").splitlines()
               if "\t" in ln}
    seen, rows, nokey = set(), [], 0
    for d in sorted(ROOT.glob(f"{a.src}/trial_*")):
        log = d / "log.txt"
        if not log.exists() or d.parent.name == out.name:
            continue
        shots = sorted((int(p.stem[1:]), p) for p in d.glob("t*.png"))
        for s, e, keys in segments(log):
            new = [k for k in dict.fromkeys(keys) if k not in seen and k in current]
            if not new:
                continue
            seg = [p for f, p in shots if s <= f < e]
            if not seg:
                nokey += len(new)
                continue
            seen.update(new)
            for k, p in zip(new, text_shots(seg, len(new))):
                name = f"f{len(rows):05d}"
                shutil.copyfile(p, out / f"{name}.png")
                rows.append(f"{name}\t{p.relative_to(ROOT).as_posix()}\t{k}\n")
    (out / "frames.tsv").write_text("".join(rows), encoding="utf-8")
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(out / "f*.png"),
                    "--div", "1", "--cols", "5", "--max", "20", "--out", str(out / "sheet.png")],
                   check=True, stdout=subprocess.DEVNULL)
    print(f"{len(rows)} lines with a shot, {nokey} without one, {len(list(out.glob('sheet*.png')))} sheets -> {out}")


if __name__ == "__main__":
    main()
