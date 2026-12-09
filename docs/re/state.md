# Game state in RAM, procs, script loading (phase 2)

Everything here drives `tools/debug/warp.lua`. Addresses are arm9 RAM for the dump in `rom.sha1`.

## Global game struct G = 0x020C5A80 (verified: getters at 0x020210DC.., warp runs below)

`0x020210DC` returns G. Sub-blocks: G+0x0C (system data, getter 0x020210F4), G+0x480C (0x02021104),
**play data P = G+0x4C28** (0x02021118; what a save slot holds, **guess**), runtime fields from G+0x5000.

| Field | Getter / setter | Meaning | How verified |
|---|---|---|---|
| P+0x464 u8 | 0x02022224 / 0x02022210 | month (4 = April) | New Game writes 4; the week card shows what is poked here (7月4週, 12月3週) |
| P+0x465 u8 | 0x02022248 / 0x02022234 | week of month 1-4 (ChangeNextWeek: +1, at 5 -> month+1, week 1) | as above |
| P+0x12C+n u8 | 0x020215B4 (n < 100) | character n's level; first number in `Chara/NN/<lv>_<x>_<idx>.dat` | chara warps load the right file id |
| P+0x237 u8 | 0x02021A3C / 0x02021A50 | cleared by ChangeChapterTitle (op 42) | read only |
| G+0x5134 u8 | 0x02021170 / 0x02021158 | character for chara scripts (`Chara/NN/..`) | chara warps |
| G+0x5138 u32, G+0x513C u8 | 0x0202119C, 0x020211C8 | second number of the chara script name (G+0x513C when G+0x5138 = 0) | chara warps |
| G+0x514C u32 | 0x02021220 | when non-zero AdvTalk takes the script index elsewhere | 0 in every warp |
| G+0x5150 u32 | 0x0202124C / 0x02021234 | "load a script" flag: set by New Game / WeekStart, cleared by AdvTalk after the load | statelog f1379 -> f1556 |
| G+0x5154 u16 | 0x02021278 / 0x02021260 | script index to load (the `%03d` / `_%02d` of the file name) | warps |
| G+0x5160 u8 | 0x020219E0 | trial (mini-game) stage = `Trial/PackScriptNN`; ChangeTrialMode (op 2A) | trial warps show different heroines |
| G+0x518C u32 | 0x02021BD0 | zeroed by ChangeTrialMode | |
| G+0x5401 u8 | 0x02021E10 | ending id (ChangeEnding op 43, then proc 13 StaffRoll) | **guess** from the op |
| G+0x5422 u8 | 0x0202218C / 0x020221A0 | script type: 0 chara, 2 logue (no files), 3 week, 4 room, 5 theme, 6 extra | warps |
| G+0x5424 u32 | 0x020221B8 / 0x020221CC | room-talk flag (op B7 sets 1, then proc 4) | |
| G+0x5428 u8 | 0x020221E4 / 0x020221F8 | theme number (`Theme/%03d/`) | theme warps |
| G+0x5434 u16 | 0x02022334 | extra script number (`Other/Extra/%02d`) | |

Script path builder `0x0208E320(obj, buf, idx)` (only caller: loader 0x0207B54C at 0x0207B580): type 0
`Chara/%02d/%02d_%d_%03d` (G+0x5134, [obj], [obj+1], idx; obj = [0x02179ED0], filled by AdvTalk init from P+0x12C+chara
and G+0x513C), 3 `Other/Week/%03d`, 4 `Other/Room/%02d%02d_%02d` (month, week, idx), 2 `Other/Logue/%01d_%03d`,
5 `Theme/%03d/%03d` (G+0x5428, idx), 6 `Other/Extra/%02d` (G+0x5434). AdvTalk proc object +0x24C = the script object;
script object +0xB6C = the file's header id (warp.lua reads it to prove which file loaded).

## Procs (screens): `tools/opnames.py --procs`

Current proc id at 0x020CAF04, current proc object at [0x020CAF08]; writing an id to [proc object + 0x10] (idle value
0x80000000) switches screen at the end of the frame (0x020237D4 does the same in code; factory 0x020237DC).

| id | class | id | class |
|---|---|---|---|
| 0 | CProcBootSystemLoad | 0x0C | CProcSystemSave |
| 1 | CProcBackupInit | 0x0D | CProcStaffRoll |
| 2 | CProcLogo | 0x0E | CProcOption |
| 3 | CProcMainTitle | 0x0F | CProcTitle |
| 4 | CProcAdvTalk (script player) | 0x11 | CProcWeekStart (week card) |
| 5 | CProcAdvMapMove (map) | 0x12 | CProcStatus |
| 6 | CProcTrial | 0x13 | CProcGallery |
| 7 | CProcDataSave | 0x14 | CProcBook |
| 9 | CProcDataLoad | 0x15 | CProcDataSave_GameClear |
| 0x0A | CProcTitleDataLoad | 0x16 | CProcDataSave_WeekStart |
| 0x0B | CProcChapterTitle (its `_Data/ChapterTitle/` files do not exist: unused) | 8, 0x10 | none |

Boot order (statelog): 0 -> 2 (logos) -> 3 (title, f402) -> New Game: P month/week set, G+0x5150 = 1, proc 0x11
-> 0x11 looks up `_Data/Week/week_start_adv_data.bin` (u32 count, u32 record size 14, records `idx, ?, month, week,
...`: Week/000 on 4/1, 001 on 6/2, 005 on 7/4, 011 on 10/1, 017 on 11/2, 020 on 12/3) -> match: type 3, index, proc 4;
no match: proc 5 (map). Other week scripts are chained by ChangeWeekScript (op 91) from those; Week/031 and
Chara/98/00_3_000 are dispatchers (Switch on var 0x38 -> Week/028-030).

Unlock notices (phase 5 width gate): CProcSystemSave (0x0C) runs a state byte at [proc+0x680F] (jump table at
0x02033B94, 12 states). State 6 (set at 0x020336E0 when the backup call 0x02021A9C returns 3) calls 0x02034048,
which queues one CSecretOpenWindow notice per non-zero word at 0x020CAF0C (杉崎チャプターが追加されました, member fn
0x02033940) and 0x020CAF10 (碧陽美少女ファイルが追加されました, 0x020339B0); the window object is [proc+0x6804],
sized by 0x020342B0 (width 20.12 immediates 0xC2000 / 0xDA000), text set by 0x02034320. A plain switch to proc 12
goes on to the week card (proc 0x11) without notices: the `secret_open` scene (warp.lua `secret=N`) sets the flags
and forces state 6 on landing; the first notice then waits for A (docs/boxes/unlock.png).

Theme select (op 7B CScriptSetThemeSelect, handler 0x0202E10C, in 21 Room scripts): builds a 0x158-byte selector
(ctor 0x0208A43C) at [AdvTalk+0x1318], loads `Proposal/proposal_data.bin` (u32 36 weeks, u32 11; a byte per
proposal per week, week index from 0x02022224/48) and `proposal_str.bin` (0x0208A510), sets it up on the AdvTalk
layers (0x0208B418). The list (sel +0x100, count +0x104) holds proposal i when proposal_data.bin allows it this week
(week index = (month-4)*4 + week-1, byte 1 or 2) and its state byte **play +0x450+i** (getter 0x02022158, setter
0x02022170) is 1, and for i > 0 also proposal 0's byte is 2 (0 closed, 1 open, 2 done: guess for 2); the last
proposal (10, やっぱりやめる) is always added. A list of only that entry sets sel +0x154 = 1 and the selector closes in 3
frames (0x0208ABBC), which is what a plain warp to room_0402_05 showed. Warped in, the bottom screen also stays at
full black brightness (the map's fade-in is skipped). Scenes: `theme_select` (4/2, props=1) and `theme_select_all`
(Room/0603_00 on 6/3, proposals 1-10): warp.lua `props=` writes the state bytes, `select=N` mashes A until
[AdvTalk +0x1318] is non-zero and then holds both brightness registers at 0. Probe: `tools/lua/themelog.lua`.
Layout: slogan list (4 rows, scrolls) above a 2-line aside box, both on the bottom screen (docs/boxes.tsv).

## Script opcodes: `tools/opnames.py` (all 204 named from RTTI)

Factory 0x02079B14 case -> constructor -> vtable ([vtable-4] = type_info `{vtable, name*, base*}`) -> class name
(e.g. 03 Msg, 2F Choice, 91 ChangeWeekScript, 9C ChangeRoomScript, 9D ChangeThemeScript, B6 ChangeNextWeek). 21 cases
have no name (`?`), mostly shared stub classes. Field layouts of the 100 used opcodes: `opcodes.md`.
