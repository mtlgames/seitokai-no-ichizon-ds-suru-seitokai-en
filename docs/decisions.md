# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

All of D1-D7 came pre-answered in the owner's one-shot run brief (2026-12-09).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-09 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's standing answer for these runs. |
| D2 | 2026-12-09 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist (Sentai Filmworks anime release "The Student Council's Discretion"), else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-09 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-09 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work (VWF, wider boxes) before shortening; abbreviate only as a flagged last resort. |
| D5 | 2026-12-09 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); leave the original Japanese logo only if it has no official English version. |
| D6 | 2026-12-09 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint, report at the end. |
| D7 | 2026-12-09 | Saves / savestates the user has | provide, none | None provided; build the debug tool as usual. |
| D8 | 2026-12-09 | Review agent for independent reviews without subagents | claude, codex, opencode | No nested workers under Orca: independent reviews run as a fresh read-only pass (`$SKILL/scripts/review_agent.py`, `claude:claude-opus-5-5:high`, or `codex exec` when available). |
| D9 | 2026-12-09 | Name plates (84 px; "Zenki Nakameguro" is 88 px, "Minatsu & Mafuyu" 85) | full names (needs a wider plate graphic), given names | Given names on every plate (controller's call under D6, pre-approved run): consistent, fits every plate with no engine work, the usual English VN convention; surnames stay in dialogue. 深夏＆真冬 = "Minatsu, Mafuyu". Revisit if the plate graphic is widened in phase 8. |
| D10 | 2026-12-09 | Translator agents under Orca (no nested workers, plugin agent types not loaded) | in-process subagents, headless sessions | Headless `claude -p` sessions (claude-opus-5-5, tools Read/Write/Edit/Bash, default permission mode: writes allowed only to `work/tl/*.out.tsv`, Bash only for `tools/batches.py`, `tools/` and `.claude/` denied; after security reviews flagged bypassPermissions and a writable checker), one per 4 batches, driven by `tools/tl_run.py`: the skill's "separate sessions given the same one-line dispatch". |
| D11 | 2026-12-09 | Book scene list 生徒会室1-7 ("Student Council Room 1" = 111 px, field 96 px, centred between the panel arrows) | widen the field (engine), "St. Council Room 1", "Council Room 1" | "Council Room 1" (68 px), controller's call under D4/D6 in the pre-approved run: dropping a word reads cleaner than "St." and the scene list needs no context. Glossary allows "council room" as a second form only where width forces it; reviewers hold dialogue to the full term. Revisit if phase 8 widens the Book value panel. |
| D12 | 2026-12-09 | What Mafuyu calls Minatsu (お姉ちゃん); the story pass found "my sister", "Sis", "Onee-chan" and "Big Sis" mixed | "Onee-chan" (D1 style), "Sis", "Big Sis" | "Big Sis", in address and in reference (controller's call, pre-approved run): the story reviewer's fix, reads naturally next to her third-person "Mafuyu", and "my sister" clashed with it. Roleplay quotes in Theme/001 (0594, 0606) keep "Onee-chan". A style note on Mafuyu's glossary row, not a term row, so lint does not force it on other speakers. |
| D13 | 2026-12-10 | Who says "Ufufu" (the phase-6 review saw Chizuru's laugh in 9 Mafuyu lines and 1 Meguru line) | Chizuru only; literal | "Ufufu" renders Chizuru's フフッ and anyone's literal うふふ (all of Mafuyu's "Ufufu" lines are うふふ in the JP, her fujoshi giggle, so they stay); other speakers' ふふ/ふふっ get their own laugh ("Hehehe"; Lilicia's haughty ふふふ "Fufufu"). Controller's call, pre-approved run. |
| D14 | 2026-12-10 | Which banner title slots get the English (6 slots: JP, EN, FR, DE, IT, ES; the firmware shows the console language's) | non-Japanese slots only, all six | All six (controller's call under D5/D6): a DS or emulator set to Japanese still shows the English title. |
