# Save layout (64 KiB EEPROM; DeSmuME `.dsv` = the 65,536 bytes + a 122-byte DeSmuME footer)

Mapped by diffing game-written saves (`work/qa/mksave`, `mksave2`: slot 1 saved on the 4/2 map, then slot 2 with
character 1's level poked to 5). Editor: `save.py`; test: `tests/test_save.py` (the slow test loads an edited save in
the emulator and checks the values with `loadcheck.lua`).

| Offset | What | State |
|---|---|---|
| 0x0000-0x000B | header the game writes when it formats the save (first boot; `backup_init` scene) | seen |
| 0x9064 + 8*(slot-1) | u32 1 = slot in use (+4: another u32 1) | verified (slots 1, 2) |
| 0x917C.. stride 0x424 | per-save block (five `3F 7E 05` triplets = **guess** timestamps), ends with a u16 byte-sum (0x3CB) | seen, not edited |
| 0x98BC + 0xA30*(slot-1) | u32 1, u32 1 (slot header) | seen |
| **0x98CC + 0xA30*(slot-1)** | **play data P** (0x50C bytes) = RAM 0x020CA6A8 (G+0x4C28) | verified: month/week, level |
| P+0x12C+n | character n's level | verified (edit -> loads as 7) |
| P+0x464 / P+0x465 | month / week | verified (edit 10/3 -> load screen and RAM show 10/3) |
| P+0x50C | u32 checksum = byte sum of P[0:0x50C] | verified: a wrong sum hides the save (no つづきから) |

Title extras (碧陽美少女ファイル, 杉崎チャプター) come from the G+0x480C block (+0x2FB, +0x2FC), not from a slot:
`warp.lua` pokes them for `title_full`; where they sit in the EEPROM is not mapped yet.
