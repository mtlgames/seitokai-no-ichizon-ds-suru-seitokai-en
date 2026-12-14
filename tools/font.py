"""font.py: English font changes (called by tools/build.py). docs/re/fonts.md has the findings.

ASCII glyphs in the game's NFTR fonts are packed bitmaps (ink from column 0) with a CWDH triple (left, width,
advance); the original advance is 6 for every ASCII glyph (a fixed half-width pitch). tighten() gives each glyph
advance = left + width + 1, which makes the ASCII proportional if the renderer honours CWDH advances.
In the dialogue font the letters and quotes are replaced first by cleaner hand-drawn ones (tools/font_glyphs.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import font_glyphs  # noqa: E402
from nftr import NFTR  # noqa: E402

FONTS = ["_Data/font/Font1212.NFTR", "_Data/font/Font1010.NFTR", "_Data/font/Font1010ROT90.NFTR"]
LETTERS_FONT = FONTS[0]   # dialogue font: A-Z a-z ' " redrawn (tools/font_glyphs.py)
SPACE = 3   # advance of the ASCII space
PAD = 0x60  # "`": blank, zero advance. The encoder pads odd single-byte runs with it (text is read in 2-byte units)


HYPHEN = 0x2D
LOWER_J = 0x6A  # its hook ("#..#" / ".##.") put 3 blank columns before the stem: "reject" read "re ject" (phase 8 VQA)

# Font1010ROT90's ASCII is 4 px wide upright, so M/W/m/w drew as H/H/n/u ("Hore", "sone"). These 5 px upright
# shapes (9 rows, baseline row 8, lowercase from row 2 like its "o") replace them, turned into the font's layout.
WIDE_ROT = {
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#", "#...#", "#...#"],
    "W": ["#...#", "#...#", "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "m": [".....", ".....", "####.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "w": [".....", ".....", "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    # its ' and " are slanted strokes ("It´ll"): the dialogue font's ’ and straight " (decisions D19)
    "'": ["##", "##", ".#", "#.", "..", "..", "..", "..", ".."],
    '"': ["#.#", "#.#", "#.#", "...", "...", "...", "...", "...", "..."],
}


def turn(upright, cell_w, cell_h):
    """upright rows (top first) -> Font1010ROT90 bitmap: rot[r][c] = upright[8 - c][r] (checked against its M)"""
    rot = [[0] * cell_w for _ in range(cell_h)]
    for y, row in enumerate(upright):
        for x, ch in enumerate(row):
            if ch == "#":
                rot[x][len(upright) - 1 - y] = 1
    return rot


def redraw(f: NFTR):
    """Font1212: A-Z a-z ' " -> the hand-drawn shapes of tools/font_glyphs.py; returns the codes redrawn"""
    done = set()
    for ch, (cell, w) in font_glyphs.glyphs(f.cell_w, f.cell_h).items():
        g = f.cmap[ord(ch)]
        ink = max(max(r) for r in f.bitmap(g))
        f.set_bitmap(g, [[ink * v for v in r] for r in cell])
        f.set_width(g, 0, w, w + 1)
        done.add(ord(ch))
    return done


def tighten(f: NFTR, rotated: bool = False, letters: bool = False):
    """letters: redraw A-Z a-z ' " first (redraw(); the dialogue font LETTERS_FONT only, its 11x11 cell)"""
    redrawn = redraw(f) if letters else set()
    if rotated:
        for ch, up in WIDE_ROT.items():
            g = f.cmap[ord(ch)]
            old = f.bitmap(g)
            ink = max(max(r) for r in old)
            f.set_bitmap(g, [[ink * v for v in r] for r in turn(up, f.cell_w, f.cell_h)])
    for code in range(0x20, 0x7F):
        g = f.cmap[code]
        left, gw, adv = f.width(g)
        if code in redrawn:
            continue
        if code == PAD:
            f.set_width(g, 0, 0, 0)
            f.set_bitmap(g, [[0] * f.cell_w for _ in range(f.cell_h)])
        elif code == 0x20:
            f.set_width(g, 0, 0, SPACE)
        elif rotated:
            # Font1010ROT90 stores each glyph turned: the ink runs down the bitmap rows (the reading/advance axis,
            # packed from row 0). CWDH left still shifts the glyph along the reading axis: ! ( 1 : ; I [ i | have
            # left 2 (the rest 1) and with advance = ink rows + 1 they fused into the next letter ("Santa-lke",
            # playtest 2026-12-14). Advance = left + ink rows, so every glyph ends 1 px before the next one's ink.
            rows = [i for i, r in enumerate(f.bitmap(g)) if any(r)]
            f.set_width(g, left, gw, (left + rows[-1] + 1) if rows else adv)
        elif code == HYPHEN and not rotated:
            # with 1 px each side "I-I" (stammers) drew as #.##.# and read "H": one more blank column before the bar
            f.set_bitmap(g, [[0] + list(r[:-1]) for r in f.bitmap(g)])
            f.set_width(g, 0, gw + 1, gw + 2)
        elif code == LOWER_J and gw == 4:
            # drop the blank column 1: the hook becomes "#.#" / ".#." and the stem sits 1 px closer to the letter before
            f.set_bitmap(g, [[r[0]] + list(r[2:]) + [0] for r in f.bitmap(g)])
            f.set_width(g, 0, gw - 1, gw)
        else:
            f.set_width(g, 0, gw, gw + 1)


def apply(rom, log=None):
    for path in FONTS:
        f = NFTR(rom.getFileByName(path))
        tighten(f, rotated="ROT90" in path, letters=path == LETTERS_FONT)
        rom.setFileByName(path, f.save())
    if log:
        log(f"font: tightened ASCII in {len(FONTS)} fonts")
