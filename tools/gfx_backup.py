"""gfx_backup.py: the save/load screens (graphics group "backup", tools/gfx.py loads this module).

gfx/backup.tsv rows; jp and en hold the labels of one file separated by " / " (same order):
- BackUp/Backup_TEX_01_m.NCGR and its twin .NCBR: 4bpp 256x256 sheets (NCGR tiled, NCBR linear; the same art with
  different index assignments). Four 208x64 prompt panels at y 0, 64, 128, 192 (bank 0: dark-brown anti-aliased text
  on flat yellow, no outline): セーブしますか? / ロードしますか? (prompt + する / しない), セーブ中, セーブしました.
  The right column holds the highlighted する / しない (bank 2: orange text, 2 px white outline, pale glow, on a yellow
  box; index 0 around it is transparent). Backup_TEX_01_m.NCER numbers tiles in the 256-wide sheet (tile = ty*32 + tx)
  and matches the NCGR: panel k = cell k at (-101, -37); highlight する = cell 4 at (-51, -4) <- sheet (208, 64),
  しない = cell 5 at (9, -4) <- (208, 88), so a highlight box lands on panel (50, 33) / (110, 33), exactly over the
  panel's own label. The "..." after セーブ中 is cells 6..9 (bank 1) at (17, -11) = panel (118, 26): "Saving" ends at
  x 115 so the game's animated dots follow it. The NCBR's highlight boxes sit at (208, 24) / (208, 48), 41x17 each.
- BackUp/Backup_TEX_00_m.NCBR: 8bpp linear 128x256; Backup_TEX_00_m.dat (u8 count, then x0 y0 x1 y1 kind, inclusive)
  cuts it: entry 11 = セーブ (0,96)-(39,111), entry 12 = ロード (40,96)-(79,111), yellow plate 39x14, brown text;
  entry 13 = (0,120)-(111,183), a faint teal 私立碧陽学園生徒会 / 公認 seal (centre (54.5, 148.5), r 28).
- BackUp/Backup_OBJ_01_s.NCGR: 8bpp OBJ, 1D 128-byte units, NCER cells 0..2 = the same seal at three sizes (4 x
  64x64 OBJs each, centred on the cell origin; extended palette slot 1 of Backup_OBJ.NCLR: red 83 + pinks, index 0
  clear), the stamp that lands on the save screen.
  Seals: the outer double ring and the inner ring stay; the ring band (kanji over the top, a pale Latin line along
  the bottom) and the centre disc are cleared and re-lettered: the ring's two texts (top reads clockwise, bottom
  upright left to right, a dot between them at 3 and 9 o'clock) and the centre word, in the seal's darkest ink.
- BackUp/Backup_BG_00..07_s.NCGR: 8bpp tiled 256x192 sub-screen art, NSCR identity map. The 生徒会の一存 logo (white
  core, thick orange outline, pale halo) sits bottom right (00, 02, 04, 06) or bottom left (01, 03, 05, 07) over the
  art. Its pixels (orange and warm tints, grown 4 px) are rebuilt by diffusing the surrounding art in, then the
  English is drawn the same way (white fill, 2 px orange outline, soft white halo).
Everything is drawn in RGB and mapped to the nearest colour among the indices the original area used.
`python -X utf8 tools/gfx_backup.py widths` prints the ink box of each English label (for the centring check).
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfx  # noqa: E402

TEX01 = ("_Data/BackUp/Backup_TEX_01_m.NCGR", "_Data/BackUp/Backup_TEX_01_m.NCBR")
TEX00 = "_Data/BackUp/Backup_TEX_00_m.NCBR"
SEAL_OBJ = "_Data/BackUp/Backup_OBJ_01_s.NCGR"
BGS = {f"_Data/BackUp/Backup_BG_0{n}_s.NCGR": n % 2 for n in range(8)}     # 0 = logo bottom right, 1 = left

# label classes: (size, weight)
PROMPT = (14, 900)        # prompt panels and their Yes / No (one class: the highlight must cover the panel label)
TAB = (13, 900)           # TEX_00 Save / Load plates

BROWN = (139, 49, 0)
YELLOW = (255, 213, 90)
ORANGE = (255, 148, 0)
WHITE = (255, 255, 255)

PANEL_BANK, BUTTON_BANK = 0, 2

# TEX_01 panel jobs per jp label: (panel, anchor, x, baseline) in panel coordinates (panel k starts at y 64k)
PANEL_TEXT = {
    "セーブしますか?": (0, "ms", 101, 23), "ロードしますか?": (1, "ms", 101, 23),
    "セーブ中": (2, "rs", 115, 34), "セーブしました": (3, "ms", 101, 34),
}   # centred prompts at panel x 101 = screen x 128 (panel at cell offset -101): the JP ink is centred there
    # (inkbox on the load prompt: JP margins 48/49; at x 104 the English sat 3 px right, 44/38)
BUTTON_X = {"する": 65, "しない": 131}     # centre of the highlight box on the panel (box (50,33,30,17) / (110,33,42,17))
BUTTON_BASE = 45                          # panel baseline of Yes / No (box rows 33..49)
PANEL_CLEAR = (12, 6, 184, 46)            # x 12..195, y 6..51 of each panel: flat yellow but for the Japanese
# highlight boxes (x, y, w, h) in the sheet, per file
BOXES = {
    TEX01[0]: {"する": (208, 64, 30, 17), "しない": (208, 88, 42, 17)},
    TEX01[1]: {"する": (208, 24, 41, 17), "しない": (208, 48, 41, 17)},
}
BOX_BASE = 12                             # baseline row inside a box (= panel row 45 - box top 33)

TABS = {"セーブ": (0, 96, 39, 14), "ロード": (40, 96, 39, 14)}
TAB_BASE = 11                             # baseline row inside a plate

# Seals: centre (continuous coordinates; pixel (x, y) is at (x + .5, y + .5)), centre disc radius, ring band radii.
SEAL_TEX00 = dict(rect=(0, 120, 110, 56), centre=(54.5, 148.5), disc=14.5, band=(17.0, 24.6),
                  ink=(0, 176, 100), paper=(0, 139, 82))
SEAL_CELLS = [dict(disc=20.5, band=(23.5, 34.5)), dict(disc=25.5, band=(28.5, 43.5)),
              dict(disc=30.5, band=(34.5, 51.5))]
SEAL_INK, SEAL_PAPER = (255, 49, 98), (255, 189, 205)
SEAL_SLOT, SEAL_UNIT = 1, 128              # extended palette slot; bytes per OBJ tile unit
SEAL_GAP = 12                             # degrees left free around each separator dot (3 and 9 o'clock)
SEAL_TRACK = 0.12                         # extra letter spacing, in cap heights
SS = 4                                    # supersampling of the seal lettering

# Logo: (rect rebuilt and redrawn, centre x of the text) per side; two lines, baselines in screen rows.
LOGO = {0: ((82, 148, 174, 44), 170), 1: ((0, 148, 174, 44), 86)}   # the JP sat at x 107..251 / 5..149
LOGO_JP = {0: (104, 154, 150, 38), 1: (2, 154, 150, 38)}             # where the logo's orange can be
LOGO_CLS = (14, 900)
LOGO_BASES = (171, 187)
LOGO_FILL, LOGO_EDGE, LOGO_GLOW = (255, 255, 255), (255, 148, 49), (255, 246, 240)
LOGO_STROKE, LOGO_GROW = 2, 4

STYLE = dict(pal=lambda path: ("_Data/BackUp/Backup_OBJ.NCLR" if path == SEAL_OBJ
                               else path.rsplit(".", 1)[0] + ".NCLR"), rect=(0, 0, 256, 256), rotate=0,
             weight=PROMPT[1], fill=BROWN, outline=YELLOW, stroke=0, sizes=(PROMPT[0], PROMPT[0]), lines=1)


def _labels(row):
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert len(jp) == len(en), f"{row['path']}: {len(jp)} jp labels, {len(en)} en"
    return list(zip(jp, en))


def _map(img, used, pal):
    """Index per pixel of an RGB image: the nearest colour among `used` (pal = the bank's colours)."""
    cache, out = {}, []
    raw = img.tobytes()
    for c in (tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)):
        if c not in cache:
            cache[c] = min(used, key=lambda v: sum((a - b) ** 2 for a, b in zip(pal[v], c)))
        out.append(cache[c])
    return out


def _ink(text, cls, anchor, xy, stroke=0):
    f = gfx.font(*cls)
    return ImageDraw.Draw(Image.new("L", (1, 1))).textbbox(xy, text, font=f, anchor=anchor, stroke_width=stroke)


def _draw(size, text, cls, anchor, xy, fill, bg, stroke=0, stroke_fill=None):
    im = Image.new("RGBA", size, bg + (255,))
    ImageDraw.Draw(im).text(xy, text, font=gfx.font(*cls), anchor=anchor, fill=fill + (255,),
                            stroke_width=stroke, stroke_fill=(stroke_fill or fill) + (255,))
    return im.convert("RGB")


def _bank(pal, bits, bank):
    n = 16 if bits == 4 else 256
    return pal[bank * n:(bank + 1) * n]


def _paint(out, w, rect, idx):
    x0, y0, rw, rh = rect
    for j in range(rh):
        out[(y0 + j) * w + x0:(y0 + j) * w + x0 + rw] = idx[j * rw:(j + 1) * rw]


def _used(vals, w, rect, skip=()):
    x0, y0, rw, rh = rect
    return sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)} - set(skip))


def _fits(name, ink, rect):
    x0, y0, rw, rh = rect
    if ink[0] < 0 or ink[1] < 0 or ink[2] > rw or ink[3] > rh:
        raise SystemExit(f"gfx_backup: '{name}' ink {ink} leaves its {rw}x{rh} area at {(x0, y0)}")


# --- TEX_01: prompt panels ----------------------------------------------------------------------------------------

def _panel_jobs(row):
    """[(rect, [(text, anchor, x, y)..])] per panel with English (coordinates inside the rect)."""
    panels = {}
    for jp, en in _labels(row):
        if not en:
            continue
        if jp in PANEL_TEXT:
            k, anc, x, y = PANEL_TEXT[jp]
            panels.setdefault(k, []).append((en, anc, x, y))
        elif jp in BUTTON_X:
            for k in (0, 1):
                panels.setdefault(k, []).append((en, "ms", BUTTON_X[jp], BUTTON_BASE))
        else:
            raise SystemExit(f"gfx_backup: unknown TEX_01 label {jp}")
    cx, cy, cw, ch = PANEL_CLEAR
    return [((cx, 64 * k + cy, cw, ch), [(t, a, x - cx, y - cy) for t, a, x, y in jobs])
            for k, jobs in sorted(panels.items())]


def _button_jobs(row):
    return [(BOXES[row["path"]][jp], en) for jp, en in _labels(row) if jp in BUTTON_X and en]


def _redraw_tex01(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    p0 = _bank(pal, g["bits"], PANEL_BANK)
    for rect, jobs in _panel_jobs(row):
        x0, y0, rw, rh = rect
        im = Image.new("RGB", (rw, rh), YELLOW)
        for text, anc, x, y in jobs:
            _fits(text, _ink(text, PROMPT, anc, (x, y)), rect)
            ImageDraw.Draw(im).text((x, y), text, font=gfx.font(*PROMPT), anchor=anc, fill=BROWN)
        _paint(out, w, rect, _map(im, _used(vals, w, rect), p0))
    p2 = _bank(pal, g["bits"], BUTTON_BANK)
    for rect, text in _button_jobs(row):
        x0, y0, rw, rh = rect
        xy = (rw / 2, BOX_BASE)
        _fits(text, _ink(text, PROMPT, "ms", xy, stroke=2), rect)
        im = _draw((rw, rh), text, PROMPT, "ms", xy, ORANGE, YELLOW, stroke=2, stroke_fill=WHITE)
        _paint(out, w, rect, _map(im, _used(vals, w, rect, skip=(0,)), p2))
    prev = gfx.preview(out, w, h, p0)
    for rect, _ in _button_jobs(row):
        x0, y0, rw, rh = rect
        b = Image.new("RGB", (rw, rh))
        b.putdata([p2[out[(y0 + j) * w + x0 + i]] for j in range(rh) for i in range(rw)])
        prev.paste(b, (x0, y0))
    return gfx.encode(data, out, w, g), prev


# --- seals --------------------------------------------------------------------------------------------------------

SEAL_KEYS = ("私立碧陽学園", "生徒会", "公認")    # ring top, ring bottom, centre


def _seal_texts(row):
    got = dict(_labels(row))
    return [got.get(k, "") for k in SEAL_KEYS]


def _seal_clear(dx, dy, disc, band):
    r = math.hypot(dx, dy)
    return r < disc or band[0] <= r < band[1]


def _seal_size(texts, band, disc):
    """(ring size, centre size) in px: the biggest Nunito 900 whose caps fit the band and whose ring texts each fit
    a half circle less the separator gap; the centre word fits the disc."""
    r0, r1 = band
    rmid = (r0 + r1) / 2
    arc = math.radians(180 - SEAL_GAP) * rmid
    ring = None
    for size in range(24, 3, -1):
        f = gfx.font(size * SS, 900)
        cap = f.getbbox("H", anchor="ls")
        cap = (cap[3] - cap[1]) / SS
        if cap > r1 - r0 - 1.5:
            continue
        if all(_arc_len(f, t, cap * SS) / SS <= arc for t in texts[:2] if t):
            ring = size
            break
    mid = None
    for size in range(24, 3, -1):
        f = gfx.font(size * SS, 900)
        b = f.getbbox(texts[2] or "H", anchor="ls")
        cap, wide = (b[3] - b[1]) / SS, (b[2] - b[0]) / SS
        if cap / 2 + 1 < disc and wide + 2 <= 2 * math.sqrt(disc ** 2 - (cap / 2 + 1) ** 2):
            mid = size
            break
    if ring is None or mid is None:
        raise SystemExit(f"gfx_backup: seal texts {texts} do not fit band {band} / disc {disc}")
    return ring, mid


def _arc_len(f, text, cap):
    return sum(f.getlength(c) for c in text) + SEAL_TRACK * cap * (len(text) - 1)


def _seal_mask(size, centre, disc, band, texts):
    """L mask (0..255) of the seal lettering: ring top (clockwise, tops outward), ring bottom (upright, tops inward),
    a dot at 3 and 9 o'clock, the centre word."""
    w, h = size
    big = Image.new("L", (w * SS, h * SS), 0)
    cx, cy = centre[0] * SS, centre[1] * SS
    ring, mid = _seal_size(texts, band, disc)
    f = gfx.font(ring * SS, 900)
    b = f.getbbox("H", anchor="ls")
    cap = b[3] - b[1]
    rmid = (band[0] + band[1]) / 2 * SS
    for text, bottom in ((texts[0], False), (texts[1], True)):
        if not text:
            continue
        total = _arc_len(f, text, cap)
        pos = -total / 2
        for ch in text:
            adv = f.getlength(ch)
            a = (pos + adv / 2) / rmid                    # radians along the arc from the text's centre
            theta = math.pi - a if bottom else a          # 0 = top, clockwise
            pos += adv + SEAL_TRACK * cap
            if ch == " ":
                continue
            t = int(ring * SS * 3)
            tile = Image.new("L", (t, t), 0)
            ImageDraw.Draw(tile).text((t / 2, t / 2 + cap / 2), ch, font=f, anchor="ms", fill=255)
            rot = 180 - math.degrees(theta) if bottom else -math.degrees(theta)
            tile = tile.rotate(rot, resample=Image.BICUBIC)
            px, py = cx + rmid * math.sin(theta), cy - rmid * math.cos(theta)
            big.paste(255, (int(round(px - t / 2)), int(round(py - t / 2))), tile)
    d = ImageDraw.Draw(big)
    dot = max(1.2 * SS, cap * 0.22)
    for theta in (math.pi / 2, 3 * math.pi / 2):
        px, py = cx + rmid * math.sin(theta), cy - rmid * math.cos(theta)
        d.ellipse((px - dot, py - dot, px + dot, py + dot), fill=255)
    if texts[2]:
        fm = gfx.font(mid * SS, 900)
        bm = fm.getbbox("H", anchor="ls")
        mcap = bm[3] - bm[1]
        d.text((cx, cy + mcap / 2), texts[2], font=fm, anchor="ms", fill=255)
        # a rule above and below the word, across the disc (as on a stamp)
        gap, thick = mcap / 2 + max(SS * 1.5, mcap * 0.35), max(SS, mcap * 0.14)
        rd = disc * SS - SS * 2
        for sign in (-1, 1):
            y = cy + sign * (gap + thick / 2)
            if abs(y - cy) + thick < rd:
                half = math.sqrt(rd ** 2 - (abs(y - cy) + thick / 2) ** 2)
                d.rectangle((cx - half, y - thick / 2, cx + half, y + thick / 2), fill=255)
    return big.resize((w, h), Image.BOX)


def _mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _seal_cells(data):
    """Per NCER cell: {(x, y) image position (cell + 64): [flat indices into gfx.decode's values]}, first = on top."""
    out = []
    for objs in SEAL_OAMS:
        cell = {}
        for ox, oy, tile in objs:
            t0 = tile * SEAL_UNIT // 64
            for k in range(64):
                tt = t0 + k
                for j in range(64):
                    px, py = k % 8 * 8 + j % 8, k // 8 * 8 + j // 8
                    flat = ((tt // 32) * 8 + j // 8) * 256 + (tt % 32) * 8 + j % 8
                    cell.setdefault((ox + px + 64, oy + py + 64), []).append(flat)
        out.append(cell)
    return out


# Backup_OBJ_01_s.NCER: per cell, its four 64x64 OBJs as (x, y, first tile unit)
SEAL_OAMS = [[(-1, -1, 128 * c), (-63, -1, 128 * c + 32), (-1, -63, 128 * c + 64), (-63, -63, 128 * c + 96)]
             for c in range(3)]


def _redraw_seal_obj(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    slot = pal[SEAL_SLOT * 256:(SEAL_SLOT + 1) * 256]
    texts = _seal_texts(row)
    prev = Image.new("RGB", (3 * 128, 128), (40, 40, 40))
    for c, (cell, geo) in enumerate(zip(_seal_cells(data), SEAL_CELLS)):
        used = sorted({vals[f[0]] for f in cell.values()} - {0})
        mask = _seal_mask((128, 128), (64, 64), geo["disc"], geo["band"], texts)
        cache = {}
        for (x, y), flats in cell.items():
            v = vals[flats[0]]
            if _seal_clear(x + .5 - 64, y + .5 - 64, geo["disc"], geo["band"]):
                v = 0
            a = mask.getpixel((x, y)) / 255
            if a >= 0.35:
                key = round(a, 2)
                if key not in cache:
                    c_rgb = _mix(SEAL_PAPER, SEAL_INK, a)
                    cache[key] = min(used, key=lambda u: sum((p - q) ** 2 for p, q in zip(slot[u], c_rgb)))
                v = cache[key]
            for fl in flats:
                out[fl] = v
            if v:
                prev.putpixel((c * 128 + x, y), slot[v])
    return gfx.encode(data, out, w, g), prev


def _redraw_seal_tex00(vals, out, w, pal, texts):
    s = SEAL_TEX00
    x0, y0, rw, rh = s["rect"]
    cx, cy = s["centre"][0] - x0, s["centre"][1] - y0
    used = _used(vals, w, s["rect"], skip=(0,))
    mask = _seal_mask((rw, rh), (cx, cy), s["disc"], s["band"], texts)
    paper = min(used, key=lambda u: sum((p - q) ** 2 for p, q in zip(pal[u], s["paper"])))
    cache = {}
    for j in range(rh):
        for i in range(rw):
            fl = (y0 + j) * w + x0 + i
            v = vals[fl]
            if v == 0:
                continue
            if _seal_clear(i + .5 - cx, j + .5 - cy, s["disc"], s["band"]):
                v = paper
            a = mask.getpixel((i, j)) / 255
            if a > 0.1:
                base = pal[v]
                key = (v, round(a, 2))
                if key not in cache:
                    c_rgb = _mix(base, s["ink"], a)
                    cache[key] = min(used, key=lambda u: sum((p - q) ** 2 for p, q in zip(pal[u], c_rgb)))
                v = cache[key]
            out[fl] = v


# --- TEX_00: Save / Load plates and the seal ----------------------------------------------------------------------

def _tab_jobs(row):
    jobs = []
    for jp, en in _labels(row):
        if jp in SEAL_KEYS:
            continue
        if jp not in TABS:
            raise SystemExit(f"gfx_backup: unknown TEX_00 label {jp}")
        if en:
            jobs.append((TABS[jp], en))
    return jobs


def _redraw_tex00(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    for rect, text in _tab_jobs(row):
        x0, y0, rw, rh = rect
        xy = (rw / 2, TAB_BASE)
        _fits(text, _ink(text, TAB, "ms", xy), rect)
        im = _draw((rw, rh), text, TAB, "ms", xy, BROWN, YELLOW)
        _paint(out, w, rect, _map(im, _used(vals, w, rect), pal[:256]))
    texts = _seal_texts(row)
    if any(texts):
        _redraw_seal_tex00(vals, out, w, pal, texts)
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- BG: the logo -------------------------------------------------------------------------------------------------

def _is_logo(c):
    r, g, b = c
    return r >= 230 and 115 <= g <= 185 and b <= 90


def _inpaint(img, unknown):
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


def _logo_lines(text):
    return text.split("|") if "|" in text else [text]


def _redraw_bg(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    (x0, y0, rw, rh), cx = LOGO[BGS[row["path"]]]
    region = Image.new("RGB", (rw, rh))
    region.putdata([pal[vals[(y0 + j) * w + x0 + i]] for j in range(rh) for i in range(rw)])
    jx, jy, jw, jh = LOGO_JP[BGS[row["path"]]]
    raw = region.tobytes()
    core = Image.new("L", (rw, rh))
    inside = [jx <= x0 + k % rw < jx + jw and jy <= y0 + k // rw < jy + jh for k in range(rw * rh)]
    core.putdata([255 if inside[k] and _is_logo(raw[3 * k:3 * k + 3]) else 0 for k in range(rw * rh)])
    unknown = core.filter(ImageFilter.MaxFilter(2 * LOGO_GROW + 1))
    art = _inpaint(region, unknown)
    lines = _logo_lines(row["en"])
    f = gfx.font(*LOGO_CLS)
    assert len(lines) == len(LOGO_BASES), f"gfx_backup: logo wants {len(LOGO_BASES)} lines: {row['en']}"
    txt = Image.new("L", (rw, rh), 0)
    td = ImageDraw.Draw(txt)
    for line, base in zip(lines, LOGO_BASES):
        xy = (cx - x0, base - y0)
        b = td.textbbox(xy, line, font=f, anchor="ms", stroke_width=LOGO_STROKE)
        if b[0] < 2 or b[1] < 2 or b[2] > rw - 2 or b[3] > rh:
            raise SystemExit(f"gfx_backup: logo line '{line}' ink {b} leaves {(x0, y0, rw, rh)}")
        td.text(xy, line, font=f, anchor="ms", fill=255, stroke_width=LOGO_STROKE, stroke_fill=255)
    glow = txt.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: v * 9 // 10)
    im = Image.composite(Image.new("RGB", (rw, rh), LOGO_GLOW), art, glow)
    d = ImageDraw.Draw(im)
    for line, base in zip(lines, LOGO_BASES):
        d.text((cx - x0, base - y0), line, font=f, anchor="ms", fill=LOGO_FILL,
               stroke_width=LOGO_STROKE, stroke_fill=LOGO_EDGE)
    out = list(vals)
    _paint(out, w, (x0, y0, rw, rh), _map(im, _used(vals, w, (x0, y0, rw, rh)), pal[:256]))
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, pal)


# --- gfx.py hooks -------------------------------------------------------------------------------------------------

def redraw(data, pal, row):
    if row["path"] in TEX01:
        return _redraw_tex01(data, pal, row)
    if row["path"] == TEX00:
        return _redraw_tex00(data, pal, row)
    if row["path"] == SEAL_OBJ:
        return _redraw_seal_obj(data, pal, row)
    if row["path"] in BGS:
        return _redraw_bg(data, pal, row)
    raise SystemExit(f"gfx_backup: no drawing for {row['path']}")


def rects(row):
    if row["path"] in TEX01:
        return [r for r, _ in _panel_jobs(row)] + [r for r, _ in _button_jobs(row)]
    if row["path"] == TEX00:
        return [r for r, _ in _tab_jobs(row)] + ([SEAL_TEX00["rect"]] if any(_seal_texts(row)) else [])
    if row["path"] == SEAL_OBJ:
        return [(0, 0, 256, 192)]               # the file is the three seals and nothing else
    if row["path"] in BGS:
        return [LOGO[BGS[row["path"]]][0]]
    return []


def widths():
    """Ink box of every English label, relative to its area's top-left."""
    import csv
    with open(gfx.GFX / "backup.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["path"] in TEX01:
                for rect, jobs in _panel_jobs(row):
                    for text, anc, x, y in jobs:
                        b = _ink(text, PROMPT, anc, (x, y))
                        print(f"{row['path']}\t{text}\tpanel rect {rect}\tink x {b[0]}..{b[2]} y {b[1]}..{b[3]}"
                              f" ({b[2] - b[0]} px)")
                for rect, text in _button_jobs(row):
                    b = _ink(text, PROMPT, "ms", (rect[2] / 2, BOX_BASE), stroke=2)
                    print(f"{row['path']}\t{text}\tbox {rect}\tink x {b[0]}..{b[2]} y {b[1]}..{b[3]}")
            elif row["path"] == TEX00:
                for rect, text in _tab_jobs(row):
                    b = _ink(text, TAB, "ms", (rect[2] / 2, TAB_BASE))
                    print(f"{row['path']}\t{text}\tplate {rect}\tink x {b[0]}..{b[2]} y {b[1]}..{b[3]}")


if __name__ == "__main__" and sys.argv[1:] == ["widths"]:
    widths()
