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
| [script.md](script.md), [opcodes.md](opcodes.md) | script bytecode container, trial packs, loader, text opcodes, control codes, every used opcode's field layout | verified: all 240 files parse/rebuild byte-exact and match the game's own parsers (tests/test_script.py) |
| [text-locations.md](text-locations.md) | every place text lives (scripts, data tables, arm9, banner) and their formats | verified: roundtrip + coverage tests (tests/test_extract.py) |
| [state.md](state.md) | game-state RAM (G = 0x020C5A80), script loader and path builder, proc (screen) ids, opcode names | verified by the warp tool (script ids checked on load) |
| [fonts.md](fonts.md) | NFTR fonts, ASCII coverage, widths | parsed; renderer behaviour is a phase-5 question |
| [graphics.md](graphics.md), [graphics_survey.tsv](graphics_survey.tsv) | graphics-text survey: all 882 graphics rendered and reviewed | static sweep done; marker tour pending |

Tools: `tools/nds_ls.py` (file list), `tools/nds_cat.py` (hex + SJIS dump of a file), `tools/sjis_survey.py`,
`tools/ram_findfiles.py` (which file sits where in a RAM dump), `tools/nitro_gfx.py`, `tools/gfx_sheets.py`,
`tools/gfx_survey_run.py`, `tools/re_grammar.py`, `tools/opnames.py [--procs]` (opcode / proc id -> class name),
`tools/script_emu.py` (runs the game's script parsers in unicorn: field reads per command, `--grammar`),
`tools/script.py FILE [--cmds]` (parse/list a script), `tools/datafiles.py`, `tools/extract.py`;
Lua probes in `tools/lua/` (`readrange.lua`, `copylog.lua`, `streamlog.lua`, `scriptlog.lua`: run with
`emu.py --debugger`, the JIT misses read and mid-function exec hooks; `statelog.lua` works under the JIT).
Debug tool: `tools/debug/` (warp.lua, scenes.tsv from make_scenes.py, warp_all.py, save.py + save_layout.md).
