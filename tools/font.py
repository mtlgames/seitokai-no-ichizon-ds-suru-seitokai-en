"""font.py: English font changes (called by tools/build.py). docs/re/fonts.md has the findings.

ASCII glyphs in the game's NFTR fonts are packed bitmaps (ink from column 0) with a CWDH triple (left, width,
advance); the original advance is 6 for every ASCII glyph (a fixed half-width pitch). tighten() gives each glyph
advance = left + width + 1, which makes the ASCII proportional if the renderer honours CWDH advances.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from nftr import NFTR  # noqa: E402

FONTS = ["_Data/font/Font1212.NFTR", "_Data/font/Font1010.NFTR", "_Data/font/Font1010ROT90.NFTR"]
SPACE = 3   # advance of the ASCII space
PAD = 0x60  # "`": blank, zero advance. The encoder pads odd single-byte runs with it (text is read in 2-byte units)


HYPHEN = 0x2D


def tighten(f: NFTR, rotated: bool = False):
    for code in range(0x20, 0x7F):
        g = f.cmap[code]
        left, gw, adv = f.width(g)
        if code == PAD:
            f.set_width(g, 0, 0, 0)
            f.set_bitmap(g, [[0] * f.cell_w for _ in range(f.cell_h)])
        elif code == 0x20:
            f.set_width(g, 0, 0, SPACE)
        elif code == HYPHEN and not rotated:
            # with 1 px each side "I-I" (stammers) drew as #.##.# and read "H": one more blank column before the bar
            f.set_bitmap(g, [[0] + list(r[:-1]) for r in f.bitmap(g)])
            f.set_width(g, 0, gw + 1, gw + 2)
        else:
            f.set_width(g, 0, gw, gw + 1)


def apply(rom, log=None):
    for path in FONTS:
        f = NFTR(rom.getFileByName(path))
        tighten(f, rotated="ROT90" in path)
        rom.setFileByName(path, f.save())
    if log:
        log(f"font: tightened ASCII in {len(FONTS)} fonts")
