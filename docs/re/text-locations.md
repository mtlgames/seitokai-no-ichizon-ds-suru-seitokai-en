# Where the text is

Encoding everywhere: **Shift-JIS (cp932)**, 2-byte Japanese plus ASCII 0x20-0x7E (both fonts map ASCII, see
`fonts.md`). No compression on any text file. Found by `tools/sjis_survey.py` (every NitroFS file, arm9, overlay 0:
runs of >= 2-3 Shift-JIS characters) and confirmed by reading each hit; graphics/audio hits are noise and listed at
the end.

| Where | Size | Format | Notes |
|---|---|---|---|
Phase 4 (verified: every format below parses to its exact end and rebuilds byte-identically, `tests/test_extract.py`;
extracted by `tools/extract.py` into `script/`, 223 JSON files, 20,337 strings):

| Where | Strings | Format (`tools/datafiles.py`) | Notes |
|---|---|---|---|
| `_Data/Script/**.dat` (240 files) | 19,187 | bytecode, length-prefixed strings | `script.md` |
| `_Data/AdvTalk/CharaName.dat` | 39 | `u8 count`; count x `{u8 len, sjis, u8 params[8], u8 n, u8 members[n]}` | name plates; Msg speaker s = record s-1; records 12+ are groups (みんな, 会長以外, 男子生徒１) |
| `_Data/Book/book01_chara.bin` | 8 | `u32 count`; count x `{u16 id, u8 len, sjis}` | "book" (gallery) character list |
| `_Data/Book/book02_face.bin` | 202 | `u32 groups`; `u32 bytes[groups]`; per group (character): `u32 count` + records as above | expression names 制服：微笑 ... |
| `_Data/Book/book03_voice.bin` | 707 | same as book02 | voice-line titles (システム01, 会話25 ...) |
| `_Data/Book/book04_bgm.bin` | 20 | same as book01 | BGM titles |
| `_Data/Book/book05_bg.bin` | 47 | same as book01 | background names 生徒会室1, 廊下1 ... |
| `_Data/Proposal/proposal_str.bin` | 28 | `u32 groups`; `u32 bytes[groups]`; group: `u8 records`; record: `u8 lines`, lines x `{u8 len, sjis}` | 11 企画 (proposals): slogan record + Ken's aside record (2-line asides are 2 strings) |
| arm9 0x0B1CF8-0x0BEEC0 (decompressed arm9 file offsets = RAM - 0x02000000) | 98 | NUL-terminated sjis (0x0A = line break, `[n]`), each reached by exactly one pointer (the `ptrs` field) | save/load errors, unlock notices, 選択肢, fullwidth digits ０-９ and ．, 20 四字熟語 nicknames (12-byte slots, also drawn as graphics `Title_TEX_00_m`, `graphics.md`), 50 Kurimu mottos, `%d月` / `%d週` date formats, "New ☆ Game" (save-slot label, measured and drawn by 0x02091EF4) |
| Cartridge banner (ROM 0xBB200; `_Data/Banner/Student.bnr` is a byte-identical copy) | 1 | UTF-16LE, 6 language slots of 0x100 bytes at +0x240 | the same kana title in all six slots; the build writes the English into all six slots of both copies (D14) and recomputes the CRC16 at +2 (CRC-16/MODBUS over 0x20..0x840), `datafiles.banner_rebuild` |

Coverage (verified, `tests/test_extract.py`): no Japanese in any non-string script field; every NUL-terminated
Japanese string in arm9 0x0B1000-0x0BF000 is extracted, and no pointer outside that range reaches Japanese (one
function-pointer literal at 0x0204EF4C decodes as 限仙: code); overlay 0 has none; every other NitroFS file with a
kana run is graphics/font/audio (extension list in the test).

Not text (survey noise): `_Data/TalkChara/TalkCharaPack.spp` (7.6 MB portrait pack: graphics bytes that happen to
look like Shift-JIS), `Sound/**` (audio), `sound_data.sdat`, every `.NCBR/.NCGR/.NCLR`.

Single-character arm9 strings are taken by pointer like the rest (０-９, ．, ☆). Not covered by the static sweep:
strings built at run time from pieces (e.g. a date from `%d月` + `%d週`) and any text drawn from glyph codes held as
instruction immediates; the marker build (phase 5) and the phase-8 `textcover.py` run catch those.

## Free space

- NitroFS files can grow: ndspy rebuilds the FAT. The cartridge is 128 MiB (capacity code 10); the last file ends at
  ROM 0x06CCD040, leaving **19.2 MiB of 0xFF** at the end (verified: all bytes after the last FAT end are 0xFF).
- arm9 string slots are fixed. English that fits its slot is written in place; longer English (56 strings in
  2026-12: epithets, mottos, save-slot dates) goes into a second appended autoload block right after the VWF block
  at the main arena start, and the arena-lo literal (0x0200634C) is raised over both (`insert._relocate`). Every
  pointer the extractor found is repointed; the build fails if any other aligned word still points at the old
  string. The old Japanese stays, unreferenced. All arm9 writes go through `tools/arm9log.py`, and the build's ROM
  check runs `romdiff.py` on the decompressed main section with that write log (only the module params at
  `codeSettingsOffs`, 0xB88-0xB9F, may change unlogged: ndspy rewrites them), then `jp_left.py` over what the
  pointer slots reach (`script/keep_jp.txt` lists the glyph tables kept on purpose).
