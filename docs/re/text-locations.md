# Where the text is

Encoding everywhere: **Shift-JIS (cp932)**, 2-byte Japanese plus ASCII 0x20-0x7E (both fonts map ASCII, see
`fonts.md`). No compression on any text file. Found by `tools/sjis_survey.py` (every NitroFS file, arm9, overlay 0:
runs of >= 2-3 Shift-JIS characters) and confirmed by reading each hit; graphics/audio hits are noise and listed at
the end.

| Where | Size | Format | Notes |
|---|---|---|---|
| `_Data/Script/**.dat` (214 files) | ~17,100 strings, ~411k chars | bytecode, length-prefixed strings | `script.md` (verified) |
| `_Data/AdvTalk/CharaName.dat` | 38 names | records: `u8 ?, u8 ?/id, u8 len, sjis[len], u8[...]` (name + plate params) | name plates; **guess** at the non-text fields |
| `_Data/Book/book01_chara.bin` | 8 names | `u32 count`, then `u16 id, u8 len, sjis[len]` | "book" (gallery) character list |
| `_Data/Book/book02_face.bin` | 202 | `u32 count`, `u32[count]` (per-character counts?), then `u16 id, u8 len, sjis` | expression names 制服：微笑 ... |
| `_Data/Book/book03_voice.bin` | 338 | same family | voice-line titles |
| `_Data/Book/book04_bgm.bin` | 18 | same family | BGM titles |
| `_Data/Book/book05_bg.bin` | 27 | `u32 count`, then `u16 id, u8 len, sjis` | background names 生徒会室1, 廊下1 ... |
| `_Data/Proposal/proposal_str.bin` | 28 | `u32 count (11)`, `u32 sizes[11]`, then `u8 ?, u8 ?, u8 len, sjis` groups | 企画 (proposal) slogans + Ken's asides |
| arm9 0x0B1CF8-0x0B2520, 0x0BD440, 0x0BED70-0x0BEE80 (file offsets in decompressed arm9 = RAM - 0x02000000) | ~25 | NUL-terminated sjis, pointed to from code | save/load errors, unlock notices (杉崎チャプターが追加されました) |
| arm9 0x0BDCF0-0x0BDDE0 | 20 x 12 bytes | fixed 12-byte slots, NUL-padded | 四字熟語 nicknames (自称 field: 名無権兵, 一方通行 ...): 8 bytes of text each. Also drawn as graphics (`Title_TEX_00_m`), see `graphics.md` |
| arm9 0x0BDDFC-0x0BE800 | 50 | NUL-terminated, 4-aligned | Kurimu's mottos (今日の名言?) |
| arm9 0x0BABA4 | 1 | | 選択肢 (debug?) |
| Cartridge banner (ROM 0xBB200, also `_Data/Banner/Student.bnr`) | 1 x 6 slots | UTF-16LE, 0x100 bytes per language | "せいとかいのいちぞん / DSするせいとかい / かどかわしょてん" in all six language slots; translate the English slot at least |

Not text (survey noise): `_Data/TalkChara/TalkCharaPack.spp` (7.6 MB portrait pack: graphics bytes that happen to
look like Shift-JIS), `Sound/**` (audio), `sound_data.sdat`, every `.NCBR/.NCGR/.NCLR`.

Short arm9 strings (1-2 characters, e.g. single-kanji labels) and strings built at run time are not fully listed yet:
the phase-4 extractor must take arm9 strings by pointer (xref every NUL-terminated sjis run in 0x0B0000-0x0C0000 and
in overlay 0) and the phase-8 `textcover.py` run will catch what is left.

## Free space

- NitroFS files can grow: ndspy rebuilds the FAT. The cartridge is 128 MiB (capacity code 10); the last file ends at
  ROM 0x06CCD040, leaving **19.2 MiB of 0xFF** at the end (verified: all bytes after the last FAT end are 0xFF).
- arm9 string slots are fixed: longer English needs relocation (a new string in free RAM/an appended autoload block,
  `platform-nds.md`) or a pointer repoint. Decide in phase 5.
