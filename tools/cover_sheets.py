"""cover_sheets.py: visual-QA sheets of the coverage runs' new frames only (phase 8). The text box crop of every shot
in the dirs of tools/cover_pick.py's list that shows the message box, minus crops matching a shot of the verified
tour (work/qa/tour) and duplicates (crop_hash), is written once to OUT/f<NNNNN>.png (source map OUT/frames.tsv),
then sheet.py pages them 40 a sheet.

    python -X utf8 tools/cover_pick.py && python -X utf8 tools/cover_sheets.py [--out work/qa/cover/new] [-j 8]
    python -X utf8 $SKILL/scripts/qa_gate.py init work/qa/cover/manifest.tsv work/qa/cover --glob "new/sheet*.png" \
        --build build/seitokai_en.nds
    python -X utf8 tools/vqa_run.py work/qa/cover/manifest.tsv work/qa/cover/verdicts -j 2

2026-12-11: 185k shots in 397 dirs -> 28k new crops, ~11k with the message box (the rest: CGs, credits, the
save screen's scrolling motto, each one new crop per scroll step)."""
import argparse
import hashlib
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

BOX = (0, 302, 256, 384)   # tour.py BOX "0,302,256,82": message box + name plate, bottom screen


def crop_hash(p):
    """(path, key) for a shot showing the message box, else (path, None). The key masks what changes with no new
    text: the background beside the name plate and the blinking advance arrow."""
    im = Image.open(p).convert("RGB").crop(BOX)
    if not (im.getpixel((128, 30)) == (255, 215, 93) and im.getpixel((2, 44)) == im.getpixel((250, 44))
            == (166, 93, 36)):
        return str(p), None   # no message box: CGs, credits, the save screen's motto ticker (earlier gates)
    im.paste((0, 0, 0), (100, 0, 256, 29))
    im.paste((0, 0, 0), (118, 70, 140, 82))
    return str(p), hashlib.md5(im.tobytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pick", default=str(ROOT / "work/qa/cover/pick.txt"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/cover/new"))
    ap.add_argument("-j", type=int, default=8)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in list(out.glob("f*.png")) + list(out.glob("sheet*.png")):
        f.unlink()
    tour = sorted((ROOT / "work/qa/tour").glob("*/t*.png"))
    cover = [p for d in Path(a.pick).read_text(encoding="utf-8").split()
             for p in sorted((ROOT / "work/qa/cover" / d).glob("t*.png"))]
    with ProcessPoolExecutor(a.j) as ex:
        seen = {h for _, h in ex.map(crop_hash, tour, chunksize=64)}
        hashes = list(ex.map(crop_hash, cover, chunksize=64))
    rows = []
    for p, h in hashes:
        if h is None or h in seen:
            continue
        seen.add(h)
        n = len(rows)
        Image.open(p).convert("RGB").crop(BOX).save(out / f"f{n:05d}.png")
        rows.append(f"f{n:05d}\t{Path(p).relative_to(ROOT).as_posix()}\n")
    (out / "frames.tsv").write_text("".join(rows), encoding="utf-8")
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(out / "f*.png"),
                    "--div", "1", "--cols", "4", "--max", "40", "--out", str(out / "sheet.png")], check=True)
    print(f"{len(cover)} shots, {len(rows)} new crops, {len(list(out.glob('sheet*.png')))} sheets -> {out}")


if __name__ == "__main__":
    main()
