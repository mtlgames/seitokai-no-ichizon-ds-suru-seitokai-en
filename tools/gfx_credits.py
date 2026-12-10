"""gfx_credits.py: the staff roll (graphics group "credits", tools/gfx.py loads this module).

StaffRoll/StaffImage_00_01..17.NCBR: 4bpp linear 256x256 pages, index 0 clear (the yellow StaffImage_00_00 shows
through), one 16-colour palette each (StaffImage_00_NN.NCLR). Every line is white lettering with a 1-2 px dark brown
(148,49,0) outline and a sparse orange fringe outside it, centred on x 128 (cast lines align their colons instead).
Section headers on pages 01, 02, 12-15 sit between two ornaments, "~・✕" left and "✕・~" right (43 px each, 10 px
from the title); the ornaments are copied from the page's own first header and moved out to flank the English.

gfx/credits.tsv: one row per page; jp and en hold the page's lines separated by " | " (en: "|"). An en line starting
with "#" is a header with ornaments; a line with " : " aligns its colon on x COLON. CENTRES gives each line's
vertical centre (the original line bands; pages 01 and 17 get one more line than the Japanese).
Class: Nunito 900, 12 px (11 if a line is too wide), white, 1 px brown outline, 1 px orange fringe; drawn in RGB,
pixels under alpha 110 become index 0, the rest map to the nearest of the page's colours 1..15.
Page 17: only the two copyright lines are redrawn (rect y < 70); the Fujimi Shobo and Kadokawa Shoten logos stay (D5).
`python -X utf8 tools/gfx_credits.py widths` prints every line's ink width.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

D = "_Data/StaffRoll/StaffImage_00_"

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 256, 256), rotate=0,
             weight=900, fill=(255, 255, 255), outline=(148, 49, 0), stroke=1, sizes=(12, 11), lines=1)

SIZES, WEIGHT = (12, 11), 900
FILL, EDGE, FRINGE = (255, 255, 255), (148, 49, 0), (230, 156, 32)
MAX_W = 250            # widest line (ink) on the 256 px page
COLON = 128            # cast page: colon column
ORN_W, ORN_GAP, ORN_GAP_MIN = 43, 10, 4     # the gap shrinks to 4 px for long headers
ALPHA = 110

# vertical centre of each English line, per page (from the original line bands: names 15 rows, headers 16-18)
CENTRES = {
    1: [12, 43, 58, 80, 100],
    2: [12, 42, 62],
    3: [12, 43],
    4: [12, 43, 58],
    5: [12, 42, 67, 87, 107],
    6: [12, 43, 74, 105, 125],
    7: [12, 43, 63],
    8: [12, 44, 64, 84, 104, 124, 144],
    9: [12, 43, 74, 105, 125, 145, 165, 185],
    10: [12, 43, 68, 88, 108, 128, 148, 168, 213],
    11: [12, 43, 58, 94, 125, 160, 191],
    12: [12, 43, 63, 83, 103, 123, 143, 163, 183],
    13: [13, 44, 59, 96, 127, 142],
    14: [12, 44, 83, 114, 134, 174, 204, 224, 244],
    15: [11, 31, 51, 71, 134, 165, 201, 232],
    16: [11, 42, 62, 98, 129, 166, 196],
    17: [11, 27, 43, 63],
}
# (y, h) of the first ornamented header of each page that has one (the ornament source)
ORN_SRC = {1: (4, 18), 2: (4, 16), 12: (4, 17), 13: (4, 18), 14: (4, 17), 15: (125, 18)}
COPY_RECT = (0, 0, 256, 76)     # page 17: copyright lines only (the logos start at y 103)


def page(path):
    return int(path.rsplit("_", 1)[1].split(".")[0])


def rects(row):
    return [COPY_RECT] if page(row["path"]) == 17 else [(0, 0, 256, 256)]


def lines(row):
    return [s.strip() for s in row["en"].split("|")]


def font(size):
    return gfx.font(size, WEIGHT)


def text_w(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def fit(s):
    """Biggest font in SIZES where s fits MAX_W (headers leave room for the ornaments)."""
    for size in range(SIZES[0], SIZES[1] - 1, -1):
        f = font(size)
        room = MAX_W - 2 * (ORN_W + ORN_GAP_MIN) if s.startswith("#") else MAX_W
        if line_w(f, s) <= room:
            return f
    raise SystemExit(f"gfx_credits: '{s}' is too wide at {SIZES[1]} px")


def line_w(f, s):
    return text_w(f, s.lstrip("#")) + 4


def colon_x(en):
    """Colon column for a page's " : " lines: the widest name on each side both fit, the block centred on x 128."""
    cast = [s.split(" : ") for s in en if " : " in s]
    if not cast:
        return None
    for size in range(SIZES[0], SIZES[1] - 1, -1):
        f = font(size)
        left = max(f.getlength(a + " ") for a, _ in cast) + f.getlength(":") / 2
        right = max(f.getlength(" " + b) for _, b in cast) + f.getlength(":") / 2
        if left + right + 4 <= MAX_W:
            return round(128 + (left - right) / 2), f
    raise SystemExit(f"gfx_credits: cast block {round(left + right + 4)} px wide at {SIZES[1]} px")


def draw_line(layers, s, cy, colon=None):
    """Draw s centred on row cy into the three RGBA layers (fringe, edge, fill); return (x0, x1) of the ink."""
    s = s.lstrip("#")
    f = colon[1] if " : " in s else fit(s)
    cap = -f.getbbox("H", anchor="ls")[1]
    base = round(cy + cap / 2)
    if " : " in s:
        a, b = s.split(" : ")
        x = colon[0] - f.getlength(":") / 2 - f.getlength(a + " ")
    else:
        bb = f.getbbox(s, anchor="ls")
        x = 128 - (bb[0] + bb[2]) / 2
    x = round(x)
    for im, colour, stroke in zip(layers, (FRINGE, EDGE, FILL), (2, 1, 0)):
        ImageDraw.Draw(im).text((x, base), s, font=f, anchor="ls", fill=colour + (255,),
                                stroke_width=stroke, stroke_fill=colour + (255,))
    bb = f.getbbox(s, anchor="ls")
    return x + bb[0] - 2, x + bb[2] + 2


def ornaments(vals, w, y, h):
    """(left, right) ornament sprites [(dx, dy, index)..] from the header band at y..y+h of the original page."""
    xs = [x for x in range(w) for j in range(h) if vals[(y + j) * w + x]]
    x0, x1 = min(xs), max(xs)
    def grab(xa):
        return [(i, j, vals[(y + j) * w + xa + i]) for i in range(ORN_W) for j in range(h) if vals[(y + j) * w + xa + i]]
    return grab(x0), grab(x1 - ORN_W + 1), h


def redraw(data, pal, row):
    n = page(row["path"])
    vals, w, h, g = gfx.decode(data)
    en = lines(row)
    cs = CENTRES[n]
    assert len(en) == len(cs), f"{row['path']}: {len(en)} lines, {len(cs)} centres"
    rx, ry, rw, rh = rects(row)[0]
    layers = [Image.new("RGBA", (w, h), (0, 0, 0, 0)) for _ in range(3)]
    heads = []
    colon = colon_x(en)
    for s, cy in zip(en, cs):
        x0, x1 = draw_line(layers, s, cy, colon)
        if s.startswith("#"):
            heads.append((x0, x1, cy))
    im = layers[0]
    im.alpha_composite(layers[1])
    im.alpha_composite(layers[2])
    choices = [(v, pal[v]) for v in range(1, 16)]
    cache = {}
    out = list(vals)
    for y in range(ry, ry + rh):
        for x in range(rx, rx + rw):
            r, gg, b, a = im.getpixel((x, y))
            if a < ALPHA:
                out[y * w + x] = 0
                continue
            c = (r, gg, b)
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
            out[y * w + x] = cache[c]
    if heads:
        left, right, oh = ornaments(vals, w, *ORN_SRC[n])
        for x0, x1, cy in heads:
            top = cy - oh // 2
            gap = max(ORN_GAP_MIN, min(ORN_GAP, (MAX_W - 2 * ORN_W - (x1 - x0)) // 2))
            for sprite, xa in ((left, x0 - gap - ORN_W + 2), (right, x1 + gap - 2)):
                assert 0 <= xa and xa + ORN_W <= w, f"{row['path']}: ornaments off the page"
                for i, j, v in sprite:
                    out[(top + j) * w + xa + i] = v
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


def widths():
    import csv
    with open(ROOT / "gfx" / "credits.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            c = colon_x(lines(row))
            if c:
                print(f"{page(row['path']):02d}\tcast {c[1].size} px, colon at x {c[0]}")
            for s in lines(row):
                f = c[1] if " : " in s else fit(s)
                print(f"{page(row['path']):02d}\t{f.size}\t{round(line_w(f, s))}\t{s}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
