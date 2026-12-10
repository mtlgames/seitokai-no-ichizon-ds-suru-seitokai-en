"""gfx_talk_ui.py: group module for the talk/map/memo interface labels (graphics group "talk_ui", see tools/gfx.py).

gfx/talk_ui.tsv: one row per file; jp and en hold that file's labels separated by " / ", in the order of LABELS[path].

AdvTalk/Interface_00_m.NCBR (4bpp linear 256x256, 2D OBJ mapping): the game cuts sprites by the rect table in
  Interface_00_m.dat (u8 count, then x0 y0 x1 y1 kind, inclusive). Rects 29..31 (kind 4, palette 4) are the labels
  メモ (112,24 24x16; drawn on the "L" tab top-left of the touch screen, whose green body is exactly 24 px wide),
  アイコンタクト (112,40 88x16) and もどる (112,56 40x16). 1-bit pixel text: index 15 fill (white under palette 4),
  index 14 8-neighbour outline (dark green), index 0 clear.
Memo/MemoOBJ.NCGR (4bpp tiled, 1D OBJ mapping, 128-byte units; NCER cells): cell 39 もどる (40x16, palette 10 = the
  same green/white pair, same 1-bit style); cells 43 (prompt), 44/46 (する/しない), 48 (セーブ中), 53 (セーブしました)
  are brown antialiased text on an opaque yellow block (palette 12, index 15 = yellow), 45/47 the highlighted
  する/しない (palette 13: orange index 1, white outline index 15, yellow index 6). Each yellow block ends a few px
  before the cell edge (BOX); the English is centred in it.
AdvTalk/EyeContact_00.NCBR (4bpp linear, 1D mapping, 128-byte units): cells 0..3 are the heroine names shown in Eye
  Contact Mode, 120x32 each, palettes 0..3 (index 1 = the heroine's colour, ramp to 15 = white): colour fill with a
  hard 2 px white outline on clear (index 0).
AdvMove/Image/AdvMove_Info_m.NCBR (4bpp linear, 2D mapping, 256x256): nine 144x24 yellow plates at (0, 24 i) (NCER
  cells 0..8), the visit choices on the map screen. Same look as the AdvMove_place_m tags (group "locations"), so the
  same class: Nunito 800, 12 px (11 px when needed), letter spacing -1, brown, on the flat interior (index 15).

`python -X utf8 tools/gfx_talk_ui.py widths` prints each label's size and ink box.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

IFACE = "_Data/AdvTalk/Interface_00_m.NCBR"
EYE = "_Data/AdvTalk/EyeContact_00.NCBR"
INFO = "_Data/AdvMove/Image/AdvMove_Info_m.NCBR"
MEMO = "_Data/Memo/MemoOBJ.NCGR"

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 256, 192), rotate=0,
             weight=800, fill=(148, 49, 0), outline=(255, 213, 90), stroke=0, sizes=(12, 11), lines=1)

# label classes
PIXEL = dict(size=9, weight=700, tracks=(0, -1), cap_mid=7, x=1)          # 1-bit labels (Interface, memo Back)
NAME = dict(size=14, weight=900, track=-1, stroke=2, cap_mid=15)         # Eye Contact name plates
TAG = dict(sizes=(12, 11), weight=800, track=-1, fill=(148, 49, 0), cap_mid=12)   # map visit plates
BOX = dict(size=12, weight=900, track=-1, fill=(139, 49, 0), hi_fill=(255, 148, 0), hi_stroke=2,
           white=(255, 255, 255))                                         # memo prompts and buttons

# Interface_00_m.dat rects 29..31 (x, y, w, h)
IFACE_RECTS = [(112, 24, 24, 16), (112, 40, 88, 16), (112, 56, 40, 16)]
# AdvMove_Info_m plates: interior cleared to index 15, text centred on the plate
INFO_CLEAR = (9, 5, 126, 14)          # per plate, relative to (0, 24 i)
INFO_EDGES = [(10, 4, 123, 1), (10, 19, 123, 1)]   # flat rows above/below it (生徒会室へ行く's く antialiases row 19)
INFO_CENTRE = 72
# MemoOBJ text cells: (cell, kind, yellow block w, h, cap_mid); kind: pixel / box / hi
MEMO_CELLS = [(39, "pixel", 40, 16, 7), (43, "box", 156, 14, 7), (44, "box", 30, 17, 8), (45, "hi", 30, 17, 8),
              (46, "box", 42, 17, 8), (47, "hi", 42, 17, 8), (48, "box", 51, 15, 7), (53, "box", 88, 14, 7)]
# tsv label order -> MemoOBJ cells drawn with it
MEMO_LABELS = [[39], [43], [44, 45], [46, 47], [48], [53]]
EYE_CELLS = [0, 1, 2, 3]
COUNTS = {IFACE: 3, EYE: 4, INFO: 9, MEMO: 6}


def labels(row):
    parts = [s.strip() for s in row["en"].split(" / ")]
    n = COUNTS[row["path"]]
    assert len(parts) == n, f"talk_ui.tsv {row['path']}: want {n} ' / '-separated labels, got {parts}"
    return parts


# --- OBJ cells (1D mapping) ---------------------------------------------------------------------------------------

def unit_px(g):
    return (32 << (g["mapping"] >> 20 & 3) if g["mapping"] & 0x10 else 32) * 2  # pixels per tile unit (4bpp)


def cell_map(data, cells, ci):
    """{(x, y) in cell: index into gfx.decode's vals} for every pixel of cell ci (no flips in the text cells)."""
    g = nitro_gfx.parse_rgcn(data)
    up = unit_px(g)
    objs = cells[ci]
    x0 = min(o["x"] for o in objs)
    y0 = min(o["y"] for o in objs)
    out = {}
    for o in objs:
        assert not (o["hf"] or o["vf"]), f"cell {ci}: flipped OBJ"
        start = o["tile"] * up
        for j in range(o["h"]):
            for i in range(o["w"]):
                if g["linear"]:
                    p = start + j * o["w"] + i
                else:
                    t = start // 64 + (j // 8) * (o["w"] // 8) + i // 8
                    k = (j % 8) * 8 + i % 8
                    p = (t // 32 * 8 + k // 8) * 256 + t % 32 * 8 + k % 8
                out[(o["x"] - x0 + i, o["y"] - y0 + j)] = p
    return out


def runs(idxs, w=256):
    """Decoded-space indices -> (x, y, n, 1) runs."""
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


_CACHE = {}


def rom_file(path):
    """Bytes of an original ROM file (the NCER cell tables are read-only inputs; the ROM is loaded once)."""
    if "rom" not in _CACHE:
        _CACHE["rom"] = gfx.orig_rom()
    return bytes(_CACHE["rom"].getFileByName(path))


def cells_of(path):
    key = ("cells", path)
    if key not in _CACHE:
        _CACHE[key] = nitro_gfx.parse_recn(rom_file(path.rsplit(".", 1)[0] + ".NCER"))[0]
    return _CACHE[key]


# --- drawing ------------------------------------------------------------------------------------------------------

def advance(f, text, track):
    """x of each glyph and the total advance, letter spacing `track` between glyphs (not around spaces)."""
    def gap(k):
        return 0 if " " in text[k - 1:k + 1] else track
    xs, pos = [], 0.0
    for k, ch in enumerate(text):
        if k:
            pos += gap(k)
        xs.append(pos)
        pos += f.getlength(ch)
    return xs, pos


def glyphs(d, x, y, text, f, track, **kw):
    xs, _ = advance(f, text, track)
    for gx, ch in zip(xs, text):
        d.text((x + gx, y), ch, font=f, **kw)


def cap_top(f, cap_mid):
    cap = f.getbbox("H")
    return round(cap_mid - (cap[3] - cap[1]) / 2) - cap[1]


def pixel_label(text, w, h, cap_mid):
    """(fill set, outline set) of a 1-bit label: hinted mono Nunito, 8-neighbour outline, fill ink starting at
    column PIXEL['x']; the first letter spacing in PIXEL['tracks'] whose fill fits w - 1 px (the right outline
    column may be cut, as the Japanese メモ's was)."""
    f = gfx.font(PIXEL["size"], PIXEL["weight"])
    for track in PIXEL["tracks"]:
        im = Image.new("L", (w + 40, h), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        glyphs(d, 8, cap_top(f, cap_mid), text, f, track, fill=255)
        px = im.load()
        on = {(i, j) for j in range(h) for i in range(w + 40) if px[i, j] >= 128}
        if not on:
            continue
        shift = PIXEL["x"] - min(i for i, _ in on)
        on = {(i + shift, j) for i, j in on}
        if max(i for i, _ in on) <= w - 1:
            break
    else:
        raise SystemExit(f"gfx_talk_ui: '{text}' does not fit {w} px at {PIXEL['size']} px")
    ring = {(i + a, j + b) for i, j in on for a in (-1, 0, 1) for b in (-1, 0, 1)} - on
    ring = {(i, j) for i, j in ring if 0 <= i < w and 0 <= j < h}
    return on, ring


def nearest(c, choices, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
    return cache[c]


def name_plate(text, w, h, sub):
    """Index grid (h x w) of an Eye Contact name: ramp fill (antialiased into the white outline), hard 2 px outline."""
    f = gfx.font(NAME["size"], NAME["weight"])
    _, tw = advance(f, text, NAME["track"])
    x = round((w - tw) / 2)
    y = cap_top(f, NAME["cap_mid"])
    outer = Image.new("L", (w, h), 0)
    glyphs(ImageDraw.Draw(outer), x, y, text, f, NAME["track"], fill=255, stroke_width=NAME["stroke"],
           stroke_fill=255)
    inner = Image.new("L", (w, h), 0)
    glyphs(ImageDraw.Draw(inner), x, y, text, f, NAME["track"], fill=255)
    bb = outer.point(lambda a: 255 if a >= 100 else 0).getbbox()
    if not bb or bb[0] < 0 or bb[2] > w or bb[3] > h:
        raise SystemExit(f"gfx_talk_ui: '{text}' {bb} does not fit the {w}x{h} name plate")
    choices = [(v, sub[v]) for v in range(1, 16)]
    o, n = outer.load(), inner.load()
    cache, grid = {}, [[0] * w for _ in range(h)]
    for j in range(h):
        for i in range(w):
            if o[i, j] < 100 and n[i, j] < 100:
                continue
            a = n[i, j] / 255
            c = tuple(round(q * a + 255 * (1 - a)) for q in sub[1])
            grid[j][i] = nearest(c, choices, cache)
    return grid


def tag_label(text, w, h):
    """RGBA (w x h) of a map plate name centred on INFO_CENTRE: the biggest TAG size that fits INFO_CLEAR."""
    cx, _, cw, _ = INFO_CLEAR
    for size in range(TAG["sizes"][0], TAG["sizes"][1] - 1, -1):
        f = gfx.font(size, TAG["weight"])
        _, tw = advance(f, text, TAG["track"])
        if tw + 2 <= cw:
            break
    else:
        raise SystemExit(f"gfx_talk_ui: '{text}' does not fit {cw} px at {TAG['sizes'][1]} px")
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glyphs(ImageDraw.Draw(im), round(INFO_CENTRE - tw / 2), cap_top(f, TAG["cap_mid"]), text, f, TAG["track"],
           fill=TAG["fill"] + (255,))
    return im, size


def box_label(text, w, h, cap_mid, hi):
    """RGBA (w x h) of a memo label centred in its yellow block: brown, or orange with a white outline (hi)."""
    f = gfx.font(BOX["size"], BOX["weight"])
    _, tw = advance(f, text, BOX["track"])
    pad = BOX["hi_stroke"] if hi else 0
    x = round((w - tw) / 2)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = cap_top(f, cap_mid)
    if hi:
        glyphs(d, x, y, text, f, BOX["track"], fill=BOX["hi_fill"] + (255,), stroke_width=pad,
               stroke_fill=BOX["white"] + (255,))
    else:
        glyphs(d, x, y, text, f, BOX["track"], fill=BOX["fill"] + (255,))
    bb = im.getbbox()
    if not bb or bb[0] < 0 or bb[2] > w or bb[1] < 0 or bb[3] > h or tw + 2 * pad > w:
        raise SystemExit(f"gfx_talk_ui: '{text}' {bb} does not fit the {w}x{h} block")
    return im


def composite(layer, bg_rgb, choices):
    """Index grid of layer (RGBA) over a flat colour, nearest of choices [(index, rgb)]."""
    w, h = layer.size
    base = Image.new("RGBA", (w, h), bg_rgb + (255,))
    base.alpha_composite(layer)
    px = base.load()
    cache = {}
    return [[nearest(px[i, j][:3], choices, cache) for i in range(w)] for j in range(h)]


def show(grid, sub, clear=(40, 40, 40)):
    h, w = len(grid), len(grid[0])
    im = Image.new("RGB", (w, h))
    im.putdata([sub[v] if v else clear for r in grid for v in r])
    return im


def stack(ims, bg=(255, 0, 255)):
    sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 2 for i in ims)), bg)
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height + 2
    return sheet


# --- per file -----------------------------------------------------------------------------------------------------

def redraw_iface(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    for text, (x0, y0, rw, rh) in zip(labels(row), IFACE_RECTS):
        if not text:
            continue
        on, ring = pixel_label(text, rw, rh, PIXEL["cap_mid"])
        for j in range(rh):
            for i in range(rw):
                out[(y0 + j) * w + x0 + i] = 15 if (i, j) in on else 14 if (i, j) in ring else 0
    # preview under palette 0, like tools/gfx.py's original preview (the game shows the labels under palette 4)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


def redraw_eye(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    cells = cells_of(EYE)
    shown = []
    for text, ci in zip(labels(row), EYE_CELLS):
        m = cell_map(data, cells, ci)
        cw, ch = max(x for x, _ in m) + 1, max(y for _, y in m) + 1
        sub = pal[cells[ci][0]["pal"] * 16:cells[ci][0]["pal"] * 16 + 16]
        if text:
            grid = name_plate(text, cw, ch, sub)
            for (x, y), p in m.items():
                out[p] = grid[y][x]
        shown.append(show([[out[m[(x, y)]] for x in range(cw)] for y in range(ch)], sub))
    return gfx.encode(data, out, w, g), stack(shown)


def redraw_info(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    sub = pal[:16]
    cx, cy, cw, ch = INFO_CLEAR
    for i, text in enumerate(labels(row)):
        if not text:
            continue
        y0 = 24 * i
        used = sorted({vals[(y0 + j) * w + i2] for j in range(cy, cy + ch) for i2 in range(cx, cx + cw)} - {0})
        layer, _ = tag_label(text, 144, 24)
        grid = composite(layer.crop((cx, cy, cx + cw, cy + ch)), sub[15], [(v, sub[v]) for v in used])
        for j in range(ch):
            for i2 in range(cw):
                out[(y0 + cy + j) * w + cx + i2] = grid[j][i2]
        for ex, ey, ew, eh in INFO_EDGES:
            for j in range(eh):
                for i2 in range(ew):
                    out[(y0 + ey + j) * w + ex + i2] = 15
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, sub)


def redraw_memo(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    cells = cells_of(MEMO)
    spec = {c: (kind, bw, bh, cm) for c, kind, bw, bh, cm in MEMO_CELLS}
    shown = []
    for text, cids in zip(labels(row), MEMO_LABELS):
        for ci in cids:
            kind, bw, bh, cm = spec[ci]
            m = cell_map(data, cells, ci)
            pn = cells[ci][0]["pal"]
            sub = pal[pn * 16:pn * 16 + 16]
            if text:
                if kind == "pixel":
                    on, ring = pixel_label(text, bw, bh, cm)
                    grid = [[15 if (i, j) in on else 14 if (i, j) in ring else 0 for i in range(bw)]
                            for j in range(bh)]
                else:
                    used = sorted({vals[m[(x, y)]] for x in range(bw) for y in range(bh)} - {0})
                    bg = 6 if kind == "hi" else 15
                    layer = box_label(text, bw, bh, cm, kind == "hi")
                    grid = composite(layer, sub[bg], [(v, sub[v]) for v in used])
                for y in range(bh):
                    for x in range(bw):
                        out[m[(x, y)]] = grid[y][x]
            cw, ch = max(x for x, _ in m) + 1, max(y for _, y in m) + 1
            shown.append(show([[out[m[(x, y)]] for x in range(cw)] for y in range(ch)], sub))
    return gfx.encode(data, out, w, g), stack(shown)


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    fn = {IFACE: redraw_iface, EYE: redraw_eye, INFO: redraw_info, MEMO: redraw_memo}.get(row["path"])
    if fn is None:
        raise SystemExit(f"gfx_talk_ui: no drawing for {row['path']}")
    return fn(data, pal, row)


def rects(row):
    path = row["path"]
    if path == IFACE:
        return list(IFACE_RECTS)
    if path == INFO:
        cx, cy, cw, ch = INFO_CLEAR
        return [(x, 24 * i + y, rw, rh) for i in range(COUNTS[INFO]) for x, y, rw, rh in [INFO_CLEAR] + INFO_EDGES]
    data = rom_file(path)
    cells = cells_of(path)
    idx = set()
    if path == EYE:
        for ci in EYE_CELLS:
            idx |= set(cell_map(data, cells, ci).values())
    else:
        for ci, _, bw, bh, _ in MEMO_CELLS:
            m = cell_map(data, cells, ci)
            idx |= {m[(x, y)] for x in range(bw) for y in range(bh)}
    return runs(idx)


def widths():
    import csv
    with open(ROOT / "gfx" / "talk_ui.tsv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    for row in rows:
        path = row["path"]
        name = path.split("/")[-1]
        for k, text in enumerate(labels(row)):
            if not text:
                continue
            if path == IFACE or (path == MEMO and k == 0):
                rw, rh = (IFACE_RECTS[k][2:] if path == IFACE else (40, 16))
                on, ring = pixel_label(text, rw, rh, PIXEL["cap_mid"])
                xs = [i for i, _ in on | ring]
                ys = [j for _, j in on | ring]
                print(f"{name}\t{text}\tpixel {PIXEL['size']} px\tbox {rw}x{rh}\tink x {min(xs)}..{max(xs)} "
                      f"y {min(ys)}..{max(ys)}")
            elif path == INFO:
                im, size = tag_label(text, 144, 24)
                bb = im.getbbox()
                print(f"{name}\t{text}\t{size} px\tink x {bb[0]}..{bb[2] - 1} y {bb[1]}..{bb[3] - 1}")
            elif path == EYE:
                f = gfx.font(NAME["size"], NAME["weight"])
                print(f"{name}\t{text}\t{NAME['size']} px\tadvance {advance(f, text, NAME['track'])[1]:.0f} + "
                      f"2x{NAME['stroke']} outline of 120")
            else:
                for ci in MEMO_LABELS[k]:
                    _, kind, bw, bh, cm = next(c for c in MEMO_CELLS if c[0] == ci)
                    bb = box_label(text, bw, bh, cm, kind == "hi").getbbox()
                    print(f"{name}\tcell {ci}\t{text}\t{BOX['size']} px\tblock {bw}x{bh}\tink x {bb[0]}..{bb[2] - 1} "
                          f"y {bb[1]}..{bb[3] - 1}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
