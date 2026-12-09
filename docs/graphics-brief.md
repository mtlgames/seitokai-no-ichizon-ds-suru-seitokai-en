# Graphics brief - Seitokai no Ichizon: DS Suru Seitokai (NDS)

You redraw Japanese text drawn as graphics (banners, plates, menu sheets, credits) in English for a fan patch.
Work only on the groups named in your dispatch, one at a time in the order given, each one finished before the next.
Do all the drawing yourself; do not dispatch subagents. Read long files in parts (offset/limit): an output-trimming
plugin returns a stub instead of any whole-file read above ~4 KB.

## Read first
1. `docs/gfx_groups.md` - your group's rows: source files, what the text is, the label class and size limits.
2. The pilot `gfx/chapter_cards.tsv` and the generator `tools/gfx.py` (its docstring): images are edited in
   palette-index space; the English is drawn in RGB on the original colours, then every pixel of the clear rect is
   mapped to the nearest colour the original rect used, so the file keeps its palette and size. Copy that approach.
3. `glossary.md` (names and terms exactly as there) and `docs/fonts.md` (only fonts under `fonts/`).
4. `$SKILL/references/graphics.md` §Edit and re-import and §Lettering (`$SKILL` = `python tools/skill.py`).
5. Renders of every original: `work/gfx/<path with / -> __>.png` (`work/gfx/index.tsv`: mode, palette, size);
   `python -X utf8 tools/nitro_gfx.py one PATH OUT.png` re-renders one.

## You may write only
- `gfx/<group>.tsv` (columns `path jp en`, tab-separated; `|` in `en` forces a line break), `gfx/out/<group>/`, and
  `tools/gfx_<group>.py` with `STYLE` (same keys as `tools/gfx.py` STYLES; `pal` maps a file path to its NCLR path),
  and if the shared drawing can't do the job, `redraw(data, pal, row) -> (new file bytes, preview Image)` and
  `rects(row) -> [(x, y, w, h)..]` (every rect you change; the outside-diff check uses them). Use `gfx.decode` /
  `gfx.encode` for the pixels. Don't edit `tools/gfx.py`, the build, `glossary.md` or another group's files; don't run
  the build or an emulator, and don't commit. If you need a change to shared code, describe it in your report.

## Style
- One font, size and fill per label class (fonts/Nunito[wght].ttf, weight 700-900; pick per class and keep it).
- Full words, no abbreviations to fit; shrink the size within the class range or break lines first. If something
  still won't fit, report it with the shortest wording you'd accept.
- Match the original's colour, outline or glow and position; when text sits on artwork, rebuild the background
  under it (copy neighbouring rows/columns of the art) rather than clearing to a flat colour.
- Sprite sheets (`.NCBR` menus): the game cuts each label out by a fixed rectangle and may centre it by a width
  table in code. Keep each English label inside the rectangle the Japanese label occupied (same top-left), and
  report the label widths you used, so the main thread can check centring in game.

## Check every image, offline
- `python -X utf8 tools/gfx.py render --group <group>` writes `gfx/out/<group>/<file>.png` and `<file>.compare.png`
  (original | English); `python -X utf8 $SKILL/scripts/sheet.py <file>.compare.png --zoom 3 --out <scratch>.png`
  and read it: every letter readable, nothing of the Japanese left (dakuten and tails included:
  `$SKILL/scripts/rectcover.py JP.png x,y,w,h..` exits 0 on each rect).
- `python -X utf8 tools/gfx.py check --group <group>` exits 0 (no pixel changed outside the declared rects).
- `python -X utf8 -m pytest -q tests/test_gfx.py` passes.

## Report (your final message)
Per group: rows done, rows not done and why, new terms (`JP<TAB>EN`), shared-code changes you need.
