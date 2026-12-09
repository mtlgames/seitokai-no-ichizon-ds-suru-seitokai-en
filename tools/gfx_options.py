"""gfx_options.py: the options screen (graphics group "options", tools/gfx.py loads this module).

Two files, one gfx/options.tsv row each; jp and en hold the labels of that file separated by " / " (same order):
- Option/Option_BG_00_m.NCGR: 8bpp tiled 256x192, its NSCR maps tile i to cell i with no flips or reuse, so the
  decoded image is the screen. Dark brown anti-aliased text on flat yellow (index 254). Labels redrawn: the title
  plate, the four left-hand option names (BGM / SE / VOICE are English already) and the six value labels.
- Option/Option_OBJ_00_m.NCBR: 8bpp linear OBJ sheet, 1D mapping, 128-byte units. Cells 5..10 of the NCER are the
  highlighted value buttons (one 32x16 OBJ each, orange text, white outline, pale glow, index 0 clear); the game
  draws the selected one over the BG at screen origin (128, 96) + cell (x, y). Cell 11 (LL) stays.
The value labels are drawn with one font, size and anchor in both files, so the highlight covers the brown label
exactly. Everything is drawn in RGB and mapped to the nearest colour among the indices the original area used.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

BG = "_Data/Option/Option_BG_00_m.NCGR"
OBJ = "_Data/Option/Option_OBJ_00_m.NCBR"

# label classes: (size, weight)
TITLE = (16, 900)
NAME = (11, 800)    # left-hand option names, on the existing "BGM" (x 29, its baseline grid); 12 px crowds the
                    # Text Sound dial and the Daydream View values
VALUE = (10, 900)   # value buttons: the 32x16 OBJ leaves 28 px of ink inside a 2 px outline

BROWN = (139, 49, 0)
YELLOW = (255, 213, 90)      # BG index 254: the panel, and what the OBJ glow blends into
ORANGE = (255, 148, 0)
WHITE = (255, 255, 255)

ORIGIN = (128, 96)            # OBJ cell coordinates are relative to this screen point
UNIT = 128                    # bytes per OBJ tile unit (RGCN mapping 0x200010, 8bpp)

# Baselines (exclusive row below the last ink row of "BGM" = 40, then every 21 px).
ROW = {k: 41 + 21 * k for k in range(7)}

# jp label -> how it is drawn. BG: rect (x, y, w, h) cleared and redrawn; anchor ("ls" left/"ms" middle, x, y).
NAMES = {
    "オプション": dict(rect=(88, 4, 78, 17), cls=TITLE, anchor=("ms", 128, 18)),  # paws at x 79..86, 168..176
    "メッセージ音": dict(rect=(27, 93, 74, 16), cls=NAME, anchor=("ls", 29, ROW[3])),
    "メモ操作": dict(rect=(27, 114, 102, 16), cls=NAME, anchor=("ls", 29, ROW[4])),
    "文章スキップ": dict(rect=(27, 135, 102, 16), cls=NAME, anchor=("ls", 29, ROW[5])),
    "妄想キャラ表示": dict(rect=(27, 156, 103, 16), cls=NAME, anchor=("ls", 29, ROW[6])),
}
# value buttons: jp -> (NCER cell, first tile unit of its 32x16 OBJ, cell x, cell y)
BUTTONS = {
    "右手": (5, 23, 13, 18), "左手": (6, 27, 60, 18),
    "既読": (7, 31, 13, 39), "未読": (8, 35, 60, 39),
    "通常": (9, 39, 3, 60), "分割": (10, 43, 36, 60),
}
BW, BH = 32, 16
BASE = 11                     # baseline row inside a button (= the name row's baseline on screen)
CX = BW // 2                  # value labels are centred on the button (the Japanese ink sat at x 13..13.5, but
                              # "Right" + its 2 px outline needs the whole 32 px)

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 256, 192), rotate=0,
             weight=NAME[1], fill=BROWN, outline=YELLOW, stroke=0, sizes=(NAME[0], NAME[0]), lines=1)


def _labels(row):
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert len(jp) == len(en), f"{row['path']}: {len(jp)} jp labels, {len(en)} en"
    return dict(zip(jp, en))


def _font(cls):
    return gfx.font(*cls)


def _value_rect(jp):
    _, _, cx, cy = BUTTONS[jp]
    return (ORIGIN[0] + cx, ORIGIN[1] + cy, BW, BH)


def _map(img, used, pal):
    """Index per pixel of an RGB image: the nearest colour among `used`."""
    cache, out = {}, []
    raw = img.tobytes()
    for c in (tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)):
        if c not in cache:
            cache[c] = min(used, key=lambda v: sum((a - b) ** 2 for a, b in zip(pal[v], c)))
        out.append(cache[c])
    return out


def _text(size_wh, text, cls, anchor, fill, stroke=0, stroke_fill=None):
    im = Image.new("RGBA", size_wh, (0, 0, 0, 0))
    ImageDraw.Draw(im).text(anchor[1:], text, font=_font(cls), anchor=anchor[0], fill=fill + (255,),
                            stroke_width=stroke, stroke_fill=(stroke_fill or fill) + (255,))
    return im


# --- BG -----------------------------------------------------------------------------------------------------------

def _bg_jobs(labels):
    """(rect, text, cls, anchor) per BG label with English."""
    jobs = []
    for jp, en in labels.items():
        if not en:
            continue
        if jp in NAMES:
            n = NAMES[jp]
            jobs.append((n["rect"], en, n["cls"], n["anchor"]))
        elif jp in BUTTONS:
            x, y, _, _ = r = _value_rect(jp)
            jobs.append((r, en, VALUE, ("ms", x + CX, y + BASE)))
        else:
            raise SystemExit(f"gfx_options: unknown BG label {jp}")
    return jobs


def _redraw_bg(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    for (x0, y0, rw, rh), text, cls, (anc, ax, ay) in _bg_jobs(_labels(row)):
        used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)})
        base = Image.new("RGBA", (rw, rh), YELLOW + (255,))
        base.alpha_composite(_text((rw, rh), text, cls, (anc, ax - x0, ay - y0), BROWN))
        f = _font(cls)
        ink = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((ax - x0, ay - y0), text, font=f, anchor=anc)
        if ink[0] < 0 or ink[1] < 0 or ink[2] > rw or ink[3] > rh:
            raise SystemExit(f"gfx_options: '{text}' {ink} leaves its rect {(x0, y0, rw, rh)}")
        idx = _map(base.convert("RGB"), used, pal)
        for j in range(rh):
            for i in range(rw):
                out[(y0 + j) * w + x0 + i] = idx[j * rw + i]
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- OBJ ----------------------------------------------------------------------------------------------------------

def _button(text, cx):
    """RGBA 32x16: orange text, 2 px white outline (its anti-aliased edge is the glow)."""
    im = _text((BW, BH), text, VALUE, ("ms", cx, BASE), ORANGE, stroke=2, stroke_fill=WHITE)
    f = _font(VALUE)
    ink = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((cx, BASE), text, font=f, anchor="ms")
    if ink[0] < 0 or ink[2] > BW or ink[3] > BH:
        raise SystemExit(f"gfx_options: '{text}' {ink} does not fit the {BW}x{BH} button")
    return im


def _redraw_obj(data, pal, row):
    vals, w, h, g = gfx.decode(data)       # linear 8bpp: vals[i] is byte i of the pixel data
    out = list(vals)
    shown = []
    for jp, en in _labels(row).items():
        if jp not in BUTTONS:
            raise SystemExit(f"gfx_options: unknown button {jp}")
        unit = BUTTONS[jp][1]
        start = unit * UNIT
        if not en:
            shown.append(vals[start:start + BW * BH])
            continue
        used = sorted({v for v in vals[start:start + BW * BH] if v})
        im = _button(en, CX)
        rgb = Image.new("RGBA", (BW, BH), YELLOW + (255,))
        rgb.alpha_composite(im)
        idx = _map(rgb.convert("RGB"), used, pal)
        alpha = im.getchannel("A").tobytes()
        px = [idx[i] if alpha[i] >= 64 else 0 for i in range(BW * BH)]
        out[start:start + BW * BH] = px
        shown.append(px)
    # readable preview (each button decoded as its 32x16 OBJ, on the BG yellow), same size as gfx.preview's
    prev = Image.new("RGB", (w, h), YELLOW)
    for k, px in enumerate(shown):
        b = Image.new("RGB", (BW, BH))
        b.putdata([pal[v] if v else YELLOW for v in px])
        prev.paste(b, (4 + k * (BW + 4), 5))
    return gfx.encode(data, out, w, g), prev


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    if row["path"] == BG:
        return _redraw_bg(data, pal, row)
    if row["path"] == OBJ:
        return _redraw_obj(data, pal, row)
    raise SystemExit(f"gfx_options: no drawing for {row['path']}")


def rects(row):
    if row["path"] == BG:
        return [r for r, _, _, _ in _bg_jobs(_labels(row))]
    out = []
    for jp, en in _labels(row).items():
        if not en:
            continue
        a = BUTTONS[jp][1] * UNIT
        b = a + BW * BH                     # byte span -> rects in gfx.decode's 256-wide rows
        while a < b:
            y, x = divmod(a, 256)
            n = min(256 - x, b - a)
            out.append((x, y, n, 1))
            a += n
    return out


def _preview_shim():
    """Stopgap until tools/gfx.py does it itself: gfx.preview(vals, w, h) fails when len(vals) is not w*h (the OBJ
    sheet has 6784 pixel bytes, 26.5 rows of 256), so edits() can't build the original's preview. Truncate to w*h;
    identical output for every other file. Patches the gfx module and gfx.py run as a script."""
    for m in (sys.modules.get("gfx"), sys.modules.get("__main__")):
        p = getattr(m, "preview", None)
        if p is None or not hasattr(m, "edits") or getattr(p, "truncates", False):
            continue

        def fixed(vals, w, h, pal, _p=p):
            return _p(vals[:w * h], w, h, pal)
        fixed.truncates = True
        m.preview = fixed


_preview_shim()
