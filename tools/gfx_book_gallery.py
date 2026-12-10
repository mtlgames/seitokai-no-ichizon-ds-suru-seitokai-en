"""gfx_book_gallery.py: the Hekiyou Beauty File (Book) and Sugisaki Chapter (Gallery) screens (graphics group
"book_gallery", tools/gfx.py loads this module).

gfx/book_gallery.tsv: one row per file; jp and en hold that file's labels separated by " / ", in the order of
JOBS[path] ("|" in a label forces a line break where the drawing allows one).

- Book/Book_Bg.NCGR: 8bpp tiled 256x256, NSCR identity over the 256x192 screen (the rest is tile 1023). Yellow
  plates (index 251 = (255, 213, 90)) with antialiased dark-brown text, no outline: the title 碧陽美少女ファイル (top
  right plate, paw at x 116..123, text x 128..251, rows 5..19) and the five tabs キャラクター フェイス ボイス サウンド
  シーン (plates 27 px apart, paws at x 17..26 / 96..105, text rows 36..46 + 27 k, centre x 61). Bottom bar: two
  translucent green strips over the keyboard art (x 29..83 and 134..223) with 1-bit labels ボイス再生 /
  サウンド再生/停止: white fill (index 255), dark-green 8-neighbour outline (index 59), fill rows 172..180. The bar art
  under the old label is rebuilt by diffusing the surrounding strip in, then the label is drawn the same way.
- Book/Book_Interface.NCGR: 4bpp tiled, 1D OBJ mapping (128-byte units), 360 tiles (not a multiple of the 32-tile
  row gfx.decode assumes). NCER cell 2 = 脳内描写！ (64x16, palette 2, 1-bit white + dark-green outline on clear),
  cells 11..15 = the five tabs again (112x24, palette 3, the selected look). Drawn in file order (tile stream), so
  it does not need gfx.decode.
- Gallery/Gallery_Bg.NCGR: 8bpp tiled 256x192, NSCR identity. Title plate 杉崎チャプター: grey text (65,65,65) with
  a warm antialias fringe on pale blue (index 249), rows 5..19, centre x 128.
- Gallery/Gallery_Bg0.NCBR: 8bpp linear 128x256 (palette Gallery_Bg.NCLR), the sideways layout: the same title on a
  vertical yellow plate (x 12..28, rows 62..177 between the paws), reading bottom to top, glyph tops to the left
  (rotate 90, as the chapter cards).
- Gallery/Gallery_Interface.NCBR: 8bpp linear 128x256, 2D OBJ sheet. 1-bit labels (fill 15 white, outline 2 dark
  green, 0 clear): 脳内描写！ (0,112 64x16; shown on the L side of the top bar, room for 57 px), 妄想開始！ (0,128
  64x16; R side, the R button cell covers x 58+), スライドでスクロール (15,160 113x16, after the stylus icon).
  Left aligned like the Japanese (the game places the cells by fixed offsets).
- Gallery/Gallery_Thumbnail_43.NCBR: 8bpp, 1D OBJ mapping (32-byte units), pixels row-major per OBJ; one 56x48
  cell, a chalkboard with らく / がき in chalk (yellow, pink) and a cat doodle. Redrawn as chalk "Doo" / "dles" in
  the same places and colours (2688 bytes: gfx.decode gives 10.5 rows of 256, gfx.preview cannot show it).

Label classes: PLATE (Nunito 900, 12 px: the two screen titles), TAB (Nunito 900, 11 px: tabs and the narrow
vertical title), PIXEL (1-bit Nunito 700, 9 px like group talk_ui, glyphs packed by ink with a 1 px gap, the way a
bitmap font is spaced), CHALK (Nunito 900, 14 px, thumbnail).
Book_Interface and the thumbnail need gfx.decode to pad a partial last row (and gfx.preview to take it): until then
their rows stay out of gfx/book_gallery.tsv; work/gfx_scratch/pending.py renders and checks them offline.
`python -X utf8 tools/gfx_book_gallery.py widths` prints each label's ink box (for the centring check).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

BOOK_BG = "_Data/Book/Book_Bg.NCGR"
BOOK_IF = "_Data/Book/Book_Interface.NCGR"
GAL_BG = "_Data/Gallery/Gallery_Bg.NCGR"
GAL_BG0 = "_Data/Gallery/Gallery_Bg0.NCBR"
GAL_IF = "_Data/Gallery/Gallery_Interface.NCBR"
THUMB = "_Data/Gallery/Gallery_Thumbnail_43.NCBR"

STYLE = dict(pal=lambda path: ("_Data/Gallery/Gallery_Bg.NCLR" if path == GAL_BG0
                               else path.rsplit(".", 1)[0] + ".NCLR"),
             rect=(0, 0, 256, 192), rotate=0, weight=900, fill=(131, 41, 0), outline=(255, 213, 90), stroke=0,
             sizes=(12, 12), lines=1)

# label classes
PLATE = dict(size=12, weight=900)
TAB = dict(size=11, weight=900)
PIXEL = dict(size=9, weight=700, gaps=(1, 0), space=4)     # 1-bit: ink gap between glyphs (tried in order)
CHALK = dict(size=14, weight=900)

BROWN = (131, 41, 0)
GREY = (65, 65, 65)
WARM = (230, 180, 172)

# Jobs per file, in tsv label order.
#   ("plate", rect, centre x, cap mid y, fill, fringe or None, class)   antialiased text on a flat plate
#   ("vplate", rect, centre y, cap mid x, fill)                      the same (TAB), rotated 90 (bottom to top)
#   ("bar", rect)                                                    Book_Bg bottom bar (1-bit on rebuilt art)
#   ("pixel", rect, fill index, outline index)                       1-bit label on clear, left aligned
#   ("cell_pixel", cell, fill index, outline index)                  the same inside an NCER cell (Book_Interface)
#   ("cell_plate", cell, cap mid y)                                  a tab inside an NCER cell (Book_Interface)
#   ("chalk", None)                                                  the thumbnail
TAB_STEP = 27
JOBS = {
    BOOK_BG: [("plate", (127, 5, 126, 15), 189.5, 12, BROWN, None, PLATE)]
    + [("plate", (28, 34 + TAB_STEP * k, 67, 14), 61.5, 41 + TAB_STEP * k, BROWN, None, TAB) for k in range(5)]
    + [("bar", (29, 172, 55, 10)), ("bar", (134, 172, 90, 10))],
    BOOK_IF: [("cell_pixel", 2, 15, 13)] + [("cell_plate", c, 12) for c in range(11, 16)],
    GAL_BG: [("plate", (70, 4, 117, 17), 128, 12, GREY, WARM, PLATE)],
    GAL_BG0: [("vplate", (12, 62, 17, 116), 119.5, 20, BROWN)],
    GAL_IF: [("pixel", (0, 112, 64, 16), 15, 2), ("pixel", (0, 128, 64, 16), 15, 2),
             ("pixel", (15, 160, 113, 16), 15, 2)],
    THUMB: [("chalk", None)],
}
PIXEL_ROOM = {(0, 112, 64, 16): 57, (0, 128, 64, 16): 57}   # px the game shows of a 64-wide top-bar label
BOOK_IF_ROOM = 57                                          # the same for Book_Interface cell 2 (end cap at +59)
SLASH_GAP = 1                                              # extra px each side of a "/" in a 1-bit label
PIXEL_CAP_MID = 7                                         # cap centre row of a 1-bit label in its 16-high rect
BAR_FILL, BAR_EDGE = 255, 59                               # Book_Bg bar label indices (white, dark green)
BAR_CAP_TOP = 172                                          # first fill row of the bar labels (as the Japanese)
TAB_CELL_CLEAR = (19, 6, 67, 13)                           # Book_Interface tab cell (112x24): between the paws
TAB_CELL_CX = 52.5                                         # (paws at x 8..17 / 87..96, JP text rows 7..17)


def labels(row):
    jobs = JOBS[row["path"]]
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert len(jp) == len(jobs) and len(en) == len(jobs), \
        f"book_gallery.tsv {row['path']}: want {len(jobs)} ' / '-separated labels, got jp {jp} en {en}"
    return list(zip(jobs, en))


# --- pixels -------------------------------------------------------------------------------------------------------

def stream(data):
    """(pixel values in file order, rgcn dict): tile after tile for tiled data, row-major for linear."""
    g = nitro_gfx.parse_rgcn(data)
    pix = g["pix"]
    if g["bits"] == 4:
        return [v for b in pix for v in (b & 15, b >> 4)], g
    return list(pix), g


def write_stream(data, vals, g):
    """data with its pixel bytes replaced by vals (file order, same length)."""
    raw = bytes(vals[i] | vals[i + 1] << 4 for i in range(0, len(vals), 2)) if g["bits"] == 4 else bytes(vals)
    assert len(raw) == len(g["pix"])
    blk = data.index(b"RAHC")
    import struct
    off = struct.unpack_from("<I", data, blk + 8 + 0x14)[0]
    out = bytearray(data)
    out[blk + 8 + off:blk + 8 + off + len(raw)] = raw
    return bytes(out)


def decoded_xy(g, p):
    """Where stream position p lands in gfx.decode's image (256 wide when the RGCN width is 0xFFFF)."""
    w = g["w"] * 8 if g["w"] != 0xFFFF else 256
    if g["linear"]:
        return p % w, p // w
    tw = w // 8
    t, k = divmod(p, 64)
    return t % tw * 8 + k % 8, t // tw * 8 + k // 8


def cell_map(data, cell):
    """{(x, y) in the cell's box: stream position} for an NCER cell of this file (1D mapping, no flips)."""
    g = nitro_gfx.parse_rgcn(data)
    unit = (32 << (g["mapping"] >> 20 & 3) if g["mapping"] & 0x10 else 32) * (2 if g["bits"] == 4 else 1)
    objs = cell
    x0 = min(o["x"] for o in objs)
    y0 = min(o["y"] for o in objs)
    out = {}
    for o in objs:
        assert not (o["hf"] or o["vf"]), "flipped OBJ in a text cell"
        start = o["tile"] * unit
        for j in range(o["h"]):
            for i in range(o["w"]):
                if g["linear"]:
                    p = start + j * o["w"] + i
                else:
                    p = start + ((j // 8) * (o["w"] // 8) + i // 8) * 64 + (j % 8) * 8 + i % 8
                out[(o["x"] - x0 + i, o["y"] - y0 + j)] = p
    return out


_CACHE = {}


def rom_file(path):
    if "rom" not in _CACHE:
        _CACHE["rom"] = gfx.orig_rom()
    return bytes(_CACHE["rom"].getFileByName(path))


def cells_of(path):
    key = ("cells", path)
    if key not in _CACHE:
        _CACHE[key] = nitro_gfx.parse_recn(rom_file(path.rsplit(".", 1)[0] + ".NCER"))[0]
    return _CACHE[key]


def nearest(c, choices, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda v: sum((p - q) ** 2 for p, q in zip(v[1], c)))[0]
    return cache[c]


def runs(points, w=256):
    """(x, y) points -> [(x, y, n, 1)] horizontal runs."""
    out, cur = [], None
    for y, x in sorted((y, x) for x, y in points):
        if cur and cur[1] == y and cur[0] + cur[2] == x:
            cur[2] += 1
        else:
            if cur:
                out.append(tuple(cur) + (1,))
            cur = [x, y, 1]
    if cur:
        out.append(tuple(cur) + (1,))
    return out


# --- drawing ------------------------------------------------------------------------------------------------------

def cap_box(f):
    b = f.getbbox("H", anchor="ls")
    return b[3] - b[1]


def text_layer(size, text, cls, fill, x, base, fringe=None):
    """RGBA layer of text, left edge x (advance box), baseline base."""
    f = gfx.font(cls["size"], cls["weight"])
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if fringe:
        halo = Image.new("L", size, 0)
        ImageDraw.Draw(halo).text((x, base), text, font=f, anchor="ls", fill=255, stroke_width=1, stroke_fill=255)
        halo = halo.point(lambda v: v * 45 // 100)
        im.paste(Image.new("RGBA", size, fringe + (255,)), (0, 0), halo)
    d.text((x, base), text, font=f, anchor="ls", fill=fill + (255,))
    return im


def plate(vals, w, pal, rect, text, cx, cap_mid, fill, fringe, cls=PLATE, vertical=False):
    """Redraw one plate label in place (vals: decoded indices). Background = each row's (column's when vertical)
    most common index in the rect; text centred on cx (cy when vertical), caps centred on cap_mid."""
    x0, y0, rw, rh = rect
    px = {(i, j): vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)}
    used = sorted(set(px.values()))
    choices = [(v, pal[v]) for v in used]
    base = Image.new("RGB", (rw, rh))
    lines = range(rw) if vertical else range(rh)
    allpx = list(px.values())
    top = pal[max(set(allpx), key=allpx.count)]
    mode = {}
    for k in lines:
        col = [px[(k, j)] for j in range(rh)] if vertical else [px[(i, k)] for i in range(rw)]
        # the plate colour of this line: its most common index near the plate's colour (not the text's)
        col = [v for v in col if sum((p - q) ** 2 for p, q in zip(pal[v], top)) < 60 ** 2] or col
        mode[k] = max(set(col), key=col.count)
    base.putdata([pal[mode[i if vertical else j]] for j in range(rh) for i in range(rw)])
    f = gfx.font(cls["size"], cls["weight"])
    tw = f.getlength(text)
    cap = cap_box(f)
    if vertical:
        # unrotated layer: long side = rh (u), short side = rw (v); rotate 90 ccw: (u, v) -> (v, rh - 1 - u)
        lw, lh = rh, rw
        u = (rh - 1 - (cx - y0)) - tw / 2 + 0.5
        layer = text_layer((lw, lh), text, cls, fill, u, cap_mid - x0 + cap / 2)
        layer = layer.rotate(90, expand=True)
    else:
        layer = text_layer((rw, rh), text, cls, fill, cx - x0 - tw / 2 + 0.5, cap_mid - y0 + cap / 2, fringe)
    bb = layer.getbbox()
    if not bb or bb[0] < 1 or bb[1] < 0 or bb[2] > rw - 1 or bb[3] > rh:
        raise SystemExit(f"gfx_book_gallery: '{text}' ink {bb} leaves its {rw}x{rh} rect at {(x0, y0)}")
    img = base.convert("RGBA")
    img.alpha_composite(layer)
    img = img.convert("RGB")
    cache = {}
    for j in range(rh):
        for i in range(rw):
            vals[(y0 + j) * w + x0 + i] = nearest(img.getpixel((i, j)), choices, cache)
    return bb


def pixel_mask(text, w, h, x=1, centre=None):
    """(fill set, outline set) of a 1-bit label: hinted mono Nunito, 8-neighbour outline. Fill ink starts at column
    x (or is centred on `centre`); the first letter spacing in PIXEL['tracks'] whose fill fits w - 1 px."""
    f = gfx.font(PIXEL["size"], PIXEL["weight"])
    cap = cap_box(f)
    glyph = {}
    for ch in set(text) - {" "}:
        im = Image.new("L", (30, h), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((8, PIXEL_CAP_MID + cap / 2), ch, font=f, anchor="ls", fill=255)
        p = im.load()
        pts = [(i, j) for j in range(h) for i in range(30) if p[i, j] >= 128]
        lo = min(i for i, _ in pts)
        glyph[ch] = ({(i - lo, j) for i, j in pts}, max(i for i, _ in pts) - lo + 1)
    for gap in PIXEL["gaps"]:
        # bitmap-font packing: each glyph's ink starts `gap` px after the previous glyph's ink
        on, pos = set(), 8
        for k, ch in enumerate(text):
            if ch == " ":
                pos += PIXEL["space"] - gap
                continue
            pts, gw = glyph[ch]
            on |= {(pos + i, j) for i, j in pts}
            pos += gw + gap + (SLASH_GAP if "/" in text[k:k + 2] else 0)
        if not on:
            raise SystemExit(f"gfx_book_gallery: '{text}' draws nothing")
        lo, hi = min(i for i, _ in on), max(i for i, _ in on)
        shift = x - lo if centre is None else round(centre - (lo + hi) / 2)
        on = {(i + shift, j) for i, j in on}
        if min(i for i, _ in on) >= 1 and max(i for i, _ in on) <= w - 2:
            break
    else:
        raise SystemExit(f"gfx_book_gallery: '{text}' does not fit {w} px at {PIXEL['size']} px")
    ring = {(i + a, j + b) for i, j in on for a in (-1, 0, 1) for b in (-1, 0, 1)} - on
    ring = {(i, j) for i, j in ring if 0 <= i < w and 0 <= j < h}
    if any(j < 1 or j > h - 2 for _, j in on):
        raise SystemExit(f"gfx_book_gallery: '{text}' leaves the {h} px rows")
    return on, ring


def pixel(vals, w, rect, text, fill, edge, room=None):
    x0, y0, rw, rh = rect
    on, ring = pixel_mask(text, room or rw, rh)
    for j in range(rh):
        for i in range(rw):
            vals[(y0 + j) * w + x0 + i] = fill if (i, j) in on else edge if (i, j) in ring else 0
    return on


def inpaint(img, unknown):
    """Fill the unknown (255) pixels of an RGB image by diffusing the known ones in."""
    known = unknown.point(lambda v: 0 if v else 255)
    raw, kn = img.tobytes(), known.tobytes()
    seen = [tuple(raw[3 * k:3 * k + 3]) for k in range(len(kn)) if kn[k]]
    mean = tuple(sum(c[i] for c in seen) // max(1, len(seen)) for i in range(3))
    cur = Image.composite(img, Image.new("RGB", img.size, mean), known)
    for r in (6, 4, 3, 2, 1, 1):
        for _ in range(6):
            cur = Image.composite(img, cur.filter(ImageFilter.BoxBlur(r)), known)
    return cur


def bar(vals, w, pal, rect, text):
    """Book_Bg bottom bar: rebuild the strip under the old label, draw the 1-bit label centred."""
    x0, y0, rw, rh = rect
    m = 2                                   # known strip rows/columns around the rect feed the diffusion
    X0, Y0, RW, RH = x0, y0 - m, rw, rh + m
    region = Image.new("RGB", (RW, RH))
    idx = [vals[(Y0 + j) * w + X0 + i] for j in range(RH) for i in range(RW)]
    region.putdata([pal[v] for v in idx])
    unknown = Image.new("L", (RW, RH), 0)
    unknown.putdata([255 if (k // RW >= m and v in (BAR_FILL, BAR_EDGE)) else 0 for k, v in enumerate(idx)])
    art = inpaint(region, unknown)
    used = sorted({v for k, v in enumerate(idx) if k // RW >= m} - {BAR_FILL, BAR_EDGE})
    choices = [(v, pal[v]) for v in used]
    f = gfx.font(PIXEL["size"], PIXEL["weight"])
    cap = cap_box(f)
    on, ring = pixel_mask(text, rw, 16, centre=(rw - 1) / 2)
    # move the fill's top row to BAR_CAP_TOP (the Japanese fill top)
    dy = BAR_CAP_TOP - y0 - min(j for _, j in on)
    on = {(i, j + dy) for i, j in on}
    ring = {(i, j + dy) for i, j in ring}
    if any(not (0 <= j < rh) for _, j in on):
        raise SystemExit(f"gfx_book_gallery: bar label '{text}' leaves rows {y0}..{y0 + rh - 1}")
    cache = {}
    for j in range(rh):
        for i in range(rw):
            if (i, j) in on:
                v = BAR_FILL
            elif (i, j) in ring:
                v = BAR_EDGE
            else:
                v = nearest(art.getpixel((i, j + m)), choices, cache)
            vals[(y0 + j) * w + x0 + i] = v
    return on


# --- Book_Interface (cells, stream order) --------------------------------------------------------------------------

def _redraw_book_if(data, pal, row):
    vals, g = stream(data)
    out = list(vals)
    cells = cells_of(row["path"])
    prev = []
    for job, text in labels(row):
        kind, ci = job[0], job[1]
        cm = cell_map(data, cells[ci])
        cw = max(x for x, _ in cm) + 1
        ch = max(y for _, y in cm) + 1
        bank = cells[ci][0]["pal"]
        sub = pal[bank * 16:(bank + 1) * 16]
        grid = [out[cm[(i, j)]] for j in range(ch) for i in range(cw)]
        if text:
            if kind == "cell_pixel":
                _, _, fill, edge = job
                on, ring = pixel_mask(text, BOOK_IF_ROOM, ch)
                grid = [fill if (i, j) in on else edge if (i, j) in ring else 0
                        for j in range(ch) for i in range(cw)]
            else:
                plate(grid, cw, sub, TAB_CELL_CLEAR, text, TAB_CELL_CX, job[2], BROWN, None, TAB)
            for j in range(ch):
                for i in range(cw):
                    out[cm[(i, j)]] = grid[j * cw + i]
        im = Image.new("RGB", (cw, ch))
        im.putdata([sub[v] if v else (40, 40, 40) for v in grid])
        prev.append(im)
    return write_stream(data, out, g), stack(prev)


def stack(ims, bg=(255, 0, 255)):
    sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 2 for i in ims)), bg)
    y = 0
    for im in ims:
        sheet.paste(im, (0, y))
        y += im.height + 2
    return sheet


def _changed_book_if(row):
    """Decoded-space points of every cell pixel a label with English touches."""
    data = rom_file(row["path"])
    g = nitro_gfx.parse_rgcn(data)
    cells = cells_of(row["path"])
    pts = set()
    for job, text in labels(row):
        if text:
            pts |= {decoded_xy(g, p) for p in cell_map(data, cells[job[1]]).values()}
    return pts


# --- thumbnail (chalk) --------------------------------------------------------------------------------------------

# Cell areas holding らく (x 4..33, y 2..17) and がき (x 23..53, y 20..36); the cat (x 1..20, y 24..40), the
# sparkles and the chalk underlines lie outside the chalk-coloured strokes and are kept.
THUMB_CLEAR = [(2, 1, 34, 18), (21, 19, 34, 19)]
CHALK_YELLOW, CHALK_PINK = (246, 246, 82), (255, 164, 189)
CHALK_CORE = 50                                     # RGB distance from yellow / pink that counts as a word stroke
# English lines: (centre x, cap centre y) in the cell; letters alternate yellow / pink from each line's start
THUMB_LINES = [(19, 9), (38.5, 28)]


def _redraw_thumb(data, pal, row):
    vals, g = stream(data)
    out = list(vals)
    cell = cells_of(row["path"])[0]
    cm = cell_map(data, cell)
    cw = max(x for x, _ in cm) + 1
    ch = max(y for _, y in cm) + 1
    grid = [out[cm[(i, j)]] for j in range(ch) for i in range(cw)]
    (_, text), = labels(row)
    if text:
        chalk(grid, cw, pal, text)
        for j in range(ch):
            for i in range(cw):
                out[cm[(i, j)]] = grid[j * cw + i]
    im = Image.new("RGB", (cw, ch))
    im.putdata([pal[v] for v in grid])
    return write_stream(data, out, g), im


def _dist(a, b):
    return sum((p - q) ** 2 for p, q in zip(a, b)) ** .5


def chalk(grid, cw, pal, text):
    """Rub out the two chalk words (yellow / pink strokes in THUMB_CLEAR, grown 1 px for their soft edge; the board
    under them diffused in from around), then write the English in chalk: line k centred on THUMB_LINES[k], letters
    alternating yellow / pink, hard edged."""
    lines = text.split("|")
    assert len(lines) == len(THUMB_LINES), f"gfx_book_gallery: thumbnail wants {len(THUMB_LINES)} lines 'a|b'"
    ch = len(grid) // cw
    img = Image.new("RGB", (cw, ch))
    img.putdata([pal[v] for v in grid])
    inside = Image.new("L", (cw, ch), 0)
    for x, y, w, h in THUMB_CLEAR:
        inside.paste(255, (x, y, x + w, y + h))
    core = Image.new("L", (cw, ch), 0)
    core.putdata([255 if min(_dist(pal[v], CHALK_YELLOW), _dist(pal[v], CHALK_PINK)) < CHALK_CORE else 0
                  for v in grid])
    unknown = Image.composite(core.filter(ImageFilter.MaxFilter(3)), Image.new("L", (cw, ch), 0), inside)
    art = inpaint(img, unknown)
    f = gfx.font(CHALK["size"], CHALK["weight"])
    cap = cap_box(f)
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for line, (cx, cy) in zip(lines, THUMB_LINES):
        pos = cx - f.getlength(line) / 2
        for k, c in enumerate(line):
            d.text((pos, cy + cap / 2), c, font=f, anchor="ls", fill=(CHALK_YELLOW, CHALK_PINK)[k % 2] + (255,))
            pos += f.getlength(c)
    layer.putalpha(layer.getchannel("A").point(lambda v: 255 if v >= 110 else 0))   # chalk: hard edge
    bb = layer.getbbox()
    if not bb:
        raise SystemExit("gfx_book_gallery: thumbnail text draws nothing")
    lay_in = Image.composite(layer.getchannel("A"), Image.new("L", (cw, ch), 0), inside)
    if lay_in.getbbox() is None or sum(layer.getchannel("A").tobytes()) != sum(lay_in.tobytes()):
        raise SystemExit(f"gfx_book_gallery: thumbnail text {text} leaves {THUMB_CLEAR}")
    art = art.convert("RGBA")
    art.alpha_composite(layer)
    art = art.convert("RGB")
    used = sorted(set(grid) - {0})
    choices = [(v, pal[v]) for v in used]
    cache = {}
    change = Image.composite(Image.new("L", (cw, ch), 255), unknown, layer.getchannel("A"))
    for x, y, w, h in THUMB_CLEAR:
        for j in range(y, y + h):
            for i in range(x, x + w):
                if change.getpixel((i, j)):
                    grid[j * cw + i] = nearest(art.getpixel((i, j)), choices, cache)
    return bb


def _changed_thumb(row):
    data = rom_file(row["path"])
    g = nitro_gfx.parse_rgcn(data)
    cm = cell_map(data, cells_of(row["path"])[0])
    pts = set()
    for x, y, w, h in THUMB_CLEAR:
        pts |= {decoded_xy(g, cm[(i, j)]) for j in range(y, y + h) for i in range(x, x + w)}
    return pts


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    if row["path"] == BOOK_IF:
        return _redraw_book_if(data, pal, row)
    if row["path"] == THUMB:
        return _redraw_thumb(data, pal, row)
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    sub = pal[:256]
    for job, text in labels(row):
        if not text:
            continue
        kind = job[0]
        if kind == "plate":
            _, rect, cx, cap_mid, fill, fringe, cls = job
            plate(out, w, sub, rect, text, cx, cap_mid, fill, fringe, cls)
        elif kind == "vplate":
            _, rect, cy, cap_mid, fill = job
            plate(out, w, sub, rect, text, cy, cap_mid, fill, None, TAB, vertical=True)
        elif kind == "bar":
            bar(out, w, sub, job[1], text)
        elif kind == "pixel":
            _, rect, fill, edge = job
            pixel(out, w, rect, text, fill, edge, PIXEL_ROOM.get(rect))
        else:
            raise SystemExit(f"gfx_book_gallery: no drawing for {kind} in {row['path']}")
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, sub)


def rects(row):
    if row["path"] == BOOK_IF:
        return runs(_changed_book_if(row))
    if row["path"] == THUMB:
        return runs(_changed_thumb(row))
    return [job[1] for job, text in labels(row) if text]


def widths():
    """Ink box of every English label (x0, y0, x1, y1 exclusive), in its file's decoded / cell coordinates."""
    import csv
    with open(gfx.GFX / "book_gallery.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if not row["en"].strip():
                continue
            data = rom_file(row["path"])
            pal = nitro_gfx.parse_rlcn(rom_file(STYLE["pal"](row["path"])))
            if row["path"] in (BOOK_IF, THUMB):
                print(f"{row['path']}\t(cells: see the render)")
                continue
            vals, w, h, g = gfx.decode(data)
            for job, text in labels(row):
                if not text:
                    continue
                out = list(vals)
                kind, rect = job[0], job[1]
                if kind == "plate":
                    plate(out, w, pal, rect, text, job[2], job[3], job[4], job[5], job[6])
                elif kind == "vplate":
                    plate(out, w, pal, rect, text, job[2], job[3], job[4], None, TAB, vertical=True)
                elif kind == "bar":
                    bar(out, w, pal, rect, text)
                else:
                    pixel(out, w, rect, text, job[2], job[3], PIXEL_ROOM.get(rect))
                pts = [(i % w, i // w) for i, (a, b) in enumerate(zip(vals, out)) if a != b]
                if pts:
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    print(f"{row['path'].split('/')[-1]}\t{text}\trect {rect}\tchanged x {min(xs)}..{max(xs)} "
                          f"y {min(ys)}..{max(ys)} ({max(xs) - min(xs) + 1} px)")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
