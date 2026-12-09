# Script opcodes used by the game's files (generated)

Generated from `tools/script.py` layouts, class names from `tools/opnames.py` (RTTI) and use counts from
`tools/script_emu.py --grammar` (all 240 files). 100 of the 204 opcodes occur; `tools/script.py` raises on the others.
Every layout is checked by `tests/test_script.py` against the game's own parse methods run in unicorn.
`Str` = u8 len + len bytes of Shift-JIS (the only text fields). Field meanings are not mapped; sizes are verified.

| op | class | fields | uses |
|---|---|---|---|
| 00 | Label | u8 | 5799 |
| 01 | Jump | u8 | 4129 |
| 02 | If | u8 u8 u8, condition tree | 202 |
| 03 | Msg | Msg: see below | 18305 |
| 04 | Wait | u32 | 135 |
| 05 | KeyWait | - | 18437 |
| 06 | MsgWait | - | 18490 |
| 07 | SetCharaActive | u8 u8 | 1228 |
| 08 | SetCharaAlpha | u8 u8 | 876 |
| 09 | SetCharaPosX | u8 u16 | 1397 |
| 0A | SetCharaPosY | u8 u16 | 647 |
| 0C | MoveCharaAlpha | u8 u8 u16 | 1255 |
| 0D | MoveCharaPosX | u8 u16 u16 | 439 |
| 0E | MoveCharaPosY | u8 u16 u16 | 198 |
| 13 | CharaAlphaWait | u8 | 1099 |
| 14 | CharaPosXWait | u8 | 217 |
| 15 | CharaPosYWait | u8 | 188 |
| 17 | SetMsgState | u8 | 706 |
| 18 | SetShake | u8 u16 | 371 |
| 19 | ShakeWait | - | 43 |
| 1B | FadeWait | - | 127 |
| 1C | SetCharaLv | u8 u8 | 37 |
| 1D | SetFlg | u16 u8 | 461 |
| 25 | IncFeelParam | u8 | 521 |
| 26 | DecFeelParam | u8 | 474 |
| 29 | ChangeScene | - | 23 |
| 2A | ChangeTrialMode | u8 | 23 |
| 2C | SetFadeIn | u16 | 40 |
| 2D | SetFadeOut | u16 | 31 |
| 2E | SetFlgRand | u16 u8 | 92 |
| 2F | Choice | u8 n; u8[n]; n x Str | 228 |
| 31 | RandJump | u8 n; u8[n] | 972 |
| 35 | AddFlg | u16 | 225 |
| 36 | FillClearFlg | u16 u16 | 192 |
| 39 | SetTrialEndFlg | - | 46 |
| 3A | SetDispAlpha | u8 u8 | 247 |
| 3B | SetDispRGB | u8 u8 u8 u8 | 192 |
| 3C | MoveDispAlpha | u8 u8 u16 | 264 |
| 3E | DispAlphaWait | u8 | 222 |
| 43 | ChangeEnding | u8 | 7 |
| 44 | PlayBgm | u8 u8 | 286 |
| 45 | StopBgm | - | 391 |
| 46 | BgmWait | - | 159 |
| 47 | SetBgmFadeTime | u32 u32 | 362 |
| 48 | PlaySe | u8 u8 u8 | 656 |
| 49 | PlayVoice | u8 u8 u16 u8 | 5568 |
| 4A | StopSeVoice | u8 | 2164 |
| 4B | SeVoiceWait | u8 | 521 |
| 4C | SetSeVoiceFadeTime | u8 u32 u32 | 10 |
| 4D | SetBgmVolume | u8 | 2 |
| 4E | MoveBgmVolume | u8 u16 | 85 |
| 4F | SetSeVoiceVolume | u8 u8 | 1 |
| 51 | ChangeSubBg | u16 | 10 |
| 5A | SetCharaLove | u8 u8 | 8 |
| 5B | AddCharaLove | u8 u8 | 374 |
| 5C | DecCharaLove | u8 u8 | 159 |
| 5D | ChangeMainBg | u16 | 542 |
| 5F | SetTalkEffectActive | u8 u8 u16 u8 | 20 |
| 67 | SetActiveCharaFadeOut | u16 | 461 |
| 69 | ChangeGameClear | - | 3 |
| 6A | PlayTrialRandVoice | - | 221 |
| 6E | SetActiveImageChange | u8 u8 u8 u8 | 5917 |
| 71 | Calculate | u8 u8 u8 n; n x {u8 u8 u16 u8 u16} | 221 |
| 72 | SetWhiteFadeOut | u16 | 58 |
| 73 | Switch | u8 u16 u8 n; n x {u8 u16 u8} | 59 |
| 7B | SetThemeSelect | - | 21 |
| 82 | SetTrialFace | u8 | 3124 |
| 84 | SetTrialGimmick | u8 u8 | 8 |
| 87 | SetAutoAction | u8 u16 | 23 |
| 91 | ChangeWeekScript | u16 | 38 |
| 93 | SetCharaShake | u8 u8 u16 u16 | 315 |
| 9C | ChangeRoomScript | u16 | 99 |
| 9D | ChangeThemeScript | u16 | 33 |
| A9 | MsgEx | Msg fields, then u8 | 187 |
| AA | WaitPass | u32 | 262 |
| AE | SetFadeSolo | u16 u8 u8 u8 | 1015 |
| B2 | SetBGMPause | u8 u16 u16 | 4 |
| B4 | SetMsgSilent | u8 | 16 |
| B6 | ChangeNextWeek | - | 50 |
| B7 | ChangeRoomTalk | - | 1 |
| B8 | SetEyeContact | u8 u8 n; n x {u8 u8 u8} | 43 |
| B9 | SetThemeState | u8 u8 | 13 |
| BA | SetEyeContactEnd | - | 149 |
| BB | SetEyeCatch | - | 34 |
| BC | SetEyeCatchEnd | - | 34 |
| BD | SetMemoActive | u8 | 1208 |
| BE | LoadLiteTouch | u8 | 8 |
| BF | SetCharaPriority | u8 u8 | 59 |
| C0 | AddEmblem | u8 u8 | 69 |
| C1 | SetPosition | u8 | 324 |
| C2 | ChangePocketBook | - | 35 |
| C3 | SetFullVoice | u8 | 124 |
| C4 | SetEcgPattern | u8 | 77 |
| C5 | ChangeNextWeekSave | - | 15 |
| C6 | ChangePocketBookUpdate | - | 3 |
| C7 | ClearMemo | - | 106 |
| C8 | ClearLog | - | 140 |
| C9 | SetCharaFaceHold | u8 u8 u8 | 37 |
| CA | SetCharaMouthHold | u8 u8 u8 | 445 |
| CB | SetSkipSpeedFix | u8 | 56 |
