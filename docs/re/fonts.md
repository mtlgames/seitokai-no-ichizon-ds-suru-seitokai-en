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

Parsed with the snippet in this file's commit (FINF/CGLP/CWDH/CMAP block walk); verified: glyph counts and CMAP ranges
add up to 7,111 for each font.
