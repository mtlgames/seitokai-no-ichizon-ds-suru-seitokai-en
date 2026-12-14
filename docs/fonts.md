# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| (none: the game's own NFTR fonts) | the ROM's `_Data/font/Font1212/1010/1010ROT90.NFTR` ASCII glyphs | the game's | as part of the patch diff, as any fan patch | dialogue and menus (VWF) | advances tightened (`tools/font.py`) |
| `tools/font_glyphs.py` | drawn for this patch (2026-12-14), in the style of the game's full-width Latin | the project's | yes | Font1212 (dialogue) A-Z a-z ' " (docs/decisions.md D16) | n/a |
| `fonts/Nunito[wght].ttf` + `fonts/OFL-Nunito.txt` | https://github.com/google/fonts/tree/main/ofl/nunito (variable font, fetched 2026-12-10) | OFL 1.1 | yes, as rendered pixels | graphics redraws (`tools/gfx.py`): chapter title cards (weight 900) | none |
