"""gfx_locations.py: group module for the location names (see tools/gfx.py).

Two kinds of file:

PocketBook_Pos_NN.NCGR (36 files, 104x16 4bpp tiled): the location plate on the status screen, drawn by the
PocketBook_Screen layer at x 144..247, y 80..95, under the board label "Current Location". Every plate is the blank
plate Pos_21 (index 1 dark green; edge index 2 at x 93 rows 0..4 and x 94..95; index 0 at x 96..103) plus the name in
white antialiased into the 1..15 green-to-white ramp, centred on x 50, rows 0..10. The English clears x 0..93 back to
the blank plate and draws the name in the status board class: Nunito 700, 10 px (9 px for names that don't fit),
letter spacing -1, white, centred on x 50 (slid left for names wider than the room right of the centre), cap centred
on row 5. Pixels map to the nearest colour of PocketBook.NCLR palette 0 among indices 1..15 (a monotone ramp: the same
indices read right under the other green palettes the screen may load).

AdvMove/Image/AdvMove_place_m.NCBR (4bpp, linear, 1D OBJ mapping, unit 128): 18 cells (AdvMove_place_m.NCER), each a
152x24 yellow name tag made of 12 OBJs in its own 0x800-byte block (CELL_OBJS; every OBJ is a row-major w x h
bitmap). The name is brown on the flat tag colour (index e) right of a paw print (x 23..31), centred on x 92. The
English clears the tag interior x 34..151, rows 4..20 to index e and draws the name: Nunito 800, 12 px (11 px when
needed), letter spacing -1, fill (148, 49, 0) (index 2), antialiased into the indices the original names used.

gfx/locations.tsv: one row per Pos file that changes (no row for Pos_16, already "UNKNOWN", or Pos_21, blank) and
one row for AdvMove_place_m with the 18 cell names in cell order, separated by " / ".
`python -X utf8 tools/gfx_locations.py widths` prints each name's size and ink box.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

PB = "_Data/Compo/PocketBook/"
PLACE = "_Data/AdvMove/Image/AdvMove_place_m.NCBR"

STYLE = dict(
    pal=lambda path: PLACE[:-5] + ".NCLR" if path == PLACE else PB + "PocketBook.NCLR",
    rotate=0, lines=1,
    pos=dict(sizes=(10, 9), weight=700, track=-1, fill=(255, 255, 255), centre=50, left=1, right=92, cap_mid=5,
             clear=(0, 0, 94, 16)),
    tag=dict(sizes=(12, 11), weight=800, track=-1, fill=(148, 49, 0), centre=92, left=35, right=150, bg=0xE,
             clear=(34, 4, 118, 17)))

# --- AdvMove_place_m cells ----------------------------------------------------------------------------------------
CELL_BYTES = 0x800  # each place cell's OBJs sit in their own 0x800-byte block (tiles 16*i .. 16*i+15, unit 128)
# OBJs of a cell, relative to the cell's block: (x, y, w, h, byte offset); the cell is 152x24 (OAM x -24..127)
CELL_OBJS = [(0, 0, 32, 16, 0x000), (32, 0, 32, 16, 0x100), (64, 0, 32, 16, 0x200), (96, 0, 32, 16, 0x300),
             (128, 0, 16, 16, 0x400), (144, 0, 8, 16, 0x480),
             (0, 16, 32, 8, 0x500), (32, 16, 32, 8, 0x580), (64, 16, 32, 8, 0x600), (96, 16, 32, 8, 0x680),
             (128, 16, 16, 8, 0x700), (144, 16, 8, 8, 0x780)]
CELL_W, CELL_H, N_CELLS = 152, 24, 18


def cell_get(vals, i):
    """The 152x24 index image of place cell i (list of rows) from decoded vals (row-major pixels of the file)."""
    img = [[0] * CELL_W for _ in range(CELL_H)]
    for x0, y0, w, h, off in CELL_OBJS:
        p = (i * CELL_BYTES + off) * 2
        for k in range(w * h):
            img[y0 + k // w][x0 + k % w] = vals[p + k]
    return img


def cell_put(vals, i, img):
    for x0, y0, w, h, off in CELL_OBJS:
        p = (i * CELL_BYTES + off) * 2
        for k in range(w * h):
            vals[p + k] = img[y0 + k // w][x0 + k % w]


def cell_rects(i, rect):
    """Rects in decoded-file space (256 wide) covering cell i's pixels inside rect (cell coordinates)."""
    rx, ry, rw, rh = rect
    runs = {}
    for x0, y0, w, h, off in CELL_OBJS:
        for y in range(max(ry, y0), min(ry + rh, y0 + h)):
            a, b = max(rx, x0), min(rx + rw, x0 + w)
            if a >= b:
                continue
            p = (i * CELL_BYTES + off) * 2 + (y - y0) * w + (a - x0)
            runs.setdefault(p // 256, []).append((p % 256, b - a))
    out = []
    for row, segs in sorted(runs.items()):
        segs.sort()
        cur = list(segs[0])
        for x, n in segs[1:]:
            if x == cur[0] + cur[1]:
                cur[1] += n
            else:
                out.append((cur[0], row, cur[1], 1))
                cur = [x, n]
        out.append((cur[0], row, cur[1], 1))
    return out


def check_layout(rom):
    """The cell table matches CELL_OBJS for every cell (guards the hard-coded layout); returns the cell count."""
    cells, _ = nitro_gfx.parse_recn(bytes(rom.getFileByName(PLACE[:-5] + ".NCER")))
    for i, objs in enumerate(cells):
        got = sorted((o["x"] + 24, o["y"] + 95, o["w"], o["h"], o["tile"] * 128 - i * CELL_BYTES) for o in objs)
        assert got == sorted(CELL_OBJS), f"place cell {i}: {got}"
    return len(cells)


# --- drawing ------------------------------------------------------------------------------------------------------

def advance(f, text, track):
    """x of each glyph and the total advance with letter spacing `track` between glyphs, except after a space."""
    def gaps(i):
        return sum(1 for k in range(1, i + 1) if text[k - 1] != " ")
    xs = [f.getlength(text[:i]) + gaps(i) * track for i in range(len(text))]
    return xs, f.getlength(text) + gaps(len(text) - 1) * track


def fit(text, st):
    """The biggest size in the class range at which text fits between st['left'] and st['right']."""
    hi, lo = st["sizes"]
    for size in range(hi, lo - 1, -1):
        f = gfx.font(size, st["weight"])
        if advance(f, text, st["track"])[1] + 1 <= st["right"] - st["left"] + 1:
            return f
    raise SystemExit(f"gfx_locations: '{text}' does not fit {st['right'] - st['left'] + 1} px at {lo} px")


def label(text, st, w, h, cap_mid):
    """RGBA (w x h) of text centred on st['centre'] (clamped into left..right), cap centred on row cap_mid."""
    f = fit(text, st)
    _, tw = advance(f, text, st["track"])
    x = min(max(round(st["centre"] - tw / 2), st["left"]), round(st["right"] + 1 - tw))
    cap = f.getbbox("H")
    y = round(cap_mid - (cap[3] - cap[1]) / 2) - cap[1]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    xs, _ = advance(f, text, st["track"])
    for gx, ch in zip(xs, text):
        d.text((x + gx, y), ch, font=f, fill=st["fill"] + (255,))
    return im, f.size


def composite(img, w, rect, layer, pal, choices):
    """Blend layer (RGBA, image-sized) over the index image img (flat, width w) inside rect; nearest of choices."""
    x0, y0, rw, rh = rect
    px = layer.load()
    cache = {}
    for y in range(y0, y0 + rh):
        for x in range(x0, x0 + rw):
            r, g, b, a = px[x, y]
            if not a:
                continue
            base = pal[img[y * w + x]]
            c = tuple(round(p * (255 - a) / 255 + q * a / 255) for p, q in zip(base, (r, g, b)))
            if c not in cache:
                cache[c] = min(choices, key=lambda vc: sum((p - q) ** 2 for p, q in zip(vc[1], c)))[0]
            img[y * w + x] = cache[c]


def redraw_pos(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    st = STYLE["pos"]
    out = list(vals)
    x0, y0, rw, rh = st["clear"]
    for y in range(y0, y0 + rh):
        for x in range(x0, x0 + rw):
            out[y * w + x] = 2 if x == 93 and y <= 4 else 1  # the blank plate (Pos_21)
    sub = pal[:16]
    layer, _ = label(row["en"], st, w, h, st["cap_mid"])
    composite(out, w, (x0, y0, rw, rh), layer, sub, [(v, sub[v]) for v in range(1, 16)])
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, sub)


def texts(row):
    parts = [s.strip() for s in row["en"].split(" / ")]
    assert len(parts) == N_CELLS, f"locations.tsv {row['path']}: want {N_CELLS} ' / '-separated names, got {parts}"
    return parts


def redraw_place(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    st = STYLE["tag"]
    sub = pal[:16]
    out = list(vals)
    cx, cy, cw, ch = st["clear"]
    sheet = Image.new("RGB", (CELL_W, N_CELLS * (CELL_H + 2)), (255, 0, 255))
    for i, text in enumerate(texts(row)):
        img = cell_get(vals, i)
        used = sorted({img[y][x] for y in range(cy, cy + ch) for x in range(cx, cx + cw)} - {0})
        flat = [v for r in img for v in r]
        for y in range(cy, cy + ch):
            for x in range(cx, cx + cw):
                flat[y * CELL_W + x] = st["bg"]
        if text:
            layer, _ = label(text, st, CELL_W, CELL_H, 12)
            composite(flat, CELL_W, st["clear"], layer, sub, [(v, sub[v]) for v in used])
        else:
            flat = [v for r in img for v in r]  # empty name: keep the cell
        img = [flat[y * CELL_W:(y + 1) * CELL_W] for y in range(CELL_H)]
        cell_put(out, i, img)
        im = Image.new("RGB", (CELL_W, CELL_H))
        im.putdata([sub[v] for v in flat])
        sheet.paste(im, (0, i * (CELL_H + 2)))
    return gfx.encode(data, out, w, g), sheet


def redraw(data, pal, row):
    return redraw_place(data, pal, row) if row["path"] == PLACE else redraw_pos(data, pal, row)


def rects(row):
    if row["path"] == PLACE:
        return [r for i in range(N_CELLS) for r in cell_rects(i, STYLE["tag"]["clear"])]
    return [STYLE["pos"]["clear"]]


def widths():
    import csv
    with open(ROOT / "gfx" / "locations.tsv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    for row in rows:
        if not row["en"].strip():
            continue
        if row["path"] == PLACE:
            for i, text in enumerate(texts(row)):
                im, size = label(text, STYLE["tag"], CELL_W, CELL_H, 12)
                bb = im.getbbox()
                print(f"cell {i:02d}\t{text}\t{size} px\tink x {bb[0]}..{bb[2] - 1} y {bb[1]}..{bb[3] - 1}")
        else:
            im, size = label(row["en"], STYLE["pos"], 104, 16, STYLE["pos"]["cap_mid"])
            bb = im.getbbox()
            print(f"{row['path'].split('/')[-1]}\t{row['en']}\t{size} px\tink x {bb[0]}..{bb[2] - 1} y {bb[1]}..{bb[3] - 1}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
