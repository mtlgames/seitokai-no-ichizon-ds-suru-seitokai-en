"""gfx_status.py: group module for the status screen (Compo/PocketBook, see tools/gfx.py).

PocketBook_MainBG.NCGR is the 256x192 8bpp top screen; its NSCR maps tile i to cell i with no flips, so the decoded
image is the screen. Another BG layer (PocketBook_Screen.NSCR) draws on top of it, from the 4bpp files:
    month digit box  PocketBook_Month_NN  x 184..207 y 40..55 (opaque but x 204..207)
    week digit box   PocketBook_Week_NN   x 216..231 y 40..55 (opaque but x 228..231)
    location plate   PocketBook_Pos_NN    x 144..247 y 80..95  (group locations)
    epithet plate    PocketBook_Emblem_NN x 144..247 y 144..167 (group emblems)
The Japanese date reads 日付 [4]月 [1]週 round those boxes; the English keeps "Date" and puts "Month" and "Week" as
column headers over the two boxes (rows 32..39, between the panel frame and the boxes).

Two label classes on MainBG, each one font, size and fill:
  board  chalk labels on the green boards: Nunito 700, 9 px, letter spacing -1, white, antialiased onto the board
         (every touched pixel maps to the nearest of the chalk-ramp and board indices the original labels used).
         The board under a label is rebuilt per column from the nearest clean row above or below the cleared rect
         (the boards are vertical colour bands).
  plate  title plates (ステータス, 自称): Nunito 900, 11 px, letter spacing -1, dark red (156, 49, 0) on the flat
         plate colour (index e9), antialiased into the plate's own red-to-yellow ramp. "Self-styled" needs the full
         plate interior, so the 自称 plate loses its two paw prints; the Status plate keeps them.

PocketBook_Info.NCGR (256x48 4bpp, indices 0 and 15 only) holds two one-line notices, one per 16-px band, drawn
left-aligned from x 2 in a 1-bit pixel font; the English is Nunito 700, 13 px, FreeType mono rendering (cleanest of
mono / antialiased + threshold at 11-13 px, work/gfx_scratch/st_mono.py), index 15, and stays within x 2..156 (the
Japanese width: the game may show only that many tile columns).

gfx/status.tsv: one row per file; en is the labels in the jp column's order, separated by " / ".
`python -X utf8 tools/gfx_status.py widths` prints each label's ink box (for checking in game).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402

PB = "_Data/Compo/PocketBook/"
MAIN = PB + "PocketBook_MainBG.NCGR"
INFO = PB + "PocketBook_Info.NCGR"

STYLE = dict(
    pal=lambda path: PB + "PocketBook_MainBG.NCLR",
    rotate=0, lines=1,
    board=dict(size=9, weight=700, track=-1, fill=(255, 255, 255)),
    plate=dict(size=11, weight=900, track=-1, fill=(156, 49, 0), bg=0xE9),
    info=dict(size=13, weight=700, ink=15, x=2, cap_top=3, band=16, max_x=156))

# MainBG labels in status.tsv order: (class, clear rect, anchor x, align, cap-top y). Clear rects cover the Japanese
# ink with a margin (measured: work/gfx_scratch/st_bbox.py) and stay off the frames, the portrait and the boxes.
LEFT = (10, 41, 62, 51)  # 生徒会 / 副会長 / 杉崎 鍵 (ink x 14..65, y 42..87); board from x 7, portrait frame at 73
LABELS = [
    ("plate", (95, 6, 66, 15), 127.5, "centre", None),   # ステータス (ink 97..157, 7..19), paws at 84..90, 165..171
    ("board", LEFT, 11, "left", 43),                      # 生徒会
    ("board", None, 69, "right", 56),                     # 副会長 (cleared with LEFT)
    ("board", None, 11, "left", 78),                      # 杉崎 鍵 (cleared with LEFT)
    ("board", (147, 42, 30, 14), 149, "left", 45),        # 日付 (ink 149..169, 43..53)
    ("board", None, 194, "centre", 33),                   # header over the month box (new, in HEADERS)
    ("board", None, 222, "centre", 33),                   # header over the week box (new, in HEADERS)
    ("board", (147, 62, 66, 15), 149, "left", 66),        # 現在位置 (ink 149..193, 64..74); English to x ~207
    ("plate", (164, 113, 62, 17), 194.5, "centre", None),  # 自称 plate interior x 164..225, y 113..129
]
EXTRA_CLEAR = [(204, 42, 12, 14), (228, 42, 14, 14)]  # 月 (ink 205..213) and 週 (ink 229..239), nothing drawn
HEADERS = (176, 32, 72, 8)  # clean board between the frame (row 31) and the boxes (row 40): drawn on, not cleared
PLATE_ROWS = {6: (5, 21), 113: (113, 129)}  # plate interior rows (for vertical centring), by clear-rect top


def rects(row):
    if row["path"] == INFO:
        return [(0, 0, STYLE["info"]["max_x"] + 4, 2 * STYLE["info"]["band"])]
    return [r for _, r, *_ in LABELS if r] + EXTRA_CLEAR + [HEADERS]


def texts(row, n):
    parts = [s.strip() for s in row["en"].split(" / ")]
    assert len(parts) == n, f"status.tsv {row['path']}: want {n} ' / '-separated texts, got {parts}"
    return parts


def advance(f, text, track):
    """x of each glyph and the total advance with letter spacing `track` between glyphs, except after a space (a word
    gap ends one step narrower than the font's, not two)."""
    def gaps(i):
        return sum(1 for k in range(1, i + 1) if text[k - 1] != " ")
    xs = [f.getlength(text[:i]) + gaps(i) * track for i in range(len(text))]
    return xs, f.getlength(text) + gaps(len(text) - 1) * track


def draw(d, xy, text, f, track, fill):
    xs, _ = advance(f, text, track)
    for x, ch in zip(xs, text):
        d.text((xy[0] + x, xy[1]), ch, font=f, fill=fill)


def nearest(choices, c, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda vc: sum((a - b) ** 2 for a, b in zip(vc[1], c)))[0]
    return cache[c]


def rebuild_board(vals, out, w, rect):
    """Board under rect: each pixel from the nearest clean row (just above or just below the rect), same column."""
    x0, y0, rw, rh = rect
    for j in range(rh):
        src = y0 - 1 if j < rh / 2 else y0 + rh
        for i in range(rw):
            out[(y0 + j) * w + x0 + i] = vals[src * w + x0 + i]


def label_layer(text, cls, anchor, align, cap_top, size_wh):
    """(RGBA image of the label over the whole screen, ink box) for one label."""
    st = STYLE[cls]
    f = gfx.font(st["size"], st["weight"])
    cap = f.getbbox("H")
    _, tw = advance(f, text, st["track"])
    x = {"left": anchor, "right": anchor - tw, "centre": anchor - tw / 2}[align]
    im = Image.new("RGBA", size_wh, (0, 0, 0, 0))
    draw(ImageDraw.Draw(im), (round(x), cap_top - cap[1]), text, f, st["track"], st["fill"] + (255,))
    return im


def redraw_main(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    labels = texts(row, len(LABELS))
    # candidate colours per class: every index the original labels' rects used
    board_idx, plate_idx = set(), set()
    for cls, r, *_ in LABELS:
        if r:
            x0, y0, rw, rh = r
            (board_idx if cls == "board" else plate_idx).update(
                vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw))
    plate_idx.discard(0x98)  # paw brown: not part of the text ramp
    choices = {"board": [(v, pal[v]) for v in sorted(board_idx)], "plate": [(v, pal[v]) for v in sorted(plate_idx)]}
    # clear: rebuild the board, flatten the plates
    for cls, r, *_ in LABELS:
        if not r:
            continue
        if cls == "board":
            rebuild_board(vals, out, w, r)
        else:
            x0, y0, rw, rh = r
            for j in range(rh):
                for i in range(rw):
                    out[(y0 + j) * w + x0 + i] = STYLE["plate"]["bg"]
    for r in EXTRA_CLEAR:
        rebuild_board(vals, out, w, r)
    # draw each label over the rebuilt background
    caches = {"board": {}, "plate": {}}
    for text, (cls, r, anchor, align, cap_top) in zip(labels, LABELS):
        if cls == "plate":
            f = gfx.font(STYLE["plate"]["size"], STYLE["plate"]["weight"])
            cap = f.getbbox("H")
            top, bot = PLATE_ROWS[r[1]]
            cap_top = round((top + bot + 1 - (cap[3] - cap[1])) / 2)
        im = label_layer(text, cls, anchor, align, cap_top, (w, h))
        px = im.load()
        bb = im.getbbox()
        if not bb:
            continue
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                r_, g_, b_, a = px[x, y]
                if not a:
                    continue
                base = pal[out[y * w + x]]
                c = tuple(round(p * (255 - a) / 255 + q * a / 255) for p, q in zip(base, (r_, g_, b_)))
                out[y * w + x] = nearest(choices[cls], c, caches[cls])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


def redraw_info(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    st = STYLE["info"]
    out = list(vals)
    x0, y0, rw, rh = rects(row)[0]
    for j in range(rh):
        for i in range(rw):
            out[(y0 + j) * w + x0 + i] = 0
    f = gfx.font(st["size"], st["weight"])
    cap = f.getbbox("H")
    lines = texts(row, 2)
    for n, text in enumerate(lines):
        im = Image.new("1", (w, h), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((st["x"], n * st["band"] + st["cap_top"] - cap[1]), text, font=f, fill=1)
        bb = im.getbbox()
        assert bb and bb[2] - 1 <= st["max_x"], f"status: '{text}' runs to x {bb and bb[2] - 1} (max {st['max_x']})"
        assert bb[3] <= (n + 1) * st["band"], f"status: '{text}' runs below its band"
        px = im.load()
        for y in range(bb[1], bb[3]):
            for x in range(bb[0], bb[2]):
                if px[x, y]:
                    out[y * w + x] = st["ink"]
    # preview white on black, the way the strip reads in game
    prev = Image.new("RGB", (w, h))
    prev.putdata([(255, 255, 255) if v else (0, 92, 52) for v in out])
    return gfx.encode(data, out, w, g), prev


def redraw(data, pal, row):
    return redraw_info(data, pal, row) if row["path"] == INFO else redraw_main(data, pal, row)


def widths():
    import csv
    with open(ROOT / "gfx" / "status.tsv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    for row in rows:
        if row["path"] == MAIN:
            for text, (cls, r, anchor, align, cap_top) in zip(texts(row, len(LABELS)), LABELS):
                if cls == "plate":
                    cap_top = 0
                bb = label_layer(text, cls, anchor, align, cap_top, (256, 192)).getbbox()
                print(f"{text}\t{cls}\tink x {bb[0]}..{bb[2] - 1} (width {bb[2] - bb[0]})")
        else:
            st = STYLE["info"]
            f = gfx.font(st["size"], st["weight"])
            for text in texts(row, 2):
                print(f"{text}\tinfo\tink width {round(f.getlength(text))} from x {st['x']} (max x {st['max_x']})")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
