"""gfx_title.py: the title screen (graphics group "title", tools/gfx.py loads this module).

gfx/title.tsv rows; for MainTitle_Obj_d the jp and en fields hold the labels separated by " / " (same order), and a
"|" inside a label breaks it into lines. Logos use "|" for their lines.
- MainTitle/MainTitle_Obj_d.NCGR: 8bpp tiled OBJ sheet, 1D mapping, 128-byte units (MainTitle_Obj_d.NCER). Cells 0..9
  are the five menu items, each twice: even = normal (orange fill, 2 px brown outline, brown shadow down-right; indices
  222..240), odd = highlighted (white fill, 2 px orange outline; 239..255). Index 0 is clear; the bottom screen puts
  each cell's origin on the centre of a green bar, so the label is centred on the origin. Cell sizes: 88x24 (0..5),
  160x24 (6, 7), 120x24 (8, 9); the origin is 19 rows below the cell top. Cell 10 (256x32, origin row -65) is the
  copyright: white, 1 px orange (index 231) outline, no antialiasing, left-aligned at x 2.
  Menu class: Nunito 900, 15 px, letter spacing -1, stroke 2 (the widest that fits "Sugisaki Chapter" in its 120 px
  cell), baseline row 16 of the cell. Copyright class: Nunito 700, 10 px, unsmoothed, three lines (baselines 8, 18, 28).
- MainTitle/MainTitle_Tex05_u.NCBR: 8bpp linear, one 256x88 cell (index 0 clear), the top-screen logo over the sky:
  white-to-cream title with a 2 px tan outline, yellow subtitle with a 2 px white outline. English: "The Student
  Council's" (20 px) over "Discretion" (36 px), then "~ The Student Council Goes DS ~" (14 px, the banner's subtitle).
- MainTitle/bg_00..03.NCGR: 8bpp tiled 256x192 screens (identity NSCR), the same art and logo place as the save
  screens' BackUp/Backup_BG_0N_s (logo bottom right in 00/02, bottom left in 01/03): redrawn exactly as group
  backup does (rebuild the logo's pixels by diffusing the art in, white 14 px Nunito 900, 2 px orange outline, soft
  white halo, two lines), so both screens show the same logo. The large faint seal behind the heroine (碧陽学園生徒会
  公認, mostly hidden by her) stays, as on the save screens.
- MainTitle/Title03.NCGR: 8bpp tiled 256x192 splash, the logo on flat (238,238,238): cleared to that colour and
  redrawn as the top logo's two title lines, white-to-cream with a 1 px warm edge and a soft orange glow.
- MainTitle/word_00.NCBR: 8bpp linear, one 64x96 cell (two OBJs), dark vertical text 画面をタッチして下さい on an
  opaque cyan ramp (indices 1..16). English: "Touch|the|screen", three centred lines, Nunito 800 14 px.
Everything is drawn in RGB and mapped to the nearest colour among the indices the original area used; on OBJ cells
pixels under alpha 128 become index 0. `python -X utf8 tools/gfx_title.py widths` prints each label's ink box.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

D = "_Data/MainTitle/"
OBJ = D + "MainTitle_Obj_d.NCGR"
LOGO = D + "MainTitle_Tex05_u.NCBR"
SPLASH = D + "Title03.NCGR"
TOUCH = D + "word_00.NCBR"
BGS = {D + f"bg_0{n}.NCGR": n % 2 for n in range(4)}          # 0 = logo bottom right, 1 = bottom left

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 256, 192), rotate=0,
             weight=900, fill=(255, 148, 0), outline=(148, 90, 0), stroke=2, sizes=(15, 15), lines=1)

# --- classes ------------------------------------------------------------------------------------------------------
MENU = dict(size=15, weight=900, track=-1, stroke=2, base=16)            # base: baseline row in the 24-row cell
MENU_NORMAL = dict(fill=(255, 148, 0), edge=(148, 90, 0), shadow=(1, 1))
MENU_HIGH = dict(fill=(255, 255, 255), edge=(255, 148, 0), shadow=None)
COPY = dict(size=10, weight=700, x=2, bases=(8, 18, 28), fill=(255, 255, 255), edge=(205, 123, 0))

TITLE_FILL = ((255, 255, 255), (255, 246, 222))                          # top -> bottom of each line
TILDE_SCALE, TILDE_GAP = 1.6, 3                                          # the subtitle's waves (JP ～)
TITLE_EDGE = (246, 180, 90)
SUB_FILL = ((255, 230, 106), (255, 205, 8))
SUB_EDGE = (255, 255, 255)
# top logo lines: (size, baseline row, fill gradient, edge colour), centred on x 128 of the 256x88 cell
LOGO_LINES = [(20, 22, TITLE_FILL, TITLE_EDGE), (36, 56, TITLE_FILL, TITLE_EDGE), (14, 79, SUB_FILL, SUB_EDGE)]
LOGO_WEIGHT, LOGO_STROKE = 900, 2

SPLASH_RECT = (8, 52, 240, 92)                                           # the JP logo + glow: x 37..218, y 71..120
SPLASH_BG = (238, 238, 238)
SPLASH_LINES = [(20, 89, TITLE_FILL), (36, 124, TITLE_FILL)]
SPLASH_EDGE, SPLASH_GLOW, SPLASH_GLOW_ALPHA = (222, 156, 90), (238, 180, 115), 75   # alpha in %

TOUCH_CLS = dict(size=14, weight=800, pitch=18, ink=(0, 16, 16))

# bg_00..03 logo: the constants of group backup's Backup_BG logo (tools/gfx_backup.py), same art and place
BG_LOGO = {0: ((82, 148, 174, 44), 170), 1: ((0, 148, 174, 44), 86)}
BG_LOGO_JP = {0: (104, 154, 150, 38), 1: (2, 154, 150, 38)}
BG_CLS = (14, 900)
BG_BASES = (171, 187)
BG_FILL, BG_EDGE, BG_GLOW = (255, 255, 255), (255, 148, 49), (255, 246, 240)
BG_STROKE, BG_GROW = 2, 4

# rects (decoded-image coordinates) each file may change; OBJ files are nothing but these labels
RECTS = {OBJ: [(0, 0, 256, 136)], LOGO: [(0, 0, 256, 88)], TOUCH: [(0, 0, 256, 24)], SPLASH: [SPLASH_RECT]}
for _p, _side in BGS.items():
    RECTS[_p] = [BG_LOGO[_side][0]]

_CACHE = {}


# --- helpers ------------------------------------------------------------------------------------------------------

def rom_file(path):
    if "rom" not in _CACHE:
        _CACHE["rom"] = gfx.orig_rom()
    return bytes(_CACHE["rom"].getFileByName(path))


def cells(path):
    return nitro_gfx.parse_recn(rom_file(path.rsplit(".", 1)[0] + ".NCER"))[0]


def cell_map(data, objs):
    """(x0, y0, w, h, {(x, y) cell-local: index into gfx.decode's vals}) of one cell (1D mapping, tiled or linear)."""
    g = nitro_gfx.parse_rgcn(data)
    _, w, _, _ = gfx.decode(data)
    assert g["bits"] == 8 and g["mapping"] & 0x10
    unit = 32 << (g["mapping"] >> 20 & 3)                # bytes (= pixels at 8 bpp) per tile number
    m = {}
    for o in objs:
        assert not (o["hf"] or o["vf"])
        base = o["tile"] * unit
        for j in range(o["h"]):
            for i in range(o["w"]):
                if g["linear"]:
                    k = base + j * o["w"] + i
                else:
                    t = base // 64 + (j // 8) * (o["w"] // 8) + i // 8
                    k = (t // (w // 8) * 8 + j % 8) * w + t % (w // 8) * 8 + i % 8
                m[(o["x"] + i, o["y"] + j)] = k
    x0 = min(x for x, _ in m)
    y0 = min(y for _, y in m)
    x1 = max(x for x, _ in m) + 1
    y1 = max(y for _, y in m) + 1
    return x0, y0, x1 - x0, y1 - y0, {(x - x0, y - y0): k for (x, y), k in m.items()}


def nearest(c, choices, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda v: sum((p - q) ** 2 for p, q in zip(v[1], c)))[0]
    return cache[c]


def advance(f, text, track):
    xs, pos = [], 0.0
    for k, ch in enumerate(text):
        if k and track and " " not in text[k - 1:k + 1]:
            pos += track
        xs.append(pos)
        pos += f.getlength(ch)
    return xs, pos


def mask(wh, text, f, xy, anchor_x, track=0, stroke=0, smooth=True):
    """L mask of one line: xy = (x, baseline); anchor_x 'm' centres on x, 'l' starts at x."""
    im = Image.new("L", wh, 0)
    d = ImageDraw.Draw(im)
    if not smooth:
        d.fontmode = "1"
    xs, width = advance(f, text, track)
    x = xy[0] - width / 2 if anchor_x == "m" else xy[0]
    if not track:
        d.text((x, xy[1]), text, font=f, anchor="ls", fill=255, stroke_width=stroke, stroke_fill=255)
    else:
        for gx, ch in zip(xs, text):
            d.text((x + gx, xy[1]), ch, font=f, anchor="ls", fill=255, stroke_width=stroke, stroke_fill=255)
    if not smooth:
        im = im.point(lambda v: 255 if v >= 128 else 0)
    return im


def gradient(wh, top_row, bottom_row, cols):
    """RGB image: cols[0] at top_row to cols[1] at bottom_row (clamped)."""
    im = Image.new("RGB", wh)
    span = max(1, bottom_row - top_row)
    rows = []
    for y in range(wh[1]):
        t = min(1.0, max(0.0, (y - top_row) / span))
        rows.append(tuple(round(a + (b - a) * t) for a, b in zip(*cols)))
    im.putdata([rows[y] for y in range(wh[1]) for _ in range(wh[0])])
    return im


def solid(wh, c):
    return Image.new("RGB", wh, c)


def layer(canvas, colour_img, m):
    """Paint colour_img through mask m onto the RGBA canvas (in place)."""
    top = colour_img.convert("RGBA")
    top.putalpha(m)
    canvas.alpha_composite(top)


def cell_write(out, cmap, img, used, alpha=True):
    """Map an RGBA cell image to indices (alpha < 128 -> 0 if alpha) and write it through cmap."""
    cache = {}
    px = img.load()
    for (x, y), k in cmap.items():
        r, g, b, a = px[x, y]
        out[k] = 0 if alpha and a < 128 else nearest((r, g, b), used, cache)


def ink_box(img):
    return img.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox()


def check_fits(name, box, w, h, margin=0):
    if box is None or box[0] < margin or box[1] < 0 or box[2] > w - margin or box[3] > h:
        raise SystemExit(f"gfx_title: '{name}' ink {box} leaves its {w}x{h} cell")


def labels(row):
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert len(jp) == len(en), f"{row['path']}: {len(jp)} jp labels, {len(en)} en"
    return en


# --- MainTitle_Obj_d: menu labels and copyright --------------------------------------------------------------------

def menu_label(text, w, h, cx, look):
    f = gfx.font(MENU["size"], MENU["weight"])
    wh = (w, h)
    canvas = Image.new("RGBA", wh, (0, 0, 0, 0))
    xy = (cx, MENU["base"])
    edge = mask(wh, text, f, xy, "m", MENU["track"], MENU["stroke"])
    if look["shadow"]:
        dx, dy = look["shadow"]
        layer(canvas, solid(wh, look["edge"]), edge.transform(wh, Image.AFFINE, (1, 0, -dx, 0, 1, -dy)))
    layer(canvas, solid(wh, look["edge"]), edge)
    layer(canvas, solid(wh, look["fill"]), mask(wh, text, f, xy, "m", MENU["track"], 0))
    return canvas


def copyright_block(lines, w, h):
    f = gfx.font(COPY["size"], COPY["weight"])
    wh = (w, h)
    canvas = Image.new("RGBA", wh, (0, 0, 0, 0))
    assert len(lines) <= len(COPY["bases"]), f"gfx_title: copyright wants at most {len(COPY['bases'])} lines"
    fill = Image.new("L", wh, 0)
    for text, base in zip(lines, COPY["bases"]):
        fill.paste(255, mask=mask(wh, text, f, (COPY["x"], base), "l", 0, 0, smooth=False))
    layer(canvas, solid(wh, COPY["edge"]), fill.filter(ImageFilter.MaxFilter(3)))     # 1 px ring, as the JP
    layer(canvas, solid(wh, COPY["fill"]), fill)
    return canvas


def redraw_obj(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    en = labels(row)
    cs = cells(OBJ)
    assert len(en) == 6, "gfx_title: Obj_d wants 5 menu labels and the copyright"
    for c in range(10):
        x0, y0, cw, chh, cmap = cell_map(data, cs[c])
        used = sorted({vals[k] for k in cmap.values()} - {0})
        img = menu_label(en[c // 2], cw, chh, -x0, MENU_HIGH if c % 2 else MENU_NORMAL)
        check_fits(en[c // 2], ink_box(img), cw, chh)
        cell_write(out, cmap, img, [(v, pal[v]) for v in used])
    x0, y0, cw, chh, cmap = cell_map(data, cs[10])
    used = sorted({vals[k] for k in cmap.values()} - {0})
    img = copyright_block(en[5].split("|"), cw, chh)
    check_fits("copyright", ink_box(img), cw, chh)
    cell_write(out, cmap, img, [(v, pal[v]) for v in used])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- MainTitle_Tex05_u: the top-screen logo ------------------------------------------------------------------------

def deco_mask(wh, text, size, cx, base, stroke):
    """L mask of a line, centred on cx; a leading "~ " / trailing " ~" is drawn as a large wave (the JP's ～),
    centred on the x-height, TILDE_GAP px from the words."""
    f = gfx.font(size, LOGO_WEIGHT)
    core, left, right = text, text.startswith("~ "), text.endswith(" ~")
    core = core[2:] if left else core
    core = core[:-2] if right else core
    big = gfx.font(round(size * TILDE_SCALE), LOGO_WEIGHT)
    tb = big.getbbox("~", anchor="ls")
    xh = f.getbbox("x", anchor="ls")
    dy = round((xh[1] + xh[3]) / 2 - (tb[1] + tb[3]) / 2)          # wave centre on the x-height centre
    tw = tb[2] - tb[0]
    cw = f.getlength(core)
    total = cw + (tw + TILDE_GAP) * (left + right)
    x = cx - total / 2
    im = Image.new("L", wh, 0)
    d = ImageDraw.Draw(im)
    kw = dict(anchor="ls", fill=255, stroke_width=stroke, stroke_fill=255)
    if left:
        d.text((x - tb[0], base + dy), "~", font=big, **kw)
        x += tw + TILDE_GAP
    d.text((x, base), core, font=f, **kw)
    if right:
        d.text((x + cw + TILDE_GAP - tb[0], base + dy), "~", font=big, **kw)
    return im


def logo_image(lines, w, h):
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    assert len(lines) == len(LOGO_LINES), f"gfx_title: the logo wants {len(LOGO_LINES)} lines"
    for text, (size, base, fill, edge) in zip(lines, LOGO_LINES):
        f = gfx.font(size, LOGO_WEIGHT)
        cap = f.getbbox("H", anchor="ls")
        layer(canvas, solid((w, h), edge), deco_mask((w, h), text, size, w / 2, base, LOGO_STROKE))
        layer(canvas, gradient((w, h), base + cap[1], base, fill), deco_mask((w, h), text, size, w / 2, base, 0))
    return canvas


def redraw_logo(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    x0, y0, cw, chh, cmap = cell_map(data, cells(LOGO)[0])
    used = sorted({vals[k] for k in cmap.values()} - {0})
    img = logo_image(row["en"].split("|"), cw, chh)
    check_fits("logo", ink_box(img), cw, chh)
    cell_write(out, cmap, img, [(v, pal[v]) for v in used])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- word_00: touch prompt -----------------------------------------------------------------------------------------

def redraw_touch(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    x0, y0, cw, chh, cmap = cell_map(data, cells(TOUCH)[0])
    counts = {}
    for k in cmap.values():
        counts[vals[k]] = counts.get(vals[k], 0) + 1
    bg = max(counts, key=counts.get)
    used = sorted(counts)
    lines = row["en"].split("|")
    f = gfx.font(TOUCH_CLS["size"], TOUCH_CLS["weight"])
    cap = f.getbbox("H", anchor="ls")
    block = (len(lines) - 1) * TOUCH_CLS["pitch"] + (cap[3] - cap[1])
    first = round((chh - block) / 2 + (cap[3] - cap[1]))
    canvas = Image.new("RGBA", (cw, chh), pal[bg] + (255,))
    for i, text in enumerate(lines):
        layer(canvas, solid((cw, chh), TOUCH_CLS["ink"]),
              mask((cw, chh), text, f, (cw / 2, first + i * TOUCH_CLS["pitch"]), "m"))
    ink = Image.new("L", (cw, chh))
    raw = canvas.convert("RGB").tobytes()
    ink.putdata([255 if tuple(raw[i:i + 3]) != pal[bg] else 0 for i in range(0, len(raw), 3)])
    check_fits("touch prompt", ink.getbbox(), cw, chh, margin=2)
    cell_write(out, cmap, canvas, [(v, pal[v]) for v in used], alpha=False)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- Title03: splash logo ------------------------------------------------------------------------------------------

def paint(out, w, rect, img, used):
    x0, y0, rw, rh = rect
    cache = {}
    px = img.load()
    for j in range(rh):
        for i in range(rw):
            out[(y0 + j) * w + x0 + i] = nearest(px[i, j][:3], used, cache)


def redraw_splash(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    x0, y0, rw, rh = SPLASH_RECT
    used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)})
    lines = row["en"].split("|")
    assert len(lines) == len(SPLASH_LINES), f"gfx_title: the splash wants {len(SPLASH_LINES)} lines"
    wh = (rw, rh)
    fills, edges = Image.new("L", wh, 0), Image.new("L", wh, 0)
    canvas = Image.new("RGBA", wh, SPLASH_BG + (255,))
    grads = []
    for text, (size, base, fill) in zip(lines, SPLASH_LINES):
        f = gfx.font(size, LOGO_WEIGHT)
        xy = (128 - x0, base - y0)
        fm = mask(wh, text, f, xy, "m")
        em = mask(wh, text, f, xy, "m", 0, 1)
        fills.paste(255, mask=fm)
        edges.paste(255, mask=em)
        cap = f.getbbox("H", anchor="ls")
        grads.append((gradient(wh, xy[1] + cap[1], xy[1], fill), fm))
    glow = edges.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.5)).point(
        lambda v: v * SPLASH_GLOW_ALPHA // 100)
    layer(canvas, solid(wh, SPLASH_GLOW), glow)
    layer(canvas, solid(wh, SPLASH_EDGE), edges)
    for grad, fm in grads:
        layer(canvas, grad, fm)
    a = canvas.getchannel("A")
    check_fits("splash", edges.getbbox(), rw, rh, margin=4)
    assert a.getextrema() == (255, 255)
    paint(out, w, SPLASH_RECT, canvas, [(v, pal[v]) for v in used])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- bg_00..03: the logo over the art (group backup's drawing) ----------------------------------------------------

def is_logo(c):
    r, g, b = c
    return r >= 230 and 115 <= g <= 185 and b <= 90


def inpaint(img, unknown):
    """Fill the unknown (255) pixels of an RGB image by diffusing the known ones in (multi-scale blur passes)."""
    known = unknown.point(lambda v: 0 if v else 255)
    px = [img.getpixel((i, j)) for j in range(img.height) for i in range(img.width)]
    kn = known.tobytes()
    seen = [p for p, k in zip(px, kn) if k]
    mean = tuple(sum(c[i] for c in seen) // max(1, len(seen)) for i in range(3))
    cur = Image.composite(img, Image.new("RGB", img.size, mean), known)
    for r in (12, 8, 5, 3, 2, 1, 1):
        for _ in range(6):
            cur = Image.composite(img, cur.filter(ImageFilter.BoxBlur(r)), known)
    return cur


def redraw_bg(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    side = BGS[row["path"]]
    (x0, y0, rw, rh), cx = BG_LOGO[side]
    region = Image.new("RGB", (rw, rh))
    region.putdata([pal[vals[(y0 + j) * w + x0 + i]] for j in range(rh) for i in range(rw)])
    jx, jy, jw, jh = BG_LOGO_JP[side]
    raw = region.tobytes()
    core = Image.new("L", (rw, rh))
    inside = [jx <= x0 + k % rw < jx + jw and jy <= y0 + k // rw < jy + jh for k in range(rw * rh)]
    core.putdata([255 if inside[k] and is_logo(tuple(raw[3 * k:3 * k + 3])) else 0 for k in range(rw * rh)])
    art = inpaint(region, core.filter(ImageFilter.MaxFilter(2 * BG_GROW + 1)))
    lines = row["en"].split("|")
    assert len(lines) == len(BG_BASES), f"gfx_title: the bg logo wants {len(BG_BASES)} lines: {row['en']}"
    f = gfx.font(*BG_CLS)
    txt = Image.new("L", (rw, rh), 0)
    td = ImageDraw.Draw(txt)
    for line, base in zip(lines, BG_BASES):
        xy = (cx - x0, base - y0)
        b = td.textbbox(xy, line, font=f, anchor="ms", stroke_width=BG_STROKE)
        if b[0] < 2 or b[1] < 2 or b[2] > rw - 2 or b[3] > rh:
            raise SystemExit(f"gfx_title: bg logo line '{line}' ink {b} leaves {(x0, y0, rw, rh)}")
        td.text(xy, line, font=f, anchor="ms", fill=255, stroke_width=BG_STROKE, stroke_fill=255)
    glow = txt.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: v * 9 // 10)
    im = Image.composite(Image.new("RGB", (rw, rh), BG_GLOW), art, glow)
    d = ImageDraw.Draw(im)
    for line, base in zip(lines, BG_BASES):
        d.text((cx - x0, base - y0), line, font=f, anchor="ms", fill=BG_FILL,
               stroke_width=BG_STROKE, stroke_fill=BG_EDGE)
    out = list(vals)
    used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)})
    paint(out, w, (x0, y0, rw, rh), im, [(v, pal[v]) for v in used])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    p = row["path"]
    if p == OBJ:
        return redraw_obj(data, pal, row)
    if p == LOGO:
        return redraw_logo(data, pal, row)
    if p == TOUCH:
        return redraw_touch(data, pal, row)
    if p == SPLASH:
        return redraw_splash(data, pal, row)
    if p in BGS:
        return redraw_bg(data, pal, row)
    raise SystemExit(f"gfx_title: no drawing for {p}")


def rects(row):
    return RECTS.get(row["path"], [])


def widths():
    """Ink box of every menu label in its cell (cell-local x; the cell origin is the label's centre)."""
    import csv
    with open(gfx.GFX / "title.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["path"] != OBJ:
                continue
            data = rom_file(OBJ)
            cs = cells(OBJ)
            en = labels(row)
            for c in range(0, 10, 2):
                x0, y0, cw, chh, _ = cell_map(data, cs[c])
                b = ink_box(menu_label(en[c // 2], cw, chh, -x0, MENU_NORMAL))
                print(f"cell {c}/{c + 1}\t{en[c // 2]}\tcell {cw}x{chh} origin x {-x0}\tink x {b[0]}..{b[2]}"
                      f" ({b[2] - b[0]} px, origin-relative {b[0] + x0}..{b[2] + x0}) y {b[1]}..{b[3]}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
