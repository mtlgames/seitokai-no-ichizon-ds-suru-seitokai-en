"""gfx_emblems.py: group module for the epithet plates (see tools/gfx.py).

PocketBook_Emblem_NN.NCGR (20 files, 104x24 4bpp tiled; NN = the arm9 epithet table index, 0BE808 + 4*NN): the
plate under "Self-styled" on the status screen (PocketBook_Screen layer, x 144..247, y 144..167). Index 0 frames a
96x16 plate (x 4..99, y 4..19) of dark greens 1..3 (a faint texture, a lighter diagonal band at the right); the
epithet is white, antialiased into the 4..15 ramp, centred on x 50, rows 6..16.

The English clears the Japanese (x 28..73, y 6..16, the union of all 20 glyph boxes) back to the plate texture
(BG: per pixel, the most common background index across the 20 plates, work/gfx_scratch/st_embbg.py) and draws the
epithet in the status screen's plate class, the same as the location plates (tools/gfx_locations.py): Nunito 700,
10 px (9 px if needed), letter spacing -1, white, centred on x 50 within x 6..97, cap centred on row 11. Pixels map
to the nearest colour of PocketBook.NCLR palette 0 among indices 1..15, as the location plates and the compare render
do. The screen draws these with BG palette 4 (Pos 3, Month 5, Week 6); if PocketBook.NCLR loads from slot 3 that is
its palette 1, which orders 1..15 the same way (dark green to white), so the roles read the same under either.

gfx/emblems.tsv: one row per file, en = the arm9 epithet string's English (script/arm9.json), word for word.
`python -X utf8 tools/gfx_emblems.py widths` prints each epithet's size and ink box.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402

PB = "_Data/Compo/PocketBook/"

STYLE = dict(
    pal=lambda path: PB + "PocketBook.NCLR",
    rotate=0, lines=1,
    sizes=(10, 9), weight=700, track=-1, fill=(255, 255, 255), centre=50, left=6, right=97, cap_mid=11,
    sub=0, plate=(4, 4, 96, 16), clear=(28, 6, 46, 11))

# plate texture under the Japanese, rows y 6..16, columns x 28..73 (hex indices)
BG = [
    "1111111111122222111111111111211111111222222211",
    "1111111111111222111111111111211111111222223333",
    "2122321111112211333311211122232322211122222323",
    "1111211112111111111111111131121111111133111111",
    "1333311113111111111111111111111111111111111111",
    "1111222223111311113232211221111322222211111111",
    "1111222222211131112322222221113122223322222111",
    "1111223332222111111223222333331322223322232111",
    "1121222332221131111223222322112312222222222221",
    "1121111111111113211111111113332111112222232322",
    "1111111112222111131111111221111111112223333322",
]


def rects(row):
    return [STYLE["plate"]]


def advance(f, text, track):
    """x of each glyph and the total advance with letter spacing `track` between glyphs, except after a space."""
    def gaps(i):
        return sum(1 for k in range(1, i + 1) if text[k - 1] != " ")
    xs = [f.getlength(text[:i]) + gaps(i) * track for i in range(len(text))]
    return xs, f.getlength(text) + gaps(len(text) - 1) * track


def label(text, w, h):
    """(RGBA w x h of the epithet, font size)."""
    st = STYLE
    hi, lo = st["sizes"]
    room = st["right"] - st["left"] + 1
    for size in range(hi, lo - 1, -1):
        f = gfx.font(size, st["weight"])
        xs, tw = advance(f, text, st["track"])
        if tw + 1 <= room:
            break
    else:
        raise SystemExit(f"gfx_emblems: '{text}' does not fit {room} px at {lo} px")
    x = min(max(round(st["centre"] - tw / 2), st["left"]), round(st["right"] + 1 - tw))
    cap = f.getbbox("H")
    y = round(st["cap_mid"] - (cap[3] - cap[1]) / 2) - cap[1]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for gx, ch in zip(xs, text):
        d.text((x + gx, y), ch, font=f, fill=st["fill"] + (255,))
    return im, size


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    st = STYLE
    sub = pal[st["sub"] * 16:st["sub"] * 16 + 16]
    out = list(vals)
    cx, cy, cw, ch = st["clear"]
    for j in range(ch):
        for i in range(cw):
            out[(cy + j) * w + cx + i] = int(BG[j][i], 16)
    layer, _ = label(row["en"], w, h)
    px = layer.load()
    choices = [(v, sub[v]) for v in range(1, 16)]
    cache = {}
    x0, y0, rw, rh = st["plate"]
    for y in range(y0, y0 + rh):
        for x in range(x0, x0 + rw):
            r, g_, b, a = px[x, y]
            if not a:
                continue
            base = sub[out[y * w + x]]
            c = tuple(round(p * (255 - a) / 255 + q * a / 255) for p, q in zip(base, (r, g_, b)))
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
            out[y * w + x] = cache[c]
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, sub)


def widths():
    import csv
    with open(ROOT / "gfx" / "emblems.tsv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    for row in rows:
        im, size = label(row["en"], 104, 24)
        bb = im.getbbox()
        print(f"{row['path'].split('/')[-1]}\t{row['en']}\t{size} px\tink x {bb[0]}..{bb[2] - 1} y {bb[1]}..{bb[3] - 1}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
