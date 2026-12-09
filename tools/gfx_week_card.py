"""Graphics group week_card: the week card shown before each week's story (proc 0x11, CProcWeekStart).

Both files are 8bpp linear OBJ banks (RGCN w = h = 0xFFFF) cut into sprites by their .NCER: 1D mapping, unit 128
bytes, pixels row-major across each OBJ. Pixels are edited per cell (cell space = OAM x, y), not on the 256-wide
linear decode, which is only the byte order.

- Week_01.NCBR, cell 0 (256x192, two 56-row bands): top band "-* 生徒会の一存 *----" (white, antialiased on orange
  239, ornaments and rule in yellow 250). en = the series title; the rule and right ornament move to follow it.
  The bottom band's romaji "seitokai no ichizon" stays.
- Week_02.NCBR, cells 0-9 = digits, 10 = 月, 11 = 週 (40x40, pale-yellow 254 fill, 2 px orange 236 outline, hard edge
  on transparent 0), 12-17 = circles. The game composes "<month>月<week>週" from them; en is "<for 月>|<for 週>".
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402
import nitro_gfx  # noqa: E402

STYLE = dict(pal=lambda path: path[:-5] + ".NCLR")
UNIT = 128  # bytes per 1D tile unit (RGCN mapping 0x200010)
W01, W02 = "_Data/Week/Week_01.NCBR", "_Data/Week/Week_02.NCBR"

# Banner class (Week_01): white on orange, no outline, same height as the Japanese (rows 36..52).
BANNER = dict(weight=900, size=12, fill=(255, 255, 255), bg=239, rule=250,
              region=(16, 33, 256, 54),   # cell-space x0, y0, x1, y1 rebuilt (left ornament x 9..14 kept)
              text_x=20, mid_y=44,         # Japanese starts at x 20, glyph rows 36..52
              orn=(122, 43, 128, 49),      # right ornament block (x0, y0, x1, y1), rule rows 45-46 follow it
              gap=4)                       # text end -> ornament, as in the original (117 -> 122)
# Unit sprite class (Week_02 cells 10, 11): like the digits.
UNITS = dict(weight=700, size=12, fill=(255, 255, 131), outline=(230, 106, 24), stroke=2, cells=(10, 11),
             base_y=34)                    # text baseline row in the 40x40 cell (digits sit on rows 5..36)


def _cells(path):
    cells, _ = nitro_gfx.parse_recn(bytes(_rom().getFileByName(path[:-5] + ".NCER")))
    return cells


_ROM = []


def _rom():
    if not _ROM:
        _ROM.append(gfx.orig_rom())
    return _ROM[0]


def cell_map(objs):
    """{(x, y) cell-relative to the cell's top-left: byte index in the RGCN pixel data}."""
    m = {}
    for o in objs:
        for k in range(o["w"] * o["h"]):
            m[(o["x"] + k % o["w"], o["y"] + k // o["w"])] = o["tile"] * UNIT + k
    x0 = min(x for x, _ in m)
    y0 = min(y for _, y in m)
    return {(x - x0, y - y0): b for (x, y), b in m.items()}


def _nearest(c, choices, cache):
    if c not in cache:
        cache[c] = min(choices, key=lambda vc: sum((a - b) ** 2 for a, b in zip(vc[1], c)))[0]
    return cache[c]


def _banner(vals, pal, en, cmap):
    """Rebuild the Week_01 top band from x 16: text, then the right ornament and the rule to the edge."""
    st = BANNER
    x0, y0, x1, y1 = st["region"]
    old = {p: vals[b] for p, b in cmap.items()}
    f = gfx.font(st["size"], st["weight"])
    tw = int(round(f.getlength(en)))
    ox = st["text_x"] + tw + st["gap"]
    ow = st["orn"][2] - st["orn"][0]
    if ox + ow + 4 > x1:
        raise SystemExit(f"week_card: banner '{en}' is {tw} px, ends at {ox + ow}; room to {x1 - 4}")
    # text in RGB on the band colour, mapped to the indices the Japanese glyphs used (not the yellow rule)
    im = Image.new("RGB", (x1 - x0, y1 - y0), pal[st["bg"]])
    d = ImageDraw.Draw(im)
    asc, desc = f.getmetrics()
    bb = f.getbbox(en)  # (l, t, r, b) relative to the drawing origin
    top = st["mid_y"] - y0 - (bb[1] + bb[3]) // 2
    d.text((st["text_x"] - x0, top), en, font=f, fill=st["fill"])
    used = {old[(x, y)] for x in range(20, 118) for y in range(36, 53)} - {0, st["rule"]}
    choices = [(v, pal[v]) for v in sorted(used)]
    cache = {}
    new = {}
    for y in range(y0, y1):
        for x in range(x0, x1):
            new[(x, y)] = _nearest(im.getpixel((x - x0, y - y0)), choices, cache)
    # right ornament block, then the rule (copy of an all-rule column) to the right edge
    a0, b0, a1, b1 = st["orn"]
    for y in range(b0, b1):
        for i in range(ow):
            v = old[(a0 + i, y)]
            if v != st["bg"]:
                new[(ox + i, y)] = v
    for x in range(ox + ow, x1):
        for y in range(y0, y1):
            if old[(200, y)] != st["bg"]:
                new[(x, y)] = old[(200, y)]
    return new


def _unit(pal, text, old):
    """A 40x40 unit sprite like the digits: pale-yellow fill, 2 px orange outline, hard edge on transparent."""
    st = UNITS
    f = gfx.font(st["size"], st["weight"])
    s = st["stroke"]
    tw = f.getlength(text)
    if tw + 2 * s > 40:
        raise SystemExit(f"week_card: unit '{text}' is {tw:.0f}+{2 * s} px, sprite is 40")
    pos = ((40 - tw) / 2, st["base_y"])
    mask = Image.new("L", (40, 40), 0)
    ImageDraw.Draw(mask).text(pos, text, font=f, fill=255, stroke_width=s, stroke_fill=255, anchor="ls")
    face = Image.new("RGB", (40, 40), st["outline"])
    ImageDraw.Draw(face).text(pos, text, font=f, fill=st["fill"], anchor="ls")
    used = sorted(set(old.values()) - {0})
    choices = [(v, pal[v]) for v in used]
    cache = {}
    return {(x, y): (_nearest(face.getpixel((x, y)), choices, cache) if mask.getpixel((x, y)) >= 128 else 0)
            for y in range(40) for x in range(40)}


def _edits(data, pal, row):
    """{byte index: new value} for the row."""
    vals, w, h, g = gfx.decode(data)
    cells = _cells(row["path"])
    out = {}
    if row["path"] == W01:
        cmap = cell_map(cells[0])
        for p, v in _banner(vals, pal, row["en"], cmap).items():
            out[cmap[p]] = v
    elif row["path"] == W02:
        words = row["en"].split("|")
        assert len(words) == 2, "Week_02 en: '<for 月>|<for 週>'"
        for ci, word in zip(UNITS["cells"], words):
            cmap = cell_map(cells[ci])
            old = {p: vals[b] for p, b in cmap.items()}
            for p, v in _unit(pal, word, old).items():
                out[cmap[p]] = v
    else:
        raise SystemExit(f"week_card: no layout for {row['path']}")
    return out


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    new = list(vals)
    for b, v in _edits(data, pal, row).items():
        new[b] = v
    out = gfx.encode(data, new, w, g)
    return out, sheet(out, row["path"], pal)


def sheet(data, path, pal):
    """Readable preview: the bank's cells assembled (nitro_gfx.render_cells)."""
    g = nitro_gfx.parse_rgcn(data)
    cells, mapping = nitro_gfx.parse_recn(bytes(_rom().getFileByName(path[:-5] + ".NCER")))
    return nitro_gfx.render_cells(g, pal, cells, mapping)


def rects(row):
    """Every changed byte as (x, y, w, 1) runs in the 256-wide linear decode."""
    rom = _rom()
    data = bytes(rom.getFileByName(row["path"]))
    pal = nitro_gfx.parse_rlcn(bytes(rom.getFileByName(STYLE["pal"](row["path"]))))
    idx = sorted(_edits(data, pal, row))
    out = []
    for b in idx:
        x, y = b % 256, b // 256
        if out and out[-1][1] == y and out[-1][0] + out[-1][2] == x:
            out[-1] = (out[-1][0], y, out[-1][2] + 1, 1)
        else:
            out.append((x, y, 1, 1))
    return out
