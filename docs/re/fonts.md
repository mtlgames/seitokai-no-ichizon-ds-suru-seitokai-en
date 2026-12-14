# Fonts (`_Data/font/*.NFTR`)

| File | Cell | Glyphs | Encoding | Notes |
|---|---|---|---|---|
| `Font1212.NFTR` | 11x11, 1 bpp, baseline 10, max width 12 | 7,111 | Shift-JIS (FINF enc 2) | **guess: dialogue font** (dialogue glyphs look ~12 px) |
| `Font1010.NFTR` | 9x9, 1 bpp, max width 10 | 7,111 | Shift-JIS | **unused** (2026-12-14): arm9/overlays name only Font1212 and Font1010ROT90; a build with its letters filled solid looked the same in room and map scenes |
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

## VWF (verified in game 2026-12-09, `tools/vwf.py`, torture line shot `work/qa/spike5/zoom.png`)

Why the spike looked odd: text drawing itself is plain NNS (`0x0206DFC8` DrawText: SJIS reader `0x0206E438`,
x += CWDH advance + hSpace 0 per character; `0x0206DA4C` DrawChar returns the advance). But the typewriter draws only
the **new units** each frame (a pending line buffer, `Msg+0x6E6 + line*0x38`, cleared by the flush `0x0207254C`) at
x = x0 + column*12, column = `Msg+0x918` (copied from the running column `+0x91C` at the flush; `+0x920` is the
cursor column, `+0x91E/+0x922` the line). So each 2-byte unit started on a 12 px grid. Traced with
`tools/lua/drawlog.lua` (DrawText x, string per call).

Fix (`tools/vwf.py`): the layout step's `column += 1` (`0x02072820/24`) becomes `column += width(unit)` in pixels
(hook: 2-byte SJIS = 12, or 10 in rotated mode `Msg+0x6A4 != 0`; two single bytes = sum of a 256-byte advance table
built from the shipped font), icons add 12, and the `*12` / `*10` multipliers at `0x02072B14`, `0x02072A8C`
(rotated) and `0x02072FB8` (wait cursor) become `*1`. Hook + tables (640 bytes) sit in a new arm9 autoload block
at `0x0217BDC0` (main arena start = overlay 0 end); the arena-lo literal `0x0200634C` is raised past it.
Font (`tools/font.py`): ASCII CWDH = (0, ink width, ink width + 1), space advance 3, "`" = blank zero-width pad.
Encoder (`insert.even`): control codes and 2-byte characters start on even offsets, strings end on one. Applied to
every string the build writes, arm9 strings included (2026-12-10): the "`" pad is a zero-width blank in all three
fonts, so it costs nothing where a string is drawn whole. The arm9 dialog strings (backup init, save/load errors) are
**not** drawn by NNS DrawText (`drawlog.lua` logs no call while "Initializing backup memory..." is on screen, warp
`backup_init`); the padded English draws cleanly there (`work/qa/p7r/bi_zoom.png`). The error dialogs share that
box; no scene forces them yet.

**Letters redrawn (2026-12-14, D16).** Font1212's A-Z a-z ' " are now hand-drawn (`tools/font_glyphs.py`, applied
by `font.tighten(letters=True)`): the original half-width shapes had doubled stems and an acute apostrophe. Same
rows (caps 0-9, x-height 3-9, descenders to 10), mostly 5 px; M W m w 7 px (advance 8), so the ruler skips M.
Verified in game (`work/qa/font_eval/warp2/zoom.png`).

Result: proportional English with correct punctuation; "The quick brown fox, jumps over the lazy dog." (45 chars)
fits one line. Limits: per-line buffer 0x38 bytes (keep lines <= 54 bytes, **guess** for the terminator), the
pixel width of the box (measured in the width gate, `docs/boxes.tsv`). Names, choices and other whole strings are
drawn by DrawText in one call, so they are proportional without the hook.

**Centring by byte count (fixed 2026-12-10, phase 8, `tools/vwf.py` PATCHES).** The game centres some strings itself
at `centre - strlen * 12 / 4` (6 px a byte, right for full-width SJIS), which puts proportional English left of
centre. Each site now calls the `slotw` hook (2 * pixel width) in place of strlen, with the multiplier 1: name plate
(0x0207CE64/44), save-slot card epithet + new-game label (0x02091EF8, 0x02092040), unlock notices (CSecretOpenWindow
text setter 0x0203433C stores the length at +0x6C, read at 0x0203462C), book list entries (0x0209ACD8: x = 0xB6 -
len*3; found by walking callers up from NNS DrawChar with `tools/lua/callers.lua`). Sweep of arm9 + overlay 0 for
strlen (0x02014EDC, 0x02011274) followed by `* 12`: the only other site is the load-screen ticker's scroll length
(0x02091148, harmless). NNS's own centring (DrawTextRect flag 0x400) measures with CWDH, so it is right as is.

## Rotated (hold-the-DS-sideways) text: FIXED 2026-12-10 (session g)

Cause: `font.tighten` gave Font1010ROT90 the upright rule (advance = CWDH width + 1), but this font stores glyphs
turned (ink down the rows = the reading axis, CWDH width = the 9 px cross axis), so English drew at 8-10 px a letter.
The VWF hook already uses the rotated font's own advance table and the rotated typewriter honours it; NNS draws
both bytes of a unit along the reading axis. Fix (`tools/font.py`): rotated advance = ink rows + 1 (space 3), left
and width kept; M/W/m/w redrawn 5 px wide (`WIDE_ROT`, `turn()` checked against 6 original glyphs), since the 4 px
originals read as H/n. Seen in game: torture line in PackScript05#700:0000 on room_0404_01
(`work/rot/tour2/room_0404_01/t0079*.png`, rotate 90): proportional, spaces kept, M/W/m/w distinct. Test:
`tests/test_insert.py::test_rotated_font_advances_along_rows`. Lint measures these lines with Font1212, which is wider
than ROT90 for every letter, so lint is conservative there. Box: ~184 px from line start to the box edge.
**Corrected 2026-12-14 (RC1 playtest):** CWDH left is *not* only cross-axis: it also shifts the glyph along the
reading axis. ! ( 1 : ; I [ i | have left 2 (every other ASCII glyph 1), so with advance = ink rows + 1 they touched
the next letter ("Santa-lke", "Kur" + "im" fused, `work/qa/playtest/map_1201/0050.png`). Advance is now
left + ink rows (unchanged for left 1; i goes 2 -> 3); 6 trial_rot lines refitted to the 186 px band.

### Findings before the fix

**Corrected 2026-12-11 (session t):** the rule below was wrong. The trial cover runs' ROT keys show that rotation is
per pack: every line of PackScript01, 03, 05, 10, 13, 17, 19, 20, 21, 22 draws rotated (unit #700 in a green box down
the bottom screen's left edge, the other units in a purple band down the top screen's left edge), and no line of
the other 13 packs does (#700 there is the upright green window, the rest a purple band across the top screen).
`tools/groups.py` ROT_PACKS / trial_group; budgets in docs/boxes.tsv (trial_rot 186 px x 2, trial_green 176 x 3,
trial_band 228 x 2, trial_msg 228 x 3), lint measures rotated groups with the shipped ROT90 advances (`font=rot`).
Old finding: every Trial pack's unit **#700** (23 packs) and PackScript19 **#995** draw rotated (`Msg+0x6A4 != 0`,
Font1010ROT90). Found at runtime: `tools/lua/textlog.lua` now logs `ROT <key>` when the current message lays out in
rotated mode (hook at the layout step 0x02072820, sl = Msg). Checked on room_0404_01, room_0501_00, theme_008_000
(`work/qa/rot_test/`): every ROT line is a #700 line (plus 19#995), every #700 line shown is ROT. #995 in the other
packs was not reached; check the full re-tour's ROT keys against this rule.
Lines run down the bottom screen, ~184 px from the line start to the screen edge; JP lines there are <= 18 cells
(180 px). Zoom `work/qa/tour_check/room_0404_01/t008075.png` (rotate 90): English draws on a near-fixed ~8 px
pitch ("More importantly, Key-k" = 23 chars to the edge; narrow letters don't pack), most word spaces vanish, and
M/W/m/w are clipped ("Hore", "sone", "Hould"). So the VWF hook's rotated path (`namew_rot` is only the plate) and
the ROT90 font's ASCII CWDH after `font.tighten` (it tightens the rotated font with the same (0, w, w+1) rule;
for a 90-degree glyph the CWDH width is probably the wrong axis) don't match how the rotated typewriter draws.
Next: torture line in a #700 unit (`build.py --qa "Trial/PackScript05#700:0000=MMMM iiii WWWW ...."`, warp
room_0404_01), dump the ROT90 ASCII glyphs + CWDH before/after tighten, and trace the rotated draw (0x02072A8C,
y = y0 + column) with `tools/lua/drawlog.lua`. Until fixed, the 23 #700 units (+19#995) are unreadable.
Font1010ROT90 ASCII (original, 9x9 cells): CWDH is (left, 9 or 7, **5**) for every glyph, e.g. M (1,9,5), i (2,9,5),
o (1,7,5), space (5,0,5); the ink runs along the **rows** (M = rows 0-3, o = rows 0-3), i.e. the advance axis is the
bitmap's vertical, and CWDH width is the 9 px cross axis. So the original rotated ASCII is a fixed 5 px pitch, and
`font.tighten` (advance = CWDH width + 1 = 10) is wrong for this font. Fix direction: for ROT90, advance = ink
rows + 1 (space 3), and the VWF hook's rotated path needs a rotated advance table (it uses the 1212 table now).
The screen shows bigger letters at ~8 px than these 4-row glyphs, so confirm which font the rotated typewriter
really draws with (drawlog) before changing anything.
