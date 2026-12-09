# Fonts (`_Data/font/*.NFTR`)

| File | Cell | Glyphs | Encoding | Notes |
|---|---|---|---|---|
| `Font1212.NFTR` | 11x11, 1 bpp, baseline 10, max width 12 | 7,111 | Shift-JIS (FINF enc 2) | **guess: dialogue font** (dialogue glyphs look ~12 px) |
| `Font1010.NFTR` | 9x9, 1 bpp, max width 10 | 7,111 | Shift-JIS | **guess: menus / small text** |
| `Font1010ROT90.NFTR` | 9x9, rotated (CGLP rot 2) | 7,111 | Shift-JIS | for the "hold the DS sideways" screens |

All three map **ASCII 0x20-0x7E** (CMAP type 0 block) and half-width katakana 0xA1-0xDF, and their CWDH holds
per-glyph advance widths (35-45 distinct width triples, e.g. (1,2,6) beside (1,2,12)): the ASCII glyphs are probably
proportional already. Whether the renderer honours CWDH advances (a free VWF) is the phase-5 engine spike: put an
English marker line through op 0x03 and shoot it.

Reader/writer: `tools/nftr.py` (`python -X utf8 tools/nftr.py _Data/font/Font1212.NFTR --ascii` lists every ASCII
glyph's CWDH and ink). Verified: glyph counts and CMAP ranges add up to 7,111 for each font. ASCII bitmaps are packed
(ink from column 0 of the 11x11 cell, at most 5 px wide); CWDH is (left, width, 6) for every ASCII glyph, e.g. `i`
(3,1,6), `l` (2,2,6), `M` (1,5,6), space (6,0,6).

## Engine spike (2026-12-09, phase 5; shots from `build.py --qa ... --out build/spike.nds` + warp `newgame`)

**Verified in game:**
- ASCII in a Msg line draws with the dialogue font at a fixed 6 px pitch (original CWDH): monospace half-width.
- **No auto-wrap.** A line longer than the box is clipped at the box's right edge (about 39 half-width chars at 6 px,
  text starting at x=18 on the bottom screen). Line breaks are only the stored `[n]` (1B 01).
- **Text is consumed in 2-byte units.** The Msg layout loop (`0x020727DC..0x02072854`, object `sl`) copies every
  character as 2 bytes into a per-line buffer (`sl+0x6E6 + line*0x38`, column `sl+0x917` += 2, read pos `sl+0x668`
  += 2); only 1B xx (`0x02072750`), 0D and 0A are checked, at the current position. So **an odd number of ASCII
  bytes before `[n]` hides the break** (the 1B lands mid-unit and is drawn/ignored; the rest runs on the same line).
  The English encoder must pad every run between control codes to an even byte count (a zero-width pad glyph, or
  a space). Each line buffer is 0x38 = 56 bytes: at most 28 units (= 56 ASCII chars) per line (**guess**: the
  terminator may take a unit).
- Control codes seen in the scanners (`0x02070CC8`, `0x02072200`): 1B 01 = new line (counted at `+0x458`/`+0x6A2`),
  1B 14, 1B 1E, 1B 1F set flags; 1B 15..17 place 12 px icon cells (table at `+0x464`, 42 x 0xC, drawn by
  `0x02072874` -> `0x02041870`).
- **CWDH advances are honoured, but not as NNS does.** With every ASCII glyph set to (0, width, width+1)
  (`tools/font.py`, `build.py --font-spike`): `il` pairs pack tight (5 px a pair), `MM` steps 6 px, but `ii`
  pairs step about 12 px, `ic`, ` t`, ` l` leave a 2-4 px gap after them, and `,` `.` drew at the **top** of the
  line instead of the baseline. So the drawing routine reads CWDH (or the bitmap's ink box) per 2-byte unit in a way
  not yet understood. Text drawing goes through `0x02047B90` (callers `0x020729D0`, `0x020729FC`).

**Font/VWF decision (open, next step):** proportional English is reachable (advances do change the layout), but needs
RE of `0x02047B90` and the per-unit glyph placement before the widths are trusted. Fallback that works today: the
original fixed 6 px pitch (39 chars a line, 3 lines a box) with even-padded runs.
