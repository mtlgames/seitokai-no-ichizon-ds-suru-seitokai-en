# Translator brief - Seitokai no Ichizon: DS Suru Seitokai (NDS, 2009)

You translate part of the Japanese script of "Seitokai no Ichizon: DS Suru Seitokai" (The Student Council's
Discretion DS) into English for a fan patch. A school comedy visual novel: five members of a student council chatter
about nothing, with fast tsukkomi jokes and meta humour; the player is Ken Sugisaki, the self-declared harem king.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Run every command from the repo root.

## Read first (files over ~4 KB: read with offset/limit in parts, never trust a truncated stub)
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md` if you need more).
3. `docs/synopsis.md` - who is who, the game's structure. Don't give a later development away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>group<TAB>limit<TAB>Japanese`. group is the text box (msg/msgex/trial_msg = dialogue window,
choice = choice button, book_* = gallery names, motto/dialog/... = menus); limit is the hard pixel budget per line and
the most lines. `[n]` in the Japanese is a line break; translate the whole box as one utterance and place your own
`[n]` breaks. Speaker blank in dialogue = narration (or, in Trial packs, the heroine on the table). "(choice)" = a
choice the player picks. Lines are in story order: use neighbours for context.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id exactly once, same order. Plain ASCII: straight quotes, `...`, `--`; no tabs inside
the English, no Japanese or fullwidth characters (except Ω, ♪, ☆ where the JP has them: Ω is drawn as a heart),
no `\uXXXX`. Line breaks are `[n]` only.

## Fit (the game has no auto-wrap)
- Each `[n]`-separated line must fit the pixel limit (dialogue: 228 px, about 40-44 characters) and the box has at
  most 3 lines. Break at natural phrase boundaries, roughly balanced; never leave a one-word last line if avoidable.
- Dry run before writing: `python -X utf8 tools/batches.py fit msg "First line[n]second line[n]third line"`.
- If a line can't fit in 3 lines without losing meaning, tighten the wording (not the meaning); if still impossible,
  keep the meaning and report `LONG: id`.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` and fix every reported id until it prints `<batch>: OK`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning. Don't add details the Japanese doesn't
  state; don't summarise or skip. Adapt wordplay so the joke still lands (no translator notes).
- Keep the speaker audible (see the voice table). A line any speaker could have said is a mistake: Kurimu whines and
  bosses, Chizuru purrs and teases, Minatsu brawls in slang, Mafuyu is polite and says "Mafuyu" for "I", Magiru-sensei
  barks, Lilicia "Ohohoho"s.
- Names and terms exactly as in the glossary. Honorifics kept (D1): -senpai, -sensei, -san, -kun, -chan stay as the
  JP has them; 会長 = "President" (Minatsu's cheeky 会長さん = "Prez"); 先輩 alone = "Senpai". Never abbreviate.
- Punctuation: 「」 -> "...", 『』 -> "...", …… -> `...`, ！？ -> `!?`, ～ -> stretched letters or `~`.
  Ken's inner voice （…） keeps parentheses; drop the full-width indent spaces.
- Control codes `[c:XX]` and `[$XX]`: copy every one exactly, in the same position relative to the text they wrap
  (a code at the start stays at the start).
- Choices: short, in Ken's voice where they are his words; they must fit one line (168 px).
- Gallery names (book_*): titles of tracks/scenes/voices: short, title case for titles.

## Consistency
Never edit `glossary.md`, other batches or anything under script/ or tools/. For a recurring name or term not in the
glossary, pick a form, use it consistently, and report it.

## Notes from earlier batches
Reviewer lessons from phase 6 (all 137 batches, story pass, follow-up review 2026-12-10):
- Mafuyu says "Mafuyu", not "I", and never switches inside one line; she doesn't call herself "she" either. She calls
  Minatsu "Big Sis" (D12).
- Keep the whines: Kurimu's よぅ/ぅ/もん stretch the word ("whaaat?", "discuuuss"), they don't vanish into neutral prose.
- Minatsu is shonen-hero blunt ("Hell no!", "Good grief..."), not a rural drawl (no "ain't", "bein'", "leavin'").
- Lilicia keeps her formal ojou-sama register; avoid casual contractions in her gloating.
- "Ufufu" is Chizuru's laugh (D13); give other speakers' ふふ their own laugh.
- Running gags and catchphrases keep one wording across files: check the glossary's "Decisions from earlier batches"
  and grep `script/` for the JP before you coin a form.
- Zenki calls Ken "Sugisaki-kun"; keep it where the JP uses the name.

## Report (reply with only this)
Files written and entry count per batch; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`,
`LONG: id - note`.
