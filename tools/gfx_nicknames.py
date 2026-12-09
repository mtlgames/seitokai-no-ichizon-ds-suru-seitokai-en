"""gfx_nicknames.py: group module for the Epithets screen (Title/), see tools/gfx.py.

Files (all cell banks except the BG; the NCBRs are 1D-linear, so an OBJ's pixels are stored row-major from
tile * 128 bytes; gfx.decode's 256-wide image is that byte stream, not the picture):

    Title_Contents_TEX_NN_m.NCBR  8bpp, one cell (224x72): the description card of epithet NN
    Title_TEX_00_m.NCBR           4bpp, 60 cells: per epithet k a "????" plate (shared tiles), the plate (48x16,
                                  palette 0) and the highlighted plate (96x16, palette 1)
    Title_TEX_01_m.NCBR           4bpp: the confirm card "これが俺の二つ名だ・・・！ はい いいえ" (232x128), the
                                  highlighted はい / いいえ buttons (palette 1) and a 144x24 strip over the card
    Title_BG_00_m.NCGR            8bpp tiled BG with the 二つ名 title plate

The OBJ tables below are constants copied from the NCER files (they never change), so rects() is constant data.
Each piece is composed into a picture, the background under the text is rebuilt (a clean column of the art copied
across, or the flat fill), the English drawn in RGB and every touched pixel mapped to the nearest colour among the
indices the original area used (by the piece's palette), then scattered back into the stream.

gfx/nicknames.tsv, en column (' / ' separates the texts):
    cards     "title / reading / description"  (drawn as <title>, [reading]; description on 1-2 lines, '|' forces)
    TEX_00    the 20 epithets in table order; '|' = line break on the small 48x16 plate ('-|' after a hyphen,
              '~|' a soft hyphen shown only when broken); the highlighted plate shows the label on one line
    TEX_01    "card line / Yes / No / banner"
    BG        the screen title
Review: work/gfx_scratch/nick_view.py renders the pieces before | after (the stream preview is not a picture).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402

UNIT = 128  # bytes per NCBR tile-number step (RGCN mapping 0x200010)

# (x, y, w, h, tile) of each OBJ, x/y relative to the piece's top-left
CARD = [(0, 0, 64, 64, 0), (64, 0, 64, 64, 32), (128, 0, 64, 64, 64), (192, 0, 32, 64, 96)] + \
       [(32 * i, 64, 32, 8, 112 + 2 * i) for i in range(7)]
DIALOG = [(0, 0, 64, 64, 0), (64, 0, 64, 64, 16), (128, 0, 64, 64, 32), (192, 0, 32, 64, 48),
          (224, 0, 8, 32, 56), (224, 32, 8, 32, 57), (0, 64, 64, 64, 58), (64, 64, 64, 64, 74),
          (128, 64, 64, 64, 90), (192, 64, 32, 64, 106), (224, 64, 8, 32, 114), (224, 96, 8, 32, 115)]
YES = [(0, 0, 32, 16, 116)]                          # at card (62, 100)
NO = [(0, 0, 32, 16, 118), (32, 0, 8, 16, 120)]      # at card (124, 100)
STRIP = [(32 * i, 0, 32, 16, 128 + 2 * i) for i in range(4)] + [(128, 0, 16, 16, 136)] + \
        [(32 * i, 16, 32, 8, 137 + i) for i in range(4)] + [(128, 16, 16, 8, 141)]  # at card (41, 98)


def plate(k):
    return [(0, 0, 32, 16, 3 + 9 * k), (32, 0, 16, 16, 5 + 9 * k)]


def plate_hl(k):
    return [(32 * i, 0, 32, 16, 6 + 9 * k + 2 * i) for i in range(3)]


def size(objs):
    return max(x + w for x, y, w, h, t in objs), max(y + h for x, y, w, h, t in objs)


def index_map(objs, bits):
    """{(vx, vy): offset in the decoded pixel list} for a piece."""
    ppu = UNIT * 8 // bits
    out = {}
    for x, y, w, h, t in objs:
        for j in range(h):
            for i in range(w):
                out[(x + i, y + j)] = t * ppu + j * w + i
    return out


def compose(vals, objs, bits):
    """The piece as a 2D list of palette indices [y][x]."""
    w, h = size(objs)
    m = index_map(objs, bits)
    return [[vals[m[(i, j)]] if (i, j) in m else 0 for i in range(w)] for j in range(h)]


def scatter(out, objs, bits, grid):
    for (i, j), k in index_map(objs, bits).items():
        out[k] = grid[j][i]


def offset_rects(objs, bits, area=None):
    """Decoded-image rects (x, y, w, 1 rows, split at the 256 px line) of the piece's pixels inside area."""
    ax, ay, aw, ah = area or (0, 0) + size(objs)
    m = index_map(objs, bits)
    offs = sorted(k for (i, j), k in m.items() if ax <= i < ax + aw and ay <= j < ay + ah)
    rs, start, prev = [], None, None
    for k in offs + [None]:
        if start is not None and (k is None or k != prev + 1 or k % 256 == 0):
            rs.append((start % 256, start // 256, prev - start + 1, 1))
            start = None
        if k is not None and start is None:
            start = k
        prev = k
    return rs


def grid_image(grid, pal):
    im = Image.new("RGB", (len(grid[0]), len(grid)))
    im.putdata([pal[v] for row in grid for v in row])
    return im


# --- files, pieces, text classes ----------------------------------------------------------------------------------

CARD_PATH = "_Data/Title/Title_Contents_TEX_%02d_m.NCBR"
PLATES = "_Data/Title/Title_TEX_00_m.NCBR"
DIALOG_PATH = "_Data/Title/Title_TEX_01_m.NCBR"
BG = "_Data/Title/Title_BG_00_m.NCGR"
CARDS = {CARD_PATH % k: k for k in range(20)}


def pal_path(path):
    if path in CARDS:
        return "_Data/Title/Title_Contents_TEX.NCLR"
    return path.rsplit(".", 1)[0] + ".NCLR"


# One font (Nunito), size, weight and colours per label class.
CLASSES = {
    # description cards: dark brown on the flat yellow card, anti-aliased (8bpp ramp)
    "card_title": dict(size=15, weight=900, fill=(123, 41, 0)),
    "card_reading": dict(size=11, weight=800, fill=(123, 41, 0), space=1),
    "card_desc": dict(size=12, weight=800, fill=(123, 41, 0), space=1),
    # plate list: white on the brown 48x16 plate (two lines), dark brown on the yellow 96x16 highlighted plate
    "plate": dict(size=7, weight=800, fill=(255, 255, 255)),
    "plate_hl": dict(size=9, weight=700, fill=(139, 49, 0)),
    # confirm card: brown text; the highlighted Yes/No and the "Confirmed!" banner orange with a white outline
    "dialog": dict(size=13, weight=800, fill=(131, 41, 0)),
    "button_hl": dict(size=13, weight=800, fill=(255, 148, 0), outline=(255, 255, 255), stroke=1),
    "banner": dict(size=18, weight=900, fill=(255, 148, 0), outline=(255, 255, 255), stroke=2),
    # screen title plate (as the menu title plate: Nunito 800, dark brown; 13 px, -1 px spacing to clear the paws)
    "title": dict(size=13, weight=800, fill=(123, 41, 0), track=-1),
}

STYLE = dict(pal=pal_path, rect=(0, 0, 216, 72), rotate=0, weight=800, fill=(123, 41, 0), outline=(255, 255, 255),
             stroke=0, sizes=(15, 7), lines=2, classes=CLASSES)

# piece geometry: card text area; plate rebuild areas; confirm card areas (piece coordinates)
CARD_RECT = (0, 0, 216, 72)          # the yellow card (x 216..223 is transparent); clean column x 2
CARD_W = 204                          # widest text line on the card
PLATE_RECT = (0, 0, 48, 14)          # rows 14-15 stay transparent; clean column x 0
PLATE_HL_RECT = (5, 1, 85, 12)       # rebuilt between the rounded ends from clean column x 12
PLATE_HL_TEXT = (2, 1, 92, 12)       # text may reach into the ends' yellow (x 2..93 on rows 3..10)
DLG_RECT = (14, 80, 204, 38)         # card interior around the text; clean column x 20
DLG_CX, DLG_CAP1, DLG_CAP2 = 113, 86, 104   # centre x; cap tops of line 1 and of Yes/No
YES_CX, NO_CX = 78, 144              # card x of the Yes / No button centres (overlay pieces at x 62 and 124)
YES_RECT, NO_RECT = (0, 0, 29, 16), (0, 0, 40, 16)   # Yes piece x 29..31 is transparent
STRIP_RECT = (0, 0, 144, 22)         # rows 22-23 transparent
BG_RECT = (102, 3, 52, 18)           # title plate between the paw prints; clean column x 104
BG_CX, BG_CAP = 128, 7


def rects(row):
    p = row["path"]
    if p in CARDS:
        return offset_rects(CARD, 8, CARD_RECT)
    if p == PLATES:
        out = []
        for k in range(20):
            out += offset_rects(plate(k), 4, PLATE_RECT) + offset_rects(plate_hl(k), 4, PLATE_HL_TEXT)
        return out
    if p == DIALOG_PATH:
        return (offset_rects(DIALOG, 4, DLG_RECT) + offset_rects(YES, 4, YES_RECT) + offset_rects(NO, 4, NO_RECT)
                + offset_rects(STRIP, 4, STRIP_RECT))
    if p == BG:
        return [BG_RECT]
    raise KeyError(p)


def parts(row, n):
    out = [s.strip() for s in row["en"].split(" / ")]
    assert len(out) == n, f"nicknames.tsv {row['path']}: want {n} ' / '-separated texts, got {out}"
    return out


def one_line(s):
    """A plate label on one line: '|' is a line break on the small plate ('~|' a soft hyphen, '-|' after a hyphen)."""
    return s.replace("~|", "").replace("-|", "-").replace("|", " ")


def plate_lines(s):
    return s.replace("~|", "-|").split("|")


# --- drawing ------------------------------------------------------------------------------------------------------

def font(cls):
    c = CLASSES[cls]
    return gfx.font(c["size"], c["weight"])


def advance(f, text, track, space=0):
    """x of each glyph and the total advance: track px between letters, space px extra per word gap."""
    def extra(i):
        return i * track + text[:i].count(" ") * space
    xs = [f.getlength(text[:i]) + extra(i) for i in range(len(text))]
    return xs, f.getlength(text) + extra(len(text) - 1)


def width(text, cls):
    c = CLASSES[cls]
    return advance(font(cls), text, c.get("track", 0), c.get("space", 0))[1] + 2 * c.get("stroke", 0)


def draw(im, text, cls, cx, cap_top):
    """Draw text of a class on RGBA im, centred on x cx, the cap height starting at row cap_top."""
    c = CLASSES[cls]
    f = font(cls)
    track, space = c.get("track", 0), c.get("space", 0)
    xs, tw = advance(f, text, track, space)
    x0 = round(cx - tw / 2)
    y0 = cap_top - f.getbbox("H")[1]
    d = ImageDraw.Draw(im)
    kw = dict(font=f, fill=c["fill"] + (255,))
    if c.get("stroke"):
        kw.update(stroke_width=c["stroke"], stroke_fill=c["outline"] + (255,))
    if track or space:
        for x, ch in zip(xs, text):
            d.text((x0 + x, y0), ch, **kw)
    else:
        d.text((x0, y0), text, **kw)


def cap(cls):
    b = font(cls).getbbox("H")
    return b[3] - b[1]


def rebuild(grid, rect, col=None, flat=None):
    """Rebuild the background under rect: copy column col of the art across it (or fill with index flat)."""
    x0, y0, w, h = rect
    for j in range(y0, y0 + h):
        for i in range(x0, x0 + w):
            grid[j][i] = flat if flat is not None else grid[j][col]


def put(grid, orig, rect, layer, pal):
    """Composite the RGBA layer (piece-sized) over the rebuilt grid inside rect; every pixel the layer touches maps
    to the nearest colour (by pal) among the indices the original rect used (index 0, transparent, excluded)."""
    x0, y0, w, h = rect
    used = sorted({orig[j][i] for j in range(y0, y0 + h) for i in range(x0, x0 + w)} - {0})
    choices = [(v, pal[v]) for v in used]
    cache = {}
    for j in range(y0, y0 + h):
        for i in range(x0, x0 + w):
            r, g, b, a = layer.getpixel((i, j))
            if not a:
                continue
            bg = pal[grid[j][i]]
            c = tuple(round((p * a + q * (255 - a)) / 255) for p, q in zip((r, g, b), bg))
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
            grid[j][i] = cache[c]


def layer_for(objs):
    return Image.new("RGBA", size(objs), (0, 0, 0, 0))


def card(vals, pal, row):
    title, reading, desc = parts(row, 3)
    grid = compose(vals, CARD, 8)
    orig = [r[:] for r in grid]
    rebuild(grid, CARD_RECT, col=2)
    lay = layer_for(CARD)
    cx = CARD_RECT[2] // 2
    assert width(f"<{title}>", "card_title") <= CARD_W, title
    assert width(f"[{reading}]", "card_reading") <= CARD_W, reading
    draw(lay, f"<{title}>", "card_title", cx, 4)
    draw(lay, f"[{reading}]", "card_reading", cx, 21)
    f = font("card_desc")
    if "|" in desc:
        lines = desc.split("|")
    elif width(desc, "card_desc") <= CARD_W:
        lines = [desc]
    else:
        lines = gfx.split(desc.split(" "), 2, f)
    assert len(lines) <= 2 and all(width(s, "card_desc") <= CARD_W for s in lines), lines
    tops = [48] if len(lines) == 1 else [41, 55]
    for s, top in zip(lines, tops):
        draw(lay, s, "card_desc", cx, top)
    put(grid, orig, CARD_RECT, lay, pal)
    return grid, [(CARD, grid)]


def plates(vals, pal, row):
    labels = parts(row, 20)
    out = []
    for k, lab in enumerate(labels):
        # normal plate (palette 0): white, two lines unless the label fits on one
        g = compose(vals, plate(k), 4)
        orig = [r[:] for r in g]
        rebuild(g, PLATE_RECT, col=0)
        lay = layer_for(plate(k))
        lines = plate_lines(lab)
        if len(lines) == 1 or width(one_line(lab), "plate") <= 46:
            lines = [one_line(lab)]
        assert len(lines) <= 2 and all(width(s, "plate") <= 46 for s in lines), (lab, [width(s, "plate") for s in lines])
        tops = [4] if len(lines) == 1 else [0, 7]
        for s, top in zip(lines, tops):
            draw(lay, s, "plate", 24, top)
        put(g, orig, PLATE_RECT, lay, pal[0:16])
        out.append((plate(k), g))
        # highlighted plate (palette 1): dark brown, one line
        g = compose(vals, plate_hl(k), 4)
        orig = [r[:] for r in g]
        rebuild(g, PLATE_HL_RECT, col=12)
        lay = layer_for(plate_hl(k))
        s = one_line(lab)
        assert width(s, "plate_hl") <= PLATE_HL_TEXT[2] - 1, (s, width(s, "plate_hl"))
        draw(lay, s, "plate_hl", 48, 7 - cap("plate_hl") // 2)
        put(g, orig, PLATE_HL_TEXT, lay, pal[16:32])
        out.append((plate_hl(k), g))
    return None, out


def dialog(vals, pal, row):
    line, yes, no, banner = parts(row, 4)
    out = []
    g = compose(vals, DIALOG, 4)
    orig = [r[:] for r in g]
    rebuild(g, DLG_RECT, col=20)
    lay = layer_for(DIALOG)
    assert width(line, "dialog") <= DLG_RECT[2] - 8, line
    draw(lay, line, "dialog", DLG_CX, DLG_CAP1)
    draw(lay, yes, "dialog", YES_CX, DLG_CAP2)
    draw(lay, no, "dialog", NO_CX, DLG_CAP2)
    put(g, orig, DLG_RECT, lay, pal[0:16])
    out.append((DIALOG, g))
    # highlighted buttons (palette 1), drawn at the same place as the card's Yes / No
    for objs, rect, text, cx in ((YES, YES_RECT, yes, YES_CX - 62), (NO, NO_RECT, no, NO_CX - 124)):
        g = compose(vals, objs, 4)
        orig = [r[:] for r in g]
        rebuild(g, rect, flat=6)
        lay = layer_for(objs)
        assert width(text, "button_hl") <= rect[2], text
        draw(lay, text, "button_hl", cx, DLG_CAP2 - 100)
        put(g, orig, rect, lay, pal[16:32])
        out.append((objs, g))
    # the "Confirmed!" strip over the card's lower half
    g = compose(vals, STRIP, 4)
    orig = [r[:] for r in g]
    rebuild(g, STRIP_RECT, flat=6)
    lay = layer_for(STRIP)
    assert width(banner, "banner") <= STRIP_RECT[2] - 8, banner
    draw(lay, banner, "banner", 72, 11 - cap("banner") // 2)
    put(g, orig, STRIP_RECT, lay, pal[16:32])
    out.append((STRIP, g))
    return None, out


def bg_title(vals, w, pal, row):
    h = len(vals) // w
    grid = [vals[j * w:(j + 1) * w] for j in range(h)]
    orig = [r[:] for r in grid]
    rebuild(grid, BG_RECT, col=104)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    text = row["en"].strip()
    assert width(text, "title") <= BG_RECT[2] - 2, (text, width(text, "title"))
    draw(lay, text, "title", BG_CX, BG_CAP)
    put(grid, orig, BG_RECT, lay, pal)
    return [v for r in grid for v in r]


def pieces(data, pal, row):
    """[(objs, new index grid)] of a cell-bank row (for previews)."""
    vals, w, h, g = gfx.decode(data)
    p = row["path"]
    if p in CARDS:
        return card(vals, pal, row)[1]
    if p == PLATES:
        return plates(vals, pal, row)[1]
    if p == DIALOG_PATH:
        return dialog(vals, pal, row)[1]
    raise KeyError(p)


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    if row["path"] == BG:
        out = bg_title(vals, w, pal, row)
        return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)
    bits = g["bits"]
    out = list(vals)
    for objs, grid in pieces(data, pal, row):
        scatter(out, objs, bits, grid)
    # preview of the stored pixel stream under palette 0, like gfx.py's render of the original
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)
