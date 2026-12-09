# Skill gotchas

One line per gotcha: the skill reference it belongs in, then the fact.

- references/emulator-qa.md (DeSmuME): on qa-3, `L.on_read` read hooks miss nearly all CPU reads under the JIT (only 2 PCs logged for a whole script parse); with `--debugger` they fire. An `L.on_exec` on a function's first instruction (0x02049D3C, a stream Read) never fired even with `--debugger`, while a hook on an instruction inside the same function (0x02049D54) fired every call: hook after the prologue and read the caller's lr from the stack.
- references/emulator-qa.md (watch.lua): logging one line per PC hid that the reads came from MI_CpuCopy8 (memcpy); a per-PC lo/hi/count probe (this repo's `tools/lua/readrange.lua`) showed the whole-file copy at once. Worth shipping as a probe.
- SKILL.md Step 0 (Claude Code): adding the `hooks` block to `.claude/settings.json` mid-session took effect without a restart here; and `$HOME/...` in the hook command fails open on machines without the plugin, so point it at an in-repo copy (`$CLAUDE_PROJECT_DIR/.claude/hooks/guard_bash.py`).
- scripts/review_agent.py (claude): prints "Plugin translate-retro-game is enabled in project settings but isn't installed" on stderr in a repo whose settings enable the plugin; harmless, the review still runs.
- references/graphics.md (NDS): `.NCBR` with width/height 0xFFFF and the linear flag set are sprite banks whose OBJs store pixels row-major across the whole OBJ (not per 8x8 tile); render through the NCER cells with the 1D mapping unit `32 << ((mapping >> 20) & 3)` (this repo's `tools/nitro_gfx.py`).
