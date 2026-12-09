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
