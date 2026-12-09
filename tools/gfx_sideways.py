"""Graphics group sideways: the "DSを縦にもってね!" banner shown when a daydream event needs the DS held vertically.

The survey's paths (Event_00_011, 021, 031, 491, 501) are blank panels; the banner is the right half of the
Event_00_32x .. 36x pairs (x0 = the DS drawing, x1 = the banner): Event_00_321, 331, 341, 351, 361, one colour scheme
each (teal, purple, ..). 128x256 8bpp linear. The text is one column read bottom to top (rotate 90) at about
x 28..54, y 15..225, white with a dark outline, on a diagonal check pattern that repeats every 17 px in x and y.
The background under the text is rebuilt from the pattern 17 or 34 px to the left (x 6..25 is clean pattern), then
the English is drawn in RGB and mapped to the indices the original rect used.
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

STYLE = dict(pal=lambda path: path[:-6] + ".NCLR",  # Event_00_321.NCBR -> Event_00_32.NCLR
             rect=(24, 14, 32, 213),              # rebuilt column; Japanese ink x 27..51, y 18..221
             rotate=90, weight=900, sizes=(18, 14), stroke=2, lines=1,
             fill=(255, 255, 255), centre_x=39, centre_y=120)
PERIOD = 17
CLEAN_X1 = 26   # pattern columns x < 26 hold no text (x 0..5 is the DS drawing's edge in rows 60..176: avoid)


def _src_x(x):
    k = 1
    while x - PERIOD * k >= CLEAN_X1:
        k += 1
    sx = x - PERIOD * k
    assert sx >= 6, x
    return sx


def background(vals, w):
    """Index values of the rect with the text removed: the pattern copied from the left."""
    x0, y0, rw, rh = STYLE["rect"]
    return {(x, y): vals[y * w + _src_x(x)] for y in range(y0, y0 + rh) for x in range(x0, x0 + rw)}


def _outline(vals, w, bg, pal):
    """The text outline index: the commonest index among text pixels that is darker than the pattern."""
    txt = Counter(vals[y * w + x] for (x, y), v in bg.items() if vals[y * w + x] != v)
    lum = lambda v: sum(pal[v])  # noqa: E731
    pat = min((v for v in set(bg.values())), key=lum)
    dark = [(n, v) for v, n in txt.items() if lum(v) < lum(pat)]
    return max(dark)[1]


def redraw(data, pal, row):
    st = STYLE
    vals, w, h, g = gfx.decode(data)
    bg = background(vals, w)
    x0, y0, rw, rh = st["rect"]
    outline = pal[_outline(vals, w, bg, pal)]
    # text, unrotated: long side = rect height
    f = None
    for size in range(st["sizes"][0], st["sizes"][1] - 1, -1):
        f = gfx.font(size, st["weight"])
        if f.getlength(row["en"]) + 2 * st["stroke"] + 2 <= rh - 8:
            break
    else:
        raise SystemExit(f"sideways: '{row['en']}' does not fit {rh - 8} px at {st['sizes'][1]}")
    txt = Image.new("RGBA", (rh, rw * 2), (0, 0, 0, 0))
    ImageDraw.Draw(txt).text((rh / 2, rw), row["en"], font=f, fill=st["fill"] + (255,), anchor="mm",
                             stroke_width=st["stroke"], stroke_fill=outline + (255,))
    txt = txt.rotate(st["rotate"], expand=True)  # bottom to top
    bb = txt.getbbox()
    # paste so the ink's centre lands on (centre_x, centre_y) of the image
    ox = st["centre_x"] - (bb[0] + bb[2]) // 2
    oy = st["centre_y"] - (bb[1] + bb[3]) // 2
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.alpha_composite(txt, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    ink = base.getbbox()
    assert ink[0] >= x0 and ink[2] <= x0 + rw and ink[1] >= y0 and ink[3] <= y0 + rh, (ink, st["rect"])
    used = sorted({vals[y * w + x] for x in range(x0, x0 + rw) for y in range(y0, y0 + rh)})
    choices = [(v, pal[v]) for v in used]
    cache = {}
    out = list(vals)
    for (x, y), v in bg.items():
        a = base.getpixel((x, y))
        if a[3] == 0:
            out[y * w + x] = v
            continue
        under = pal[v]
        c = tuple(round((p * a[3] + q * (255 - a[3])) / 255) for p, q in zip(a[:3], under))
        if c not in cache:
            cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
        out[y * w + x] = cache[c]
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)
