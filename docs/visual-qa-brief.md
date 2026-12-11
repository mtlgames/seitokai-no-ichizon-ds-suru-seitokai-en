# Visual-QA reviewer brief - Seitokai no Ichizon: DS Suru Seitokai (NDS)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents. Read long files in parts (offset/limit):
an output-trimming plugin returns a stub instead of any whole-file read above ~4 KB.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original ROM's sheets (`work/qa/tour_jp/`, same ids, when present) and `glossary.md`.

## What the sheets are
Dialogue-tour sheets (`work/qa/tour/<scene>/sheet*.png`): crops of the bottom-screen message box (name plate
included), one tile per line, shot 2 frames before the A press that pages on, so each line is fully typed. 40 tiles a
page, in script order. The message box holds 3 lines of up to 228 px; the name plate is 84 px and shows given names
only (D9).

## How to look
- Read each sheet whole first. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>.png` and read that
  (`$SKILL` = the path `python tools/skill.py` prints).
- When something looks wrong and the original's sheet exists, open it (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.

## Judge
An `issue` is any of:
- Japanese still visible in a text box or name plate;
- text overflowing the box, clipped by the frame, or running off screen; a 4th line;
- garbage tiles, wrong or missing glyphs, letters touching or overlapping, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line where a better break exists;
- an empty box where text belongs;
- a name that differs from `glossary.md`.
Don't judge the translation's wording (the story pass did that); report only what is wrong on screen.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade, a cursor caught mid-blink; the first tile of a scene may be a fade;
- Japanese in graphics that are still being redrawn (`docs/gfx_groups.md` rows marked todo): the メモ / アイコンタクト
  buttons, the week card (月 / 週), menu and status labels;
- a blank or black tile where the script runs an effect with no text;
- trial sheets (`work/qa/cover/trialnew`, full frames of the mini-games, one shot per line picked by
  `tools/trial_sheets.py`): a tile with no text or an empty band (the line was up between two shots), and the
  text band's place, which moves by pack (mid-screen, or rotated down the left edge); a translucent dark strip
  over the top ~25 px of both screens is an emulator artifact of parallel runs (docs/skill-gotchas.md): letters
  under it are dimmed, not cut (sideways text always starts at y=3), so judge the rest of the line;
  budgets: sideways band 2 lines, ending by y=188; sideways green box 3 lines (the page arrow sitting on line 3
  is the game's own: JP does it too); upright band 2 lines;
- anything identical in the original's sheet.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
