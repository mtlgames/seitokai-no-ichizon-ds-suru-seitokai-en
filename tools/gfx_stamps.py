"""gfx_stamps.py: the 私立碧陽学園生徒会 公認 seal outside the save screen (graphics group "stamps", tools/gfx.py loads
this module).

gfx/stamps.tsv: one row per file; jp and en hold the seal's three texts separated by " / ": ring top, ring bottom,
centre (私立碧陽学園 / 生徒会 / 公認 -> HEKIYOU ACADEMY / STUDENT COUNCIL / APPROVED, as group "backup" lettered the
save-screen seals; the lettering itself is gfx_backup._seal_mask, so every seal in the game reads alike).

- EyeCatch/stamp.NCBR: 8bpp linear 128x256, stamp.NCLR a grey ramp (index ~ brightness; 0 clear). stamp.dat cuts
  (14,14)-(113,113): one 100 px seal centred at (64, 64): black outer rings r 44..50, a white band r 28..43 (kanji
  over the top, a small Latin line and rules along the bottom), a ring at r 26..27, a black disc r < 24.5 with 公認
  in white.
- Trial/Image/Fancy*/CharaFace*_0{0,1}_05.NCBR (42 files): 8bpp linear 256x256; each holds the same 64 px seal at
  (192, 0) (identical indices 2..15 in every file; 2 = darkest, 15 = lightest under each file's own palette, which
  tints it to the portrait): centre (224, 32), outer rings r 29..31, band r 19..28, inner ring r 18, dark disc
  r < 15.5 with 公認 in the light colour.
The band is cleared to the seal's paper (lightest colour) and lettered in its ink (darkest); the disc is cleared to
the ink and lettered in the paper. Each pixel is then the nearest of the colours the original seal used.
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx  # noqa: E402
import gfx_backup  # noqa: E402  (seal lettering shared with the save screen's seals)

STAMP = "_Data/EyeCatch/stamp.NCBR"
FACES = [f"_Data/Trial/Image/Fancy{c:02d}/CharaFace{c:02d}_{v:02d}_05.NCBR" for c in range(21) for v in (0, 1)]

# per file kind: area (x, y, w, h), centre (continuous coordinates), disc radius, band (r0, r1)
SEALS = {
    "stamp": dict(rect=(14, 14, 100, 100), centre=(64.0, 64.0), disc=24.5, band=(28.0, 43.5)),
    "face": dict(rect=(192, 0, 64, 64), centre=(224.0, 32.0), disc=15.5, band=(19.0, 28.5), plain_centre=True),
}
CENTRE_TRACK = -0.5        # px between letters of a plain centre word (small seals: no rules, biggest size that fits)

STYLE = dict(pal=lambda path: path.rsplit(".", 1)[0] + ".NCLR", rect=(0, 0, 128, 128), rotate=0, weight=900,
             fill=(0, 0, 0), outline=(255, 255, 255), stroke=0, sizes=(8, 8), lines=1)

KEYS = ("私立碧陽学園", "生徒会", "公認")
SS = gfx_backup.SS


def kind(path):
    if path == STAMP:
        return "stamp"
    if path in FACES:
        return "face"
    raise SystemExit(f"gfx_stamps: no seal known in {path}")


def texts(row):
    jp = [s.strip() for s in row["jp"].split(" / ")]
    en = [s.strip() for s in row["en"].split(" / ")]
    assert tuple(jp) == KEYS and len(en) == 3, f"stamps.tsv {row['path']}: want jp {' / '.join(KEYS)} + 3 en"
    return en


def _mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def centre_word(size, centre, radius, word):
    """L mask of one word centred on the disc: the biggest Nunito 900 whose ink box fits inside the circle."""
    for px in range(16, 3, -1):
        f = gfx.font(px * SS, 900)
        adv = [f.getlength(c) for c in word]
        total = sum(adv) + CENTRE_TRACK * SS * (len(word) - 1)
        b = f.getbbox("H", anchor="ls")
        cap = (b[3] - b[1]) / SS
        half_w, half_h = total / SS / 2, cap / 2
        if half_w ** 2 + half_h ** 2 <= radius ** 2:
            break
    else:
        raise SystemExit(f"gfx_stamps: '{word}' does not fit a disc of radius {radius}")
    w, h = size
    big = Image.new("L", (w * SS, h * SS), 0)
    d = ImageDraw.Draw(big)
    x = centre[0] * SS - total / 2
    for c, a in zip(word, adv):
        d.text((x, centre[1] * SS + cap * SS / 2), c, font=f, anchor="ls", fill=255)
        x += a + CENTRE_TRACK * SS
    return big.resize((w, h), Image.BOX)


def redraw(data, pal, row):
    vals, w, h, g = gfx.decode(data)
    out = list(vals)
    s = SEALS[kind(row["path"])]
    x0, y0, rw, rh = s["rect"]
    cx, cy = s["centre"][0] - x0, s["centre"][1] - y0
    sub = pal[:256]
    used = sorted({vals[(y0 + j) * w + x0 + i] for j in range(rh) for i in range(rw)} - {0})
    ink = sub[min(used, key=lambda v: lum(sub[v]))]
    paper = sub[max(used, key=lambda v: lum(sub[v]))]
    words = texts(row)
    if s.get("plain_centre"):
        mask = gfx_backup._seal_mask((rw, rh), (cx, cy), s["disc"], s["band"], words[:2] + [""])
        mask = ImageChops.lighter(mask, centre_word((rw, rh), (cx, cy), s["disc"] - 1, words[2]))
    else:
        mask = gfx_backup._seal_mask((rw, rh), (cx, cy), s["disc"], s["band"], words)
    cache = {}

    def pick(c):
        if c not in cache:
            cache[c] = min(used, key=lambda u: sum((p - q) ** 2 for p, q in zip(sub[u], c)))
        return cache[c]

    for j in range(rh):
        for i in range(rw):
            fl = (y0 + j) * w + x0 + i
            if vals[fl] == 0:
                continue
            r = math.hypot(i + .5 - cx, j + .5 - cy)
            a = mask.getpixel((i, j)) / 255
            if r < s["disc"]:
                out[fl] = pick(_mix(ink, paper, a))
            elif s["band"][0] <= r < s["band"][1]:
                out[fl] = pick(_mix(paper, ink, a))
            elif a > 0.1:
                raise SystemExit(f"gfx_stamps: lettering outside the band / disc at {(i, j)} in {row['path']}")
    return gfx.encode(data, out, w, g), gfx.preview(out, w, h, sub)


def rects(row):
    return [SEALS[kind(row["path"])]["rect"]]
