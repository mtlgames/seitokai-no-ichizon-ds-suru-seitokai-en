# Seitokai no Ichizon: DS Suru Seitokai English translation

Unofficial English fan translation of **Seitokai no Ichizon: DS Suru Seitokai** (生徒会の一存 ～DSする生徒会～;
Nintendo DS, Kadokawa Shoten, 2009), the DS game of "The Student Council's Discretion": the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story: weekly chapters, council room scenes, meeting topics, character scenes, trial events, endings | Translated |
| Menus, status screen, epithets, Harem Vision, save/load, options, gallery, proposals, name plates, system messages | Translated |
| Graphics with text: title screen, chapter cards, menus, buttons, location plates, banners, seals, signs | Redrawn in English |
| Staff credits | Redrawn in English |
| Voice acting; Kadokawa Shoten / Fujimi Shobo company logos | Left in Japanese |

Names follow the official English spellings (the anime's "The Student Council's Discretion": Ken Sugisaki, Kurimu
Sakurano, Chizuru Akaba, Minatsu Shiina, Mafuyu Shiina), with honorifics kept, and match the
[Lv. 2 Portable translation](https://github.com/mtlgames/seitokai-no-ichizon-lv-2-portable-en).

Known issues: see [Issues](../../issues). Tested in DeSmuME; untested on real DS hardware.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md` | Rulings with their reasons; current progress and open bugs. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/seitokai-no-ichizon-ds-suru-seitokai-en
cd seitokai-no-ichizon-ds-suru-seitokai-en
# copy your dump to: rom/Seitokai no Ichizon - DS Suru Seitokai (Japan).nds
#   (134,217,728 bytes, CRC32 FF360D06, MD5 fd9e0327ef659aacdaa069b569bd1c5a,
#    SHA-1 ffc5f6f3f4a991c0206bfce499209690d78754f7; No-Intro "Seitokai no Ichizon - DS Suru Seitokai (Japan)";
#    the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/seitokai_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Kadokawa Shoten's and is included only
so the translation can be checked against it. Seitokai no Ichizon: DS Suru Seitokai is (c) Kadokawa Shoten;
Seitokai no Ichizon (c) Sekina Aoi / Fujimi Shobo. This project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
