"""inkx.py: ink extent of text in a screenshot, row band by row band (width-gate measurements).

    python -X utf8 tools/inkx.py SHOT.png x,y,w,h [x,y,w,h ...] [--ink 255,255,255] [--diff 40]

For each rect prints the first and last column (screen x) and row that hold ink (pixels within --diff of --ink in
every channel), and the ink rows grouped into text lines. Use it to read a box's clip column off a ruler-build shot
(tools/build.py --ruler): the clip x minus the text's start x is the box's pixel budget.
"""
import argparse

from PIL import Image


def extent(img, x, y, w, h, ink, diff):
    px = img.load()
    cols, rows = set(), []
    for yy in range(y, y + h):
        hit = False
        for xx in range(x, x + w):
            p = px[xx, yy][:3]
            if all(abs(a - b) <= diff for a, b in zip(p, ink)):
                cols.add(xx)
                hit = True
        rows.append(hit)
    lines, start = [], None
    for i, hit in enumerate(rows + [False]):
        if hit and start is None:
            start = i
        elif not hit and start is not None:
            lines.append((y + start, y + i - 1))
            start = None
    return (min(cols), max(cols)) if cols else None, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("png")
    ap.add_argument("rects", nargs="+")
    ap.add_argument("--ink", default="255,255,255")
    ap.add_argument("--diff", type=int, default=40)
    a = ap.parse_args()
    img = Image.open(a.png).convert("RGB")
    ink = tuple(int(v) for v in a.ink.split(","))
    for r in a.rects:
        x, y, w, h = (int(v) for v in r.split(","))
        cols, lines = extent(img, x, y, w, h, ink, a.diff)
        print(f"{r}: x {cols[0]}..{cols[1]}" if cols else f"{r}: no ink", " lines y", lines)


if __name__ == "__main__":
    main()
