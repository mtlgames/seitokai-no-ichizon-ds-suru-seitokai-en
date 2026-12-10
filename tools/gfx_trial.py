"""gfx_trial.py: the Trial (mini-game) game-over menu and item tab (graphics group "trial", tools/gfx.py loads this).

gfx/trial.tsv rows; jp and en hold the labels of one file separated by " / " (same order):
- Trial/TrialInterface/GameOver_01.NCBR: 8bpp linear 128x256 sheet; GameOver_01.dat (u8 count, then x0 y0 x1 y1
  kind, inclusive; animation data after) cuts it: GAME (0,0)-(111,31), OVER (0,32)-(95,63) (English already, kept),
  リトライ (0,64)-(95,95), タイトル (0,96)-(103,127), the same two highlighted at (0,128) and (0,160), a pencil cursor.
  Every label starts at x 0 and nearly fills its rect (Japanese ink x 0..91 / 0..97): the English is centred on the
  Japanese ink centre. Style of the GAME OVER letters: rounded heavy caps, fill, 2 px outline, a dark-brown rim 1 px
  round it and 2 px deeper to the lower right; index 0 transparent. Normal = pale-yellow fill, orange outline;
  highlighted = orange fill, olive outline.
- Trial/TrialItem/Interface_01_00_m.NCBR: 8bpp linear 128x256; Interface_01_00_m.dat entry 9 = the item tab
  (40,0)-(124,23): white hard-edged text with a 1 px dark-blue outline on a light-cyan plate (rows 6..20), a scroll
  ornament at x 104.. that stays.
Everything is drawn in RGB and mapped to the nearest colour among the indices the original area used.
`python -X utf8 tools/gfx_trial.py widths` prints the ink box of each English label (for the centring check).
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

GAMEOVER = "_Data/Trial/TrialInterface/GameOver_01.NCBR"
ITEM = "_Data/Trial/TrialItem/Interface_01_00_m.NCBR"

# GameOver_01 labels: jp -> [(rect, centre x in the rect, highlighted)]
LABELS = {
    "リトライ": [((0, 64, 96, 32), 46, False), ((0, 128, 96, 32), 46, True)],
    "タイトル": [((0, 96, 104, 32), 49, False), ((0, 160, 104, 32), 49, True)],
}
BIG = (30, 22, 900)          # label class: size range (hi, lo; one size picked for all labels), weight
BIG_BASE = 25                # baseline row in a label rect (GAME OVER fill rows ~4..25)
STROKE, RIM, DROP = 2, 1, (1, 2)
NORMAL = dict(fill=(255, 255, 139), edge=(230, 106, 24))
HILITE = dict(fill=(255, 148, 0), edge=(148, 90, 0))
RIM_COLOUR = (131, 49, 0)

# Interface_01_00_m item tab
TAB = (41, 6, 61, 15)        # x 41..101, y 6..20: the plate inside its border, left of the ornament
TAB_CLS = (14, 900)          # caps: lower-case counters close up in hard-edged 1 px-outlined text this small
TAB_CENTRE, TAB_BASE = 73, 18
TAB_FILL, TAB_EDGE, TAB_PLATE = (255, 255, 255), (0, 90, 222), (115, 246, 255)

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 128, 256), rotate=0,
             weight=BIG[2], fill=NORMAL["fill"], outline=NORMAL["edge"], stroke=STROKE, sizes=BIG[:2], lines=1)


def _labels(row):
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert len(jp) == len(en), f"{row['path']}: {len(jp)} jp labels, {len(en)} en"
    return list(zip(jp, en))


def _nearest(used, pal, c, cache):
    if c not in cache:
        cache[c] = min(used, key=lambda v: sum((a - b) ** 2 for a, b in zip(pal[v], c)))
    return cache[c]


def _used(vals, w, rect, skip=()):
    x0, y0, rw, rh = rect
    return sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)} - set(skip))


def _mask(size, text, f, xy, stroke=0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).text(xy, text, font=f, anchor="ms", fill=255, stroke_width=stroke, stroke_fill=255)
    return m


# --- GameOver_01 --------------------------------------------------------------------------------------------------

def _jobs(row):
    out = []
    for jp, en in _labels(row):
        if jp not in LABELS:
            raise SystemExit(f"gfx_trial: unknown GameOver label {jp}")
        if en:
            out += [(rect, cx, hl, en) for rect, cx, hl in LABELS[jp]]
    return out


def _size(jobs):
    """One size for the class: the biggest in range at which every label (rim and drop included) fits its rect."""
    hi, lo = BIG[0], BIG[1]
    for size in range(max(hi, lo), min(hi, lo) - 1, -1):
        f = gfx.font(size, BIG[2])
        ok = True
        for (x0, y0, rw, rh), cx, _, text in jobs:
            b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((cx, BIG_BASE), text, font=f, anchor="ms",
                                                              stroke_width=STROKE + RIM)
            if b[0] < 0 or b[1] < 0 or b[2] + DROP[0] > rw or b[3] + DROP[1] > rh:
                ok = False
        if ok:
            return size
    raise SystemExit(f"gfx_trial: labels {[j[3] for j in jobs]} do not fit at {min(hi, lo)} px")


def _label(size_wh, text, f, cx, hl):
    """RGBA label: dark rim (1 px round the outline, dropped 2 px lower right), outline, fill."""
    st = HILITE if hl else NORMAL
    xy = (cx, BIG_BASE)
    rim = _mask(size_wh, text, f, xy, STROKE + RIM)
    rim = ImageChops.lighter(rim, ImageChops.offset(rim, *DROP))
    edge = _mask(size_wh, text, f, xy, STROKE)
    fill = _mask(size_wh, text, f, xy)
    im = Image.new("RGBA", size_wh, (0, 0, 0, 0))
    im.paste(RIM_COLOUR + (255,), (0, 0), rim)
    im.paste(st["edge"] + (255,), (0, 0), edge)
    im.paste(st["fill"] + (255,), (0, 0), fill)
    return im


def _redraw_gameover(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    jobs = _jobs(row)
    f = gfx.font(_size(jobs), BIG[2])
    for rect, cx, hl, text in jobs:
        x0, y0, rw, rh = rect
        used = _used(vals, w, rect, skip=(0,))
        im = _label((rw, rh), text, f, cx, hl)
        raw = im.tobytes()
        cache = {}
        for j in range(rh):
            for i in range(rw):
                k = 4 * (j * rw + i)
                out[(y0 + j) * w + x0 + i] = (_nearest(used, pal, tuple(raw[k:k + 3]), cache)
                                              if raw[k + 3] >= 128 else 0)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- item tab -----------------------------------------------------------------------------------------------------

def _redraw_item(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    (jp, en), = _labels(row)
    if jp != "アイテム":
        raise SystemExit(f"gfx_trial: unknown item-tab label {jp}")
    x0, y0, rw, rh = TAB
    f = gfx.font(*TAB_CLS)
    xy = (TAB_CENTRE - x0, TAB_BASE - y0)
    b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox(xy, en, font=f, anchor="ms", stroke_width=1)
    if b[0] < 0 or b[1] < 0 or b[2] > rw or b[3] > rh:
        raise SystemExit(f"gfx_trial: '{en}' ink {b} leaves the tab {TAB}")
    im = Image.new("RGB", (rw, rh), TAB_PLATE)
    im.paste(TAB_EDGE, (0, 0), _mask((rw, rh), en, f, xy, 1).point(lambda v: 255 if v >= 96 else 0))
    im.paste(TAB_FILL, (0, 0), _mask((rw, rh), en, f, xy).point(lambda v: 255 if v >= 128 else 0))
    # hard-edged like the original: only the plate, outline and fill colours
    used = [_nearest(_used(vals, w, TAB), pal, c, {}) for c in (TAB_PLATE, TAB_EDGE, TAB_FILL)]
    raw = im.tobytes()
    cache = {}
    for j in range(rh):
        for i in range(rw):
            k = 3 * (j * rw + i)
            out[(y0 + j) * w + x0 + i] = _nearest(used, pal, tuple(raw[k:k + 3]), cache)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    if row["path"] == GAMEOVER:
        return _redraw_gameover(data, pal, row)
    if row["path"] == ITEM:
        return _redraw_item(data, pal, row)
    raise SystemExit(f"gfx_trial: no drawing for {row['path']}")


def rects(row):
    if row["path"] == GAMEOVER:
        return [r for r, _, _, _ in _jobs(row)]
    if row["path"] == ITEM:
        return [TAB]
    return []


def widths():
    import csv
    with open(gfx.GFX / "trial.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["path"] == GAMEOVER:
                jobs = _jobs(row)
                size = _size(jobs)
                f = gfx.font(size, BIG[2])
                for rect, cx, hl, text in jobs:
                    b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((cx, BIG_BASE), text, font=f, anchor="ms",
                                                                      stroke_width=STROKE + RIM)
                    print(f"{row['path']}\t{text}{' (hl)' if hl else ''}\t{size} px\trect {rect}\t"
                          f"ink x {b[0]}..{b[2] + DROP[0]} y {b[1]}..{b[3] + DROP[1]}")
            elif row["path"] == ITEM:
                (jp, en), = _labels(row)
                b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((TAB_CENTRE, TAB_BASE), en,
                                                                  font=gfx.font(*TAB_CLS), anchor="ms", stroke_width=1)
                print(f"{row['path']}\t{en}\ttab {TAB}\tink x {b[0]}..{b[2]} y {b[1]}..{b[3]}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
