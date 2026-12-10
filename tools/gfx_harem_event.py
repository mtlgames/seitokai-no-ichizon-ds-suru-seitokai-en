"""gfx_harem_event.py: group module for the Harem Vision screenshots the story shows (graphics group "harem_event").

The Harem Vision tutorial (Chara/27, ChangeMainBg 10024..10027: EventMain/Event_00_24x .. 27x, a small heart) and the
"meter broken" scene (Chara/30, 10028..10031: Event_00_28x .. 31x, an empty heart) show the Harem Vision screen as
pictures, one per heroine (24/28 Kurimu, 25/29 Chizuru, 26/30 Minatsu, 27/31 Mafuyu). Each picture
is two 128x256 8bpp linear halves (x0 = left, x1 = right) with one 256-colour NCLR (Event_00_NN.NCLR), stored
sideways: the upright screen is the 256x256 composite turned 90 degrees clockwise (as tools/gfx_seen.py does). Found
in the phase-8 re-tour (the survey missed them: its rows for Event_00_4x1 are mislabelled).

The screenshots are pixel copies of the live screen, whose art group "harem" (tools/gfx_harem.py) already redrew: the
title plate (Status_BG_00_m cell 0) and the heroine's portrait card (Status_Chara_NN_m). So this module does not draw
text itself. For each picture it
  1. builds the upright screen from the original halves;
  2. finds the original title plate and the original portrait card (any of the heroine's three expression sets) in
     it: the offset with the smallest mean colour difference over the art's opaque pixels;
  3. renders the same art from gfx_harem's English redraw and copies every pixel where the English art differs from
     the original art onto the screen at that offset;
  4. turns the screen back and maps each changed pixel to the nearest colour among the palette indices the picture
     already uses.
Every changed pixel lies inside the title plate's or the card's box (rects() returns those boxes per half).

gfx/harem_event.tsv: one row per half; en is informational (the English comes from gfx/harem.tsv).
"""
import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import gfx_harem  # noqa: E402
import nitro_gfx  # noqa: E402

STYLE = dict(pal=lambda path: path[:-6] + ".NCLR", rect=(0, 0, 128, 256), rotate=0)   # Event_00_281 -> Event_00_28
HEROINE = {24: 0, 25: 1, 26: 2, 27: 3, 28: 0, 29: 1, 30: 2, 31: 3}
MAX_DIFF = 12.0         # mean abs colour difference (per channel) of a real match; a miss is far higher
_CACHE = {}


def num(path):
    """Event_00_281.NCBR -> (28, 1)"""
    s = path.rsplit("_", 1)[1].split(".")[0]
    return int(s[:-1]), int(s[-1])


def half_path(n, h):
    return f"_Data/EventMain/Event_00_{n}{h}.NCBR"


def stored(n):
    """(256x256 index array of the composite as stored, palette, used indices)"""
    pal = nitro_gfx.parse_rlcn(gfx_harem.rom_file(f"_Data/EventMain/Event_00_{n}.NCLR"))
    out = np.zeros((256, 256), dtype=np.int32)
    for h in (0, 1):
        vals, w, hh, _ = gfx.decode(gfx_harem.rom_file(half_path(n, h)))
        out[:hh, h * 128:h * 128 + w] = np.array(vals, dtype=np.int32).reshape(hh, w)
    return out, pal


def upright(a):
    """stored (row, col) -> screen: turned 90 degrees clockwise"""
    return np.rot90(a, k=-1)


def stored_of(a):
    return np.rot90(a, k=1)


def english_rows():
    with open(ROOT / "gfx" / "harem.tsv", encoding="utf-8", newline="") as fh:
        return {r["path"]: r for r in csv.DictReader(fh, delimiter="\t")}


def art_pair(path):
    """({(x, y): rgb} original, {(x, y): rgb} English) of a harem-group file, opaque pixels, art coords from 0."""
    key = ("art", path)
    if key in _CACHE:
        return _CACHE[key]
    row = english_rows()[path]
    data = gfx_harem.rom_file(path)
    pal = nitro_gfx.parse_rlcn(gfx_harem.rom_file(gfx_harem.stem(path) + ".NCLR"))
    if path == gfx_harem.BG:
        m = gfx_harem.title_map(data)
        new, _ = gfx_harem.redraw_title(data, pal, row)
        sub = pal[:16]
        m = {(x - 48, y): i for (x, y), i in m.items() if 48 <= x < 208 and 0 <= y < 24}
        palette = sub
    else:
        n = gfx_harem.chara_num(path)
        _, _, m, _ = gfx_harem.chara_cell(n)
        new, _ = gfx_harem.redraw_chara(data, pal, row)
        palette = pal
    old_v = gfx.decode(data)[0]
    new_v = gfx.decode(new)[0]
    orig = {p: palette[old_v[i]] for p, i in m.items() if old_v[i]}
    eng = {p: palette[new_v[i]] for p, i in m.items() if new_v[i]}
    _CACHE[key] = (orig, eng)
    return orig, eng


def locate(scr, art):
    """(mean diff, dx, dy) of the best placement of art {(x, y): rgb} on scr (H x W x 3)"""
    pts = sorted(art)
    xs = np.array([p[0] for p in pts])
    ys = np.array([p[1] for p in pts])
    cols = np.array([art[p] for p in pts], dtype=np.int32)
    step = max(1, len(pts) // 1500)
    xs_s, ys_s, cols_s = xs[::step], ys[::step], cols[::step]
    H, W = scr.shape[:2]
    best = (1e9, 0, 0)
    for dy in range(-ys.min(), H - ys.max()):
        for dx in range(-xs.min(), W - xs.max()):
            d = np.abs(scr[ys_s + dy, xs_s + dx] - cols_s).mean()
            if d < best[0]:
                best = (d, dx, dy)
    return best


def new_composite(n):
    """(new stored index array, original stored index array, changed screen boxes)"""
    if ("comp", n) in _CACHE:
        return _CACHE[("comp", n)]
    idx, pal = stored(n)
    palarr = np.array(pal, dtype=np.int32)
    scr_idx = upright(idx).copy()
    scr = palarr[scr_idx]
    k = HEROINE[n]
    cands = [gfx_harem.BG]
    best_card = None
    for s in range(3):
        path = gfx_harem.CHARA.format(4 * s + k)
        r = locate(scr, art_pair(path)[0])
        if best_card is None or r[0] < best_card[0][0]:
            best_card = (r, path)
    title = locate(scr, art_pair(gfx_harem.BG)[0])
    used = sorted(set(np.unique(idx).tolist()) - {0})
    choices, cache = [(v, pal[v]) for v in used], {}
    boxes = []
    for (d, dx, dy), path in ((title, gfx_harem.BG), best_card):
        if d > MAX_DIFF:
            raise SystemExit(f"gfx_harem_event: {path} not found in Event_00_{n} (mean diff {d:.1f})")
        orig, eng = art_pair(path)
        bx0, by0, bx1, by1 = gfx_harem.BOX
        for p, c in eng.items():
            # the card's name box is copied whole: the screenshot's pixels there differ a little from the card art
            whole = path != gfx_harem.BG and bx0 <= p[0] < bx1 and by0 <= p[1] < by1
            if whole or orig.get(p) != c:
                x, y = p[0] + dx, p[1] + dy
                scr_idx[y, x] = gfx_harem.nearest(c, choices, cache)
        xs = [p[0] for p in orig]
        ys = [p[1] for p in orig]
        boxes.append((min(xs) + dx, min(ys) + dy, max(xs) + dx, max(ys) + dy))
    res = (stored_of(scr_idx), idx, boxes)
    _CACHE[("comp", n)] = res
    return res


def redraw(data, pal, row):
    n, h = num(row["path"])
    new, _, _ = new_composite(n)
    vals, w, hh, g = gfx.decode(data)
    part = new[:hh, h * 128:h * 128 + w]
    out = part.reshape(-1).tolist()
    return gfx.encode(data, out, w, g), gfx.preview(out, w, hh, pal)


def rects(row):
    """The screen boxes of the title plate and the card, turned back to stored coords of this half."""
    n, h = num(row["path"])
    _, _, boxes = new_composite(n)
    out = []
    for x0, y0, x1, y1 in boxes:
        # screen (x, y) <- stored (row, col): screen = rot90(stored, -1) => stored row = 255 - x, col = y
        r0, r1 = 255 - x1, 255 - x0
        c0, c1 = y0, y1
        c0, c1 = max(c0, h * 128), min(c1, h * 128 + 127)
        if c0 <= c1:
            out.append((c0 - h * 128, r0, c1 - c0 + 1, r1 - r0 + 1))
    return out


def screens(out_dir):
    """Write upright before/after screens per picture (review aid)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for n in HEROINE:
        new, old, _ = new_composite(n)
        pal = np.array(stored(n)[1], dtype=np.uint8)
        pair = np.concatenate([pal[upright(old)], np.zeros((256, 4, 3), np.uint8), pal[upright(new)]], axis=1)
        Image.fromarray(pair).save(out_dir / f"Event_00_{n}.upright.png")


if __name__ == "__main__":
    screens(sys.argv[1] if len(sys.argv) > 1 else ROOT / "gfx" / "out" / "harem_event")
