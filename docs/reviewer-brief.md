# Translation reviewer brief - Seitokai no Ichizon: DS Suru Seitokai

You review one or more batches of a JP->English fan translation. Read-only: no edits, no git, no subagents.
Mechanical validity (ids, control codes, encodable characters, pixel width, line count, glossary terms present) is
already enforced by `tools/batches.py check` - judge translation quality. Return the report as your final message;
the controller saves it.

## Inputs (paths in your dispatch; read files over ~4 KB in parts with offset/limit, never trust a truncated stub)
- Pairs file: every translated entry as `>> id | speaker | JP` / `   EN`, in story order (neighbours are context).
  `[n]` is a line break in the box. Read ALL of it, in passes.
- `glossary.md` (rulings at the top), `docs/style-reference.md` (voices), `docs/synopsis.md` (who is who).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency: glossary names/terms exactly; how characters address each other (Key-kun, Aka-chan, Senpai,
  Sugisaki-kun, President/Prez) stable; honorifics kept per the rulings.
- Things players caught that reviewers missed: jokes/wordplay losing their punch; abbreviated names or terms;
  stock phrases that read awkwardly in English ("... GET!").
- Voice: each speaker against their row in the style reference. Kurimu's childish bossiness and whines, Chizuru's
  teasing calm (かしら/わよ), Minatsu's rough slang (だろ/じゃねーか), Mafuyu's polite "Mafuyu" self-reference,
  Magiru's barked commands, Lilicia's ojou-sama ですわ. A line normalised into neutral prose is Important.
- Naturalness: would an English reader stumble? Comedy timing: setups and punchlines in the right order.

## Report
### Issues
#### Critical (meaning reversed, wrong speaker, broken joke that makes the next line nonsense)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a voice flattened, joke dead)
#### Minor (style - deferred to one polish pass)
Never file a voice finding here, however small: a lost whine (よぅ, ぅ), Minatsu's slang, Mafuyu saying "I", a
laugh borrowed from another character, Lilicia's register slipping. Voice flattened = Important (the phase-6
review found 60 voice findings filed as Minor).
Each on one line: `id - JP gist - problem - suggested EN` (the suggested EN with `[n]` breaks, within the limits).
### Assessment
Approved | Needs fixes - one sentence why.
