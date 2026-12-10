"""gfx_harem.py: group module for the Harem Vision screen (graphics group "harem", see tools/gfx.py).

Status/Status_BG_00_m.NCBR (4bpp linear, 1D OBJ mapping, 128-byte units): NCER cell 0 is the screen frame; its
  palette-0 OBJs at y -96..-73 are the title plate ハーレムビジョン (cell coords x 48..207, y 0..23 after +128/+96).
  Dark brown antialiased text (indices 1..13) on the flat plate interior (index 14) between two paw prints (x 63..69,
  186..192). The English clears x 70..185, y 4..20 to index 14 and draws the title in the Menu group's title class
  (the same plate art): Nunito 800, 14 px, (123, 41, 0), centred on the plate (x 128) and on row 12.
Status/Status_Chara_NN_m.NCBR (8bpp linear, 1D mapping, 128-byte units, own 256-colour NCLR each): one NCER cell,
  a 160x176 (even NN) or 152x176 (odd NN) portrait in a yellow frame with ribbon tails at both sides (rows 127..141,
  notches at x 1..9 and 143..151; frame centre x 76). NN = 4 * expression + heroine (0 Kurimu, 1 Chizuru, 2 Minatsu,
  3 Mafuyu). The name sits over the bottom of the portrait, the frame and the medallion (x 15..140, y 129..161):
  heroine-colour fill, 2 px white outline. The English:
  1. masks the Japanese name: pixels on the heroine's fill-to-white colour line near strongly coloured ones;
  2. rebuilds each masked pixel from the other three heroines of the same expression set where at least two of them
     agree and are unmasked there (the frame, ribbon and medallion are shared art), else (the heroine's own clothes)
     from the pixel 20 rows above (already rebuilt, top-down);
  3. joins the two ribbon tails into one band across the portrait (x 12..140, rows 127..141: 2 px brown, yellow,
     2 px brown, as the tails), the banner the name sits on;
  4. draws the name in the Eye Contact name class (group talk_ui): Nunito 900, 14 px, letter spacing -1, heroine
     colour, hard 2 px white outline, centred on x 76 and the band (row 134);
  5. maps every changed pixel to the nearest colour among the palette indices the cell already uses.
  Everything changed stays inside BOX (cell coords).

gfx/harem.tsv: one row per file, en = the title or the full name (Western order).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

BG = "_Data/Status/Status_BG_00_m.NCBR"
CHARA = "_Data/Status/Status_Chara_{:02d}_m.NCBR"

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 256, 40), rotate=0,
             weight=800, fill=(123, 41, 0), outline=(255, 213, 90), stroke=0, sizes=(14, 14), lines=1)

TITLE = dict(size=14, weight=800, fill=(123, 41, 0), centre=128, cap_mid=12)
TITLE_CLEAR = (70, 4, 116, 17)        # cell coords (OBJ x + 128, y + 96); paws end at x 69 and start at 186
TITLE_BG = 14

NAME = dict(size=14, weight=900, track=-1, stroke=2, centre=76, cap_mid=134)
FILLS = [(0, 230, 156), (164, 49, 255), (255, 131, 32), (255, 82, 246)]   # Kurimu, Chizuru, Minatsu, Mafuyu
WHITE = (255, 255, 255)
BAND = dict(x0=12, x1=140, rows={127: (164, 90, 32), 128: (164, 90, 32), 140: (164, 90, 32), 141: (164, 90, 32)},
            fill=(255, 213, 90), y0=127, y1=141)
SCAN = (8, 124, 146, 164)              # x0, y0, x1, y1 (exclusive) where the Japanese name's strokes are sought
BOX = (4, 120, 151, 169)               # x0, y0, x1, y1 (exclusive): every pixel this module may change
SHIFT = 20
FRAME_ROW = 156                        # from here down the frame bottom (shared art) runs under the name
SIDES = (24, 128)                      # x at or outside these: the frame's side borders
CENTRE = (69, 83)                      # the medallion column


# --- shared helpers -----------------------------------------------------------------------------------------------

_CACHE = {}


def rom_file(path):
    """Bytes of an original ROM file (cell tables, and the other heroines' portraits for the rebuild)."""
    if "rom" not in _CACHE:
        _CACHE["rom"] = gfx.orig_rom()
    return bytes(_CACHE["rom"].getFileByName(path))


def stem(path):
    return path.rsplit(".", 1)[0]


def cells_of(path):
    key = ("cells", path)
    if key not in _CACHE:
        _CACHE[key] = nitro_gfx.parse_recn(rom_file(stem(path) + ".NCER"))[0]
    return _CACHE[key]


def obj_map(data, objs, dx, dy):
    """{(x, y): index into gfx.decode's vals} for the OBJs (linear 1D, no flips), at OAM position + (dx, dy)."""
    g = nitro_gfx.parse_rgcn(data)
    per_unit = (32 << (g["mapping"] >> 20 & 3)) * (8 // g["bits"])
    assert g["linear"] and g["mapping"] & 0x10
    out = {}
    for o in objs:
        assert not (o["hf"] or o["vf"])
        start = o["tile"] * per_unit
        for j in range(o["h"]):
            for i in range(o["w"]):
                out[(o["x"] + dx + i, o["y"] + dy + j)] = start + j * o["w"] + i
    return out


def runs(idxs, w=256):
    out, cur = [], None
    for p in sorted(idxs):
        y, x = divmod(p, w)
        if cur and cur[1] == y and cur[0] + cur[2] == x:
            cur[2] += 1
        else:
            if cur:
                out.append(tuple(cur) + (1,))
            cur = [x, y, 1]
    if cur:
        out.append(tuple(cur) + (1,))
    return out


def advance(f, text, track):
    xs, pos = [], 0.0
    for k, ch in enumerate(text):
        if k and " " not in text[k - 1:k + 1]:
            pos += track
        xs.append(pos)
        pos += f.getlength(ch)
    return xs, pos


def glyphs(d, x, y, text, f, track, **kw):
    for gx, ch in zip(advance(f, text, track)[0], text):
        d.text((x + gx, y), ch, font=f, **kw)


def cap_top(f, cap_mid):
    cap = f.getbbox("H")
    return round(cap_mid - (cap[3] - cap[1]) / 2) - cap[1]


def nearest(c, choices, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
    return cache[c]


# --- title plate --------------------------------------------------------------------------------------------------

def title_map(data):
    objs = [o for o in cells_of(BG)[0] if o["pal"] == 0 and -96 <= o["y"] < -72]
    return obj_map(data, objs, 128, 96)


def redraw_title(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    m = title_map(data)
    sub = pal[:16]
    x0, y0, rw, rh = TITLE_CLEAR
    used = sorted({vals[m[(x, y)]] for x in range(x0, x0 + rw) for y in range(y0, y0 + rh)} - {0})
    f = gfx.font(TITLE["size"], TITLE["weight"])
    tw = f.getlength(row["en"])
    im = Image.new("RGBA", (rw, rh), sub[TITLE_BG] + (255,))
    layer = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((TITLE["centre"] - x0 - tw / 2, cap_top(f, TITLE["cap_mid"]) - y0), row["en"], font=f,
                               fill=TITLE["fill"] + (255,))
    bb = layer.getbbox()
    if not bb or bb[0] < 0 or bb[2] > rw or bb[1] < 0 or bb[3] > rh:
        raise SystemExit(f"gfx_harem: title '{row['en']}' {bb} leaves {TITLE_CLEAR}")
    im.alpha_composite(layer)
    px = im.load()
    cache, choices = {}, [(v, sub[v]) for v in used]
    for y in range(rh):
        for x in range(rw):
            out[m[(x0 + x, y0 + y)]] = nearest(px[x, y][:3], choices, cache)
    # readable preview: the plate as the game assembles it
    prev = Image.new("RGB", (160, 24), (40, 40, 40))
    for (x, y), p in m.items():
        if 48 <= x < 208 and 0 <= y < 24 and out[p]:
            prev.putpixel((x - 48, y), sub[out[p]])
    return gfx.encode(data, out, w, g), prev


# --- portraits ----------------------------------------------------------------------------------------------------

def chara_cell(n):
    """(data, palette, {(x, y): decoded index}, {(x, y): (index, rgb)}) of Status_Chara_n, cell coords from 0."""
    key = ("chara", n)
    if key not in _CACHE:
        path = CHARA.format(n)
        data = rom_file(path)
        pal = nitro_gfx.parse_rlcn(rom_file(stem(path) + ".NCLR"))
        objs = cells_of(path)[0]
        m = obj_map(data, objs, -min(o["x"] for o in objs), -min(o["y"] for o in objs))
        vals = gfx.decode(data)[0]
        _CACHE[key] = (data, pal, m, {p: (vals[i], pal[vals[i]]) for p, i in m.items()})
    return _CACHE[key]


def on_line(c, fill, tol):
    """(distance from the fill-to-white colour line < tol, position along it 0..1)."""
    d = [255 - f for f in fill]
    t = max(0.0, min(1.0, sum((ci - fi) * di for ci, fi, di in zip(c, fill, d)) / sum(v * v for v in d)))
    return sum((ci - fi - t * di) ** 2 for ci, fi, di in zip(c, fill, d)) ** 0.5 < tol, t


def name_mask(img, fill):
    x0, y0, x1, y1 = SCAN
    strong = set()
    for (x, y), (v, c) in img.items():
        if v and x0 <= x < x1 and y0 <= y < y1:
            ok, t = on_line(c, fill, 30)
            if ok and t < 0.6:
                strong.add((x, y))
    near = {(x + a, y + b) for x, y in strong for a in range(-4, 5) for b in range(-4, 5)}
    m = set(strong)
    for p in near:
        if p in img and img[p][0] and (on_line(img[p][1], fill, 40)[0] or min(img[p][1]) >= 200):
            m.add(p)
    for p in near:     # antialiased pixels between fill and outline
        if p not in m and p in img and img[p][0] and \
                sum((p[0] + a, p[1] + b) in m for a in (-1, 0, 1) for b in (-1, 0, 1)) >= 6:
            m.add(p)
    bx0, by0, bx1, by1 = BOX
    return {(x, y) for x, y in m if bx0 <= x < bx1 and by0 <= y < by1}


def rebuilt(n):
    """{(x, y): rgb} of portrait n with the Japanese name removed (masked pixels only)."""
    s, k = divmod(n, 4)
    imgs = [chara_cell(4 * s + i)[3] for i in range(4)]
    masks = [name_mask(im, FILLS[i]) for i, im in enumerate(imgs)]
    img, mk = imgs[k], masks[k]
    art = {p: c for p, (v, c) in img.items() if v}
    for p in sorted(mk, key=lambda q: (q[1], q[0])):
        x, y = p
        votes = {}
        for j in range(4):
            if j != k and p not in masks[j] and p in imgs[j] and imgs[j][p][0]:
                votes[imgs[j][p][1]] = votes.get(imgs[j][p][1], 0) + 1
        best = max(votes.items(), key=lambda t: t[1]) if votes else None
        frame = {c: v for c, v in votes.items() if is_frame(c)}
        if best and best[1] >= 2:
            art[p] = best[0]
        elif frame and (y >= FRAME_ROW or x <= SIDES[0] or x >= SIDES[1] or CENTRE[0] <= x <= CENTRE[1]):
            art[p] = max(frame.items(), key=lambda t: t[1])[0]       # shared frame art seen in one other file
        else:                                                         # the heroine's own clothes
            sy = y - SHIFT
            while sy > 60 and (x, sy) in art and is_frame(art[(x, sy)]):
                sy -= SHIFT
            art[p] = art.get((x, sy), art[p])
    return {p: art[p] for p in mk}


def is_frame(c):
    """Frame / ribbon / medallion colours (yellows, oranges, browns), as opposed to the portrait's."""
    r, g, b = c
    return (r > 220 and 150 < g < 235 and b < 140) or (140 < r < 215 and 70 < g < 150 and b < 70) or \
        (110 < r < 180 and 50 < g < 100 and b < 50)


def name_layer(text, w, h, fill):
    f = gfx.font(NAME["size"], NAME["weight"])
    _, tw = advance(f, text, NAME["track"])
    x, y = round(NAME["centre"] - tw / 2), cap_top(f, NAME["cap_mid"])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    glyphs(d, x, y, text, f, NAME["track"], fill=fill + (255,), stroke_width=NAME["stroke"],
           stroke_fill=WHITE + (255,))
    bb = im.getbbox()
    bx0, by0, bx1, by1 = BOX
    if not bb or bb[0] < max(bx0, BAND["x0"] - 4) or bb[2] > min(bx1, BAND["x1"] + 5) or bb[1] < by0 or bb[3] > by1:
        raise SystemExit(f"gfx_harem: '{text}' {bb} does not fit the ribbon")
    return im


def chara_num(path):
    return int(path.split("_")[-2])


def redraw_chara(data, pal, row):
    n = chara_num(row["path"])
    _, _, m, img = chara_cell(n)
    cw, ch = max(x for x, _ in m) + 1, max(y for _, y in m) + 1
    new = {p: c for p, (v, c) in img.items()}
    new.update(rebuilt(n))
    for y in range(BAND["y0"], BAND["y1"] + 1):
        for x in range(BAND["x0"], BAND["x1"] + 1):
            new[(x, y)] = BAND["rows"].get(y, BAND["fill"])
    layer = name_layer(row["en"], cw, ch, FILLS[n % 4])
    lp = layer.load()
    bx0, by0, bx1, by1 = BOX
    for y in range(by0, min(by1, ch)):
        for x in range(bx0, min(bx1, cw)):
            r, g_, b, a = lp[x, y]
            if a and (x, y) in new:
                base = new[(x, y)]
                new[(x, y)] = tuple(round(q * a / 255 + p * (255 - a) / 255) for p, q in zip(base, (r, g_, b)))
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    used = sorted({v for v, _ in img.values()} - {0})
    choices, cache = [(v, pal[v]) for v in used], {}
    for y in range(by0, min(by1, ch)):
        for x in range(bx0, min(bx1, cw)):
            p = (x, y)
            if p in m and img[p][0] and new[p] != img[p][1]:
                out[m[p]] = nearest(new[p], choices, cache)
    prev = Image.new("RGB", (max(w, cw), max(h, ch)), (40, 40, 40))
    for (x, y), i in m.items():
        if out[i]:
            prev.putpixel((x, y), pal[out[i]])
    return gfx.encode(data, out, w, g), prev


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    if row["path"] == BG:
        return redraw_title(data, pal, row)
    if row["path"].startswith("_Data/Status/Status_Chara_"):
        return redraw_chara(data, pal, row)
    raise SystemExit(f"gfx_harem: no drawing for {row['path']}")


def rects(row):
    path = row["path"]
    if path == BG:
        m = title_map(rom_file(BG))
        x0, y0, rw, rh = TITLE_CLEAR
        return runs({m[(x, y)] for x in range(x0, x0 + rw) for y in range(y0, y0 + rh)})
    _, _, m, _ = chara_cell(chara_num(path))
    bx0, by0, bx1, by1 = BOX
    return runs({i for (x, y), i in m.items() if bx0 <= x < bx1 and by0 <= y < by1})


def widths():
    import csv
    with open(ROOT / "gfx" / "harem.tsv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    for row in rows:
        name = row["path"].split("/")[-1]
        if row["path"] == BG:
            f = gfx.font(TITLE["size"], TITLE["weight"])
            print(f"{name}\t{row['en']}\t{TITLE['size']} px\tadvance {f.getlength(row['en']):.0f} of {TITLE_CLEAR[2]}")
        elif row["en"]:
            bb = name_layer(row["en"], 160, 176, FILLS[0]).getbbox()
            print(f"{name}\t{row['en']}\t{NAME['size']} px\tink x {bb[0]}..{bb[2] - 1} y {bb[1]}..{bb[3] - 1}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
