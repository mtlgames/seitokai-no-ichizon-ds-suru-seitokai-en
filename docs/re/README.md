# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise. arm9 addresses are RAM addresses; the
decompressed arm9 (`ndspy` `loadArm9().save(compress=False)`, written to `work/re/arm9.bin`) has file offset = RAM -
0x02000000 for the static section.

| File | Covers | State |
|---|---|---|
| [rom.md](rom.md) | header, NitroFS layout, compression, free space, prior work | verified |
| [script.md](script.md) | script bytecode container, loader, text opcode 0x03, control codes | container + op 03 verified; full opcode table is phase 4 |
| [text-locations.md](text-locations.md) | every place text lives (scripts, data tables, arm9, banner) | verified by sweep; arm9 short strings partial |
| [state.md](state.md) | game-state RAM (G = 0x020C5A80), script loader and path builder, proc (screen) ids, opcode names | verified by the warp tool (script ids checked on load) |
| [fonts.md](fonts.md) | NFTR fonts, ASCII coverage, widths | parsed; renderer behaviour is a phase-5 question |
| [graphics.md](graphics.md), [graphics_survey.tsv](graphics_survey.tsv) | graphics-text survey: all 882 graphics rendered and reviewed | static sweep done; marker tour pending |

Tools: `tools/nds_ls.py` (file list), `tools/nds_cat.py` (hex + SJIS dump of a file), `tools/sjis_survey.py`,
`tools/ram_findfiles.py` (which file sits where in a RAM dump), `tools/nitro_gfx.py`, `tools/gfx_sheets.py`,
`tools/gfx_survey_run.py`, `tools/re_grammar.py`, `tools/opnames.py [--procs]` (opcode / proc id -> class name);
Lua probes in `tools/lua/` (`readrange.lua`, `copylog.lua`, `streamlog.lua`, `scriptlog.lua`: run with
`emu.py --debugger`, the JIT misses read and mid-function exec hooks; `statelog.lua` works under the JIT).
Debug tool: `tools/debug/` (warp.lua, scenes.tsv from make_scenes.py, warp_all.py, save.py + save_layout.md).
