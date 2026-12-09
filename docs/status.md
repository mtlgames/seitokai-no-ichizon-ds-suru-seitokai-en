# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool next (phase 1 recon done 2026-12-09). Last build: none yet (no build.py until phase 3).
- **Done:**
  - Step 0: DeSmuME QA fork `qa-3` in `tools/desmume/desmume-qa/`, guard hook (`.claude/hooks/guard_bash.py`, blocks the
    canary), pre-commit runs `tools/check.py` (a failing test blocked a commit), `rom.sha1`, AGENTS.md filled in.
    Original ROM boots with `--smoke`; scripted A presses reach the first dialogue (`tools/routes/boot.txt`); Lua log works.
  - Phase 1 recon: `docs/re/` (rom, script, text-locations, fonts, graphics + `graphics_survey.tsv`). Key facts: text is
    Shift-JIS in `_Data/Script/**.dat` bytecode, op 0x03 = `speaker, voice(2), len u8, sjis`; the loader parses the file
    into command objects, so strings can change length with no pointer fixes. Control codes `1B xx`. Fonts map ASCII.
    19 MiB free at the ROM end. Graphics survey: 882 renders reviewed, 283 with Japanese, grouped in graphics.md.
- **Next (phase 2, debug tool):** find the script/week/scene state in RAM (which script file loads: hook the loader at
  0x0207B63C, it gets the file; `tools/ram_findfiles.py` on a RAM dump), then a `tools/debug/warp.lua` that forces a
  given script file/week from a cold boot, plus `scenes.tsv` (every Week 000-031, rooms, chara, theme, trial, chapter
  cards, game over, staff roll, gallery, nickname screen, save/load, options). Then phase 3 identity build (ndspy, with
  the 0x1000 word + 0xFF padding fix) and phase 4 full opcode grammar (factory 0x02079B14, 204 cases).
- **Open bugs:** none.
- **Waiting on the user:** nothing (all one-time questions answered in the run brief, docs/decisions.md D1-D8).
  Non-blocking: the leftover Strike Witches / Doki Majo title files in `MainTitle/` look unused; plan is to leave them.
