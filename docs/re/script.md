# Script files (`_Data/Script/**.dat`): bytecode with inline Shift-JIS strings

240 files, ~1.1 MB, 19,187 strings (18,305 Msg lines, 187 MsgEx lines, 53 speaker-name overrides, 642 choice
options), ~411k Japanese characters. Uncompressed in NitroFS. Parser/writer: `tools/script.py`; ground truth:
`tools/script_emu.py` (the game's own parse methods run in unicorn).

| Folder | Files | What |
|---|---|---|
| `Script/Other/Week/000-031.dat` | 32 | main story, one per week (000 = opening, 4月1週) |
| `Script/Other/Room/MMWW_NN.dat` | 95 | room/talk events per month+week, `_99` = closing |
| `Script/Other/Extra/00-22.dat` | 23 | tiny stubs (11/26 bytes, header `FF FF FF FF`), no strings |
| `Script/Chara/NN/<lv>_<x>_<idx>.dat` | 41 | per-character scripts (Chara/00/00_0_000 is a debug entry "これはキャラスクリプト０番です") |
| `Script/Theme/NNN/000,001,099,900.dat` | 26 | "theme" (meeting topic) scripts |
| `Script/Trial/PackScriptNN.dat` | 23 | trial (mini-game) script packs, see below |

## Container (verified: every file parses to its exact end with the game's parsers, `tests/test_script.py`)

```
u32  script id      (stored at obj+0xB6C; >= 0x1000 is replaced by 0; FF FF FF FF in Extra stubs)
u8   slots          (obj+0xB74; 0 means 0x100: probably a variable/slot count, guess)
u16  command count
command[count]:  u8 opcode, then the opcode's fields (docs/re/opcodes.md)
```

Loader `0x0207B63C`: reads the header, then `count` times: opcode byte → factory `0x02079B14(obj, op)` (switch over
0x00-0xCB) allocates the command object → its vtable+0xC `parse` reads the fields through `0x0207B5EC(obj, dst, n)`
(memory-stream read `0x02049D3C`) → the object is appended to a list.

**Trial packs** (verified: all 23 split exactly, every script inside parses to its end):
`u16 count`, then count × `{u16 size, u16 index, script[size]}`. **The size field must be rewritten** when a script
grows (`script.build_file` does it). The index is the script id the trial asks for (0..n, not always contiguous).

**One file has bytes after its last command:** `Chara/10/01_0_000.dat` ends in `9C 00 00` (a 23rd command, op 9C,
outside the count of 22; the game never parses it). Kept as `Script.tail`.

**Insertion (verified by the loader above; confirm in-game with the marker build in phase 5):** the file is parsed
into objects at load and the byte stream is discarded. Nothing addresses commands by byte offset (jumps take label
ids: op 00 Label / 01 Jump with a u8), so strings can grow or shrink freely as long as the command count and order
stay the same. No pointer tables to fix; only the pack size fields.

## How the layouts were found (verified)

`tools/script_emu.py` maps the decompressed arm9 into unicorn, replaces only the stream read and the heap alloc with
Python, and for each command calls the factory and the class's parse method; every field read is logged with its size.
Some constructors touch game managers (null here): then a zeroed object with the class vtable (from
`tools/opnames.py`) is used, which the parse methods accept. Run over every file: 100 opcodes used, every file ends
exactly where its data ends (except the tail above). `tools/script.py` encodes the same layouts by hand (fixed sizes,
plus the 8 variable ones below, read from the disassembly), and `tests/test_script.py` checks that both put every
command boundary at the same offset in every file.

## Text commands (verified: decoded strings match the screen, e.g. Week/000 "会長がいつものように小さな胸を張って…" at frame 2100)

```
03 Msg     u8 speaker, u8 voice?, u8 has_name; [if has_name == 1: Str name]; Str text      (parse 0x0207D9CC)
A9 MsgEx   the Msg fields, then u8                                                          (parse 0x0207E120)
2F Choice  u8 n; u8[n]; n x Str option                                                       (parse 0x02076460)
Str        u8 len, char[len] (Shift-JIS, no terminator; 255 bytes max. Longest Japanese: 112)
```
- speaker: 0 = no name plate (narration; also most trial-pack lines, where the heroine speaks: guess), s >= 1 =
  `_Data/AdvTalk/CharaName.dat` record s-1 (verified on Week/000: 1 Ken, 2 Kurimu "メディアの違いを理解せよ！",
  3 Chizuru, 4 Minatsu). Records 12+ are group plates (みんな, 会長以外, 男子生徒１ ...).
- voice?: `FF` on almost every line (**guess**: voice id; voiced lines are rare).
- has_name = 1 (53 lines): a name-plate override string, e.g. `？？？` while the speaker is still unknown.
- The other 97 opcodes with fields have no strings (`docs/re/opcodes.md`); no Japanese sits in any non-string field
  (`test_no_japanese_outside_strings`).

### Control codes inside strings: `1B xx` (two bytes); codec `tools/script.py` decode/encode

| Code | Text form | Count | Meaning |
|---|---|---|---|
| `1B 01` | `[n]` | 16,427 | line break (verified: matches the on-screen breaks of Week/000 lines) |
| `1B 14` + `1B nn` | `[c:14][c:nn]` | 41 | one 4-byte code, nn its argument (01, 03-10; verified: the layout parser 0x02072668 copies the 4 bytes as one token, so `1B 14 1B 01` is not a line break: Room/0404_01:0095, Room/1002_00:0193). **Guess** text speed |
| `1B 03` ... `1B 02` | `[c:03]..[c:02]` | 3/2 | wraps a word (美**少女**): **guess** colour or emphasis on/off |
| `1B 15`, `1B 16` | `[c:15]`, `[c:16]` | 5 each | at line end; **guess** shake / effect |

Everything else is 2-byte Shift-JIS or ASCII (both fonts map 0x20-0x7E). A byte the codec cannot name would be
`[$XX]`; none occur. ASCII `[` would be written `[$5B]` (none occur).

## Variable-length opcodes without text (verified, disassembly + emulator)

```
02 If      u8 u8 u8, then a condition tree: u8 n; if n: u8 ops[n-1]; n x {u8 kind: 0 = subtree, 1 = leaf u8 u8 u16 u16 u8}
31         u8 n; u8[n]
71         u8 u8 u8 n; n x {u8 u8 u16 u8 u16}
73         u8 u16 u8 n; n x {u8 u16 u8}
B8         u8 u8 n; n x {u8 u8 u8}
```
