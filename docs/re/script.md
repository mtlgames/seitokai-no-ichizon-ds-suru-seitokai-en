# Script files (`_Data/Script/**.dat`): bytecode with inline Shift-JIS strings

214 files, ~1.1 MB, ~17,100 dialogue strings (op 0x03), ~411k Japanese characters. Uncompressed in NitroFS.

| Folder | Files | What |
|---|---|---|
| `Script/Other/Week/000-031.dat` | 32 | main story, one per week (000 = opening, 4月1週) |
| `Script/Other/Room/MMWW_NN.dat` | 95 | room/talk events per month+week, `_99` = closing |
| `Script/Other/Extra/00-22.dat` | 23 | tiny stubs (11/26 bytes, header `FF FF FF FF`) |
| `Script/Chara/NN/01_3_000.dat` | 40 | per-character scripts (Chara/00/00_0_000 is a debug entry "これはキャラスクリプト０番です") |
| `Script/Theme/NNN/000,001,099,900.dat` | 26 | "theme" (meeting topic) scripts |
| `Script/Trial/PackScriptNN.dat` | 23 | trial (mini-game) scripts |

## Container (verified: parser traced, below)

```
u32  script id      (stored at obj+0xB6C; >= 0x1000 is replaced by 0; FF FF FF FF in Extra stubs)
u8   ?              (obj+0xB74; 0 means 0x100: probably a variable/slot count)
u16  command count  (Week/000: 0x078A = 1930, matches the 1930 opcode reads logged)
command[count]:  u8 opcode, then opcode-specific fields
```

**How verified:** `tools/lua/streamlog.lua` (hook inside the memory-stream Read at 0x02049D54, `--debugger`) logged
every field read while Week/000 loaded (frame 1564 of the boot route in `docs/status.md`). The loader is
`0x0207B63C`: it reads the header, then loops `count` times: read opcode byte (lr 0x0207B6DC) → factory
`0x02079B14(op)` (a `switch` over 0x00-0xCB, 204 cases) allocates a command object → its vtable+0xC `parse` reads the
fields from the stream → the object is appended to a list. `tools/re_grammar.py LOG` turns such a log into per-opcode
field patterns.

**Consequence for insertion (verified by the above; confirm with the marker build in phase 5):** the file is parsed
into objects at load and the byte stream is discarded. Nothing addresses commands by byte offset, so a string can grow
or shrink freely as long as the command count and order stay the same. No pointer tables to fix. Jumps take ids
(`op 5D 10 27` = label/target 10000), not offsets (**guess** for the exact meaning, harmless either way).

## Text command: op 0x03 (verified: decoded known strings matching the screen, e.g. Week/000 @0x124
"会長がいつものように小さな胸を張って…" shown at frame 2100)

```
03  u8 speaker  u8 voice_lo  u8 voice_hi  u8 len  char[len]   (Shift-JIS, no terminator)
```
- speaker: 0 narration, 1 Ken, 2..10 main cast, up to 39 (`_Data/AdvTalk/CharaName.dat` holds the name plates' text).
- voice: `FF 00` = no voice (16,304 of 17,118 strings); other pairs look like bank/id into `Sound/Voice` (**guess**).
- len: u8, so 255 bytes max per string. Longest Japanese string: 112 bytes.

### Control codes inside strings: `1B xx` (two bytes)

| Code | Count | Meaning |
|---|---|---|
| `1B 01` | 16,238 | line break (verified: matches the on-screen breaks of Week/000 lines) |
| `1B 14` + `1B nn` | 39 | always followed by another `1B nn` (nn 04-10): **guess** text speed / pause length |
| `1B 03` ... `1B 02` | 3 | wraps a word (美**少女**): **guess** colour or emphasis on/off |
| `1B 15`, `1B 16` | 5 each | at line end; **guess** shake / effect |
| `1B 05..0E, 10` | few | only after `1B 14` (see above) |

Everything else in a string is 2-byte Shift-JIS or ASCII (fonts map 0x20-0x7E). No other control bytes found in the
17,118 strings (`tools/sjis_survey.py`, the op-03 scan in this file's history).

## Opcode names (verified: RTTI, `tools/opnames.py`; table in state.md)

All 204 factory cases map to a `CScriptXxx` class (21 share unnamed stubs). Field layouts are still phase 4.

## Other opcodes with strings (seen in Week/000; full list in phase 4)

- `op 2F` (choice): `u8 u8 u8 u8? len text ... len text` (Week/000 @0x87: "飛ばす", "飛ばさない" after the question
  "プロローグを飛ばしますか？"). Field reads logged: `1 1 1 1 6 1 10`.
- Field sizes for the opcodes seen in Week/000 are in `tools/re_grammar.py` output; the phase-4 extractor needs all 204.
  Plan: read each case of the factory at 0x02079B14 → class vtable → parse function, and confirm by re-parsing every
  file to its exact end with the command count matching (roundtrip test).
