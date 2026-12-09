"""gfx_menu.py: group module for Menu/Menu.NCBR, the After-School Part menu sheet (see tools/gfx.py).

Menu.NCBR is a 256x256 4bpp linear sheet; Menu.dat (15 entries of x0, y0, x1, y1, kind; inclusive) is the table the
game cuts the sprites by. kind 0 = label, kind 1 = the same label highlighted, kind 2 = the title plate:

    Save      (0,0)-(63,23)    / (0,24)-(63,47)       Options       (0,144)-(79,167) / (0,168)-(79,191)
    Load      (0,48)-(63,71)   / (0,72)-(63,95)       Harem Vision  (0,192)-(127,215) / (0,216)-(127,239)
    Epithets  (0,96)-(63,119)  / (0,120)-(63,143)     title plate   (88,0)-(207,23), text on the flat interior

The labels are drawn in index space by role: under the menu palette (NCLR palette 1) the normal label is brown
(index 2 over 1, a top-to-bottom ramp), the highlighted one orange (index 3), both with a white outline (index 15)
and a beige outer rim (index 7). Every pixel of a label rect maps to the nearest colour, by palette 1, among the
indices the original label used, so the roles stay the same under any palette the game loads. The title text is
dark (index 1) on the plate's flat interior (index 14), mapped by palette 0 among the indices the original used.

gfx/menu.tsv: one row; en = "title / label / label / label / label / label" in the jp column's order.
`python -X utf8 tools/gfx_menu.py widths` prints the ink box of each English label (for the centring check).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402

PATH = "_Data/Menu/Menu.NCBR"
# (x, y, w, h) of the normal label; the highlighted copy is 24 px lower.
LABELS = [(0, 0, 64, 24), (0, 48, 64, 24), (0, 96, 64, 24), (0, 144, 80, 24), (0, 192, 128, 24)]
TITLE = (115, 5, 66, 15)  # plate interior between the two paw ornaments (x 106..113, 182..189)

STYLE = dict(
    pal=lambda path: "_Data/Menu/Menu.NCLR",
    rect=TITLE, rotate=0, weight=900,
    # label class: Nunito 900, letter spacing -1 px, white outline 2 px + beige rim 1 px
    sizes=(16, 12), stroke=2, rim=1, track=-1,
    fill=(189, 131, 90), fill_lo=(172, 106, 57), fill_hi=(255, 148, 0),
    outline=(255, 255, 255), rim_colour=(222, 197, 172),
    # title class: Nunito 800, dark brown, no outline
    title_size=14, title_weight=800, title_fill=(123, 41, 0),
    lines=1)
LABEL_PAL, TITLE_PAL = 1, 0


def rects(row):
    out = [TITLE]
    for x, y, w, h in LABELS:
        out += [(x, y, w, h), (x, y + 24, w, h)]
    return out


def texts(row):
    parts = [s.strip() for s in row["en"].split("/")]
    assert len(parts) == 1 + len(LABELS), f"menu.tsv: want {1 + len(LABELS)} '/'-separated texts, got {parts}"
    return parts[0], parts[1:]


def advance(f, text):
    """x of each glyph and the total advance, with the class letter spacing (kerning kept; word gaps untouched)."""
    def gaps(i):
        return sum(1 for k in range(1, i + 1) if " " not in text[k - 1:k + 1])
    xs = [f.getlength(text[:i]) + gaps(i) * STYLE["track"] for i in range(len(text))]
    return xs, f.getlength(text) + gaps(len(text) - 1) * STYLE["track"]


def text_at(d, xy, text, f, **kw):
    xs, _ = advance(f, text)
    for x, ch in zip(xs, text):
        d.text((xy[0] + x, xy[1]), ch, font=f, **kw)


def label_size(labels):
    """The biggest size in the class range at which every label fits its rect (one size for the class)."""
    hi, lo = STYLE["sizes"]
    pad = STYLE["stroke"] + STYLE["rim"]
    for size in range(hi, lo - 1, -1):
        f = gfx.font(size, STYLE["weight"])
        if all(advance(f, t)[1] + 2 * pad + 2 <= r[2] for t, r in zip(labels, LABELS)):
            return size
    raise SystemExit(f"gfx_menu: labels {labels} do not fit at {lo} px")


def draw_label(text, size, w, h, hl):
    """RGBA label (w x h): fill (ramp or orange), white outline, beige rim, centred on the cap height."""
    f = gfx.font(size, STYLE["weight"])
    st, rim = STYLE["stroke"], STYLE["rim"]
    cap = f.getbbox("H")  # centre on the cap height so labels with and without descenders share a baseline
    tw = advance(f, text)[1]
    x = round((w - tw) / 2)
    y = round((h - (cap[3] - cap[1])) / 2) - cap[1]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    text_at(d, (x, y), text, f, fill=STYLE["rim_colour"] + (255,), stroke_width=st + rim,
            stroke_fill=STYLE["rim_colour"] + (255,))
    text_at(d, (x, y), text, f, fill=STYLE["outline"] + (255,), stroke_width=st,
            stroke_fill=STYLE["outline"] + (255,))
    # the fill: a top-to-bottom ramp (normal) or flat orange (highlighted), masked by the glyphs
    mask = Image.new("L", (w, h), 0)
    text_at(ImageDraw.Draw(mask), (x, y), text, f, fill=255)
    if hl:
        fill = Image.new("RGBA", (w, h), STYLE["fill_hi"] + (255,))
    else:
        fill = Image.new("RGBA", (w, h))
        top, bot = y + cap[1], y + cap[3]
        for j in range(h):
            t = min(1, max(0, (j - top) / max(1, bot - top)))
            c = STYLE["fill"] if t < 0.6 else STYLE["fill_lo"]
            for i in range(w):
                fill.putpixel((i, j), c + (255,))
    im.paste(fill, (0, 0), mask)
    return im


def draw_title(text, w, h):
    f = gfx.font(STYLE["title_size"], STYLE["title_weight"])
    cap = f.getbbox("H")
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = round((w - f.getlength(text)) / 2)
    y = round((h - (cap[3] - cap[1])) / 2) - cap[1]
    ImageDraw.Draw(im).text((x, y), text, font=f, fill=STYLE["title_fill"] + (255,))
    return im


def put(out, vals, w, rect, img, pal, bg=None, alpha_cut=110):
    """Map img (RGBA, rect-sized) into out over rect: nearest colour among the indices the original rect used.
    bg None: transparent pixels -> index 0 (sprite); else img is composited on the bg index's colour."""
    x0, y0, rw, rh = rect
    used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)} - {0})
    choices = [(v, pal[v]) for v in used]
    if bg is not None:
        base = Image.new("RGBA", (rw, rh), pal[bg] + (255,))
        base.alpha_composite(img)
        img = base
    cache = {}
    for j in range(rh):
        for i in range(rw):
            r, g, b, a = img.getpixel((i, j))
            if bg is None and a < alpha_cut:
                v = 0
            else:
                c = (r, g, b)
                if c not in cache:
                    cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
                v = cache[c]
            out[(y0 + j) * w + x0 + i] = v


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    title, labels = texts(row)
    out = list(vals)
    lpal = pal[LABEL_PAL * 16:LABEL_PAL * 16 + 16]
    tpal = pal[TITLE_PAL * 16:TITLE_PAL * 16 + 16]
    size = label_size(labels)
    for text, (x, y, rw, rh) in zip(labels, LABELS):
        for hl in (0, 1):
            put(out, vals, w, (x, y + 24 * hl, rw, rh), draw_label(text, size, rw, rh, hl), lpal)
    put(out, vals, w, TITLE, draw_title(title, TITLE[2], TITLE[3]), tpal, bg=0xE)
    # preview under palette 0, as tools/gfx.py renders the original (the compare sheet is like for like)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


def widths():
    import csv
    with open(ROOT / "gfx" / "menu.tsv", encoding="utf-8", newline="") as fh:
        row = next(csv.DictReader(fh, delimiter="\t"))
    title, labels = texts(row)
    size = label_size(labels)
    print(f"label size {size} px")
    for text, (x, y, rw, rh) in zip(labels, LABELS):
        bb = draw_label(text, size, rw, rh, 0).getbbox()
        print(f"{text}\trect x {x} y {y} w {rw}\tink x {bb[0]}..{bb[2] - 1} (width {bb[2] - bb[0]}) y {bb[1]}..{bb[3] - 1}")
    bb = draw_title(title, TITLE[2], TITLE[3]).getbbox()
    print(f"{title}\ttitle ink x {TITLE[0] + bb[0]}..{TITLE[0] + bb[2] - 1} y {TITLE[1] + bb[1]}..{TITLE[1] + bb[3] - 1}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
