# Graphics redraw groups (phase 8)

Rows come from `docs/re/graphics_survey.tsv` (static sweep, 283 renders; num = survey row). Groups share no source
file. Status: **done** = in `gfx/<group>.tsv`, built and seen in game; **todo**; **keep** = stays Japanese (D5).
Survey corrections: row 179's card is `Event_00_540` (not 541: 541 is a blank panel); rows 145-160 (`Event_00_390`
.. `481` as アイコンタクト / ハーレムビジョン / heroine names) are mis-pathed renders of other files: re-check with
`tools/nitro_gfx.py one` before drawing the Harem Vision group.

| Group | Files | Text | Class / notes | Status |
|---|---|---|---|---|
| chapter_cards (pilot) | `EventMain/Event_00_370..610` (3x0, 540) | 25 week titles 「〜する生徒会」 | 8bpp linear 128x256, vertical (rotate 90), pink fill, light outline | **done** 2026-12-10 (seen in game: week_000 card) |
| week_card | `Week/Week_01.NCBR`, `Week_02.NCBR` | 生徒会の一存 banner, 月 / 週 digits card ("4月1週") | cells; the date is composed from digit sprites: keep the digits, redraw 月/週 as "Mo."/"Wk." or a layout that reads "April, Week 1" (check the cell layout first) | **done** 2026-12-10 (banner "The Student Council's Discretion"; card reads "4 Month 1 Week", seen in game `work/qa/gfx_wk1050`; polish: "Month 4, Week 1" needs a cell-layout change) |
| menu | `Menu/Menu.NCBR` | メニュー セーブ ロード 二つ名 オプション ハーレムビジョン (normal + highlighted rows) | 4bpp linear 256x256, 4 palettes by 64x64 block; labels shown centred on screen (width table in code?) | **done** 2026-12-10 (cut by `Menu.dat` rects; each label centred in its rect; seen in game centred: `work/qa/gfx_menu`) |
| status | `Compo/PocketBook/PocketBook_MainBG.NCGR`, `PocketBook_Info.NCGR` | ステータス 生徒会 副会長 杉崎 鍵 日付 現在位置 自称; 新たなる二つ名を手に入れた / 新しい議題を入手しました | screen labels, banner | **done** 2026-12-10 (seen in game, `work/qa/gfx_menu`) |
| locations | `Compo/PocketBook/PocketBook_Pos_00..35`, `AdvMove/Image/AdvMove_place_m` | 36 location names | small plates; glossary place names | **done** 2026-12-10 (status "On the Move" / "Student Council Room" and map plate seen in game) |
| emblems | `Compo/PocketBook/PocketBook_Emblem_00..19` | 20 four-kanji nicknames (small) | same English as the arm9 epithet strings (script/arm9 json) | **done** 2026-12-10 (John Doe seen on the status screen) |
| nicknames | `Title/Title_TEX_00_m`, `Title_TEX_01_m`, `Title_Contents_TEX_00..19_m`, `Title_BG_00_m` | 20 nickname cards (title, katakana reading, description), これが俺の二つ名だ・・・！ はい いいえ, 二つ名 | cards: heavy text; reuse the arm9 epithet English | **done** 2026-12-10 (Epithets list seen in game, `work/qa/gfx_menu_nickname`; open cards not yet seen) |
| backup | `BackUp/Backup_TEX_00_m`, `Backup_TEX_01_m.NCBR/.NCGR`, `Backup_BG_00..07_s`, `Backup_OBJ_01_s` | セーブ / ロード, save/load prompts, 公認 seal, logo | buttons, prompts (two twins: NCBR + NCGR) | **done** 2026-12-10 (module reviewed per D15; "Save" tab seen in game, menu_save) |
| options | `Option/Option_BG_00_m`, `Option_OBJ_00_m` | option names, 右手 左手 既読 未読 通常 分割 | buttons | **done** 2026-12-10 (seen in game, `work/qa/gfx_opt`; the third Daydream View option "LL" is Latin in the original, kept) |
| talk_ui | `AdvTalk/Interface_00_m`, `AdvTalk/EyeContact_00`, `AdvMove/Image/AdvMove_Info_m`, `Memo/MemoOBJ.NCGR` | メモ アイコンタクト もどる, heroine names, 生徒会室へ行く, memo save prompts | buttons | **done** 2026-12-10 (reviewed per D15; map plates "Hallway" / "Satori Magiru" seen, map_0402) |
| harem | `Status/Status_BG_00_m`, `Status_Chara_00..11_m`, Harem Vision event files (re-check paths) | ハーレムビジョン, heroine names | titles | **done** 2026-12-10 (reviewed per D15; "Harem Vision" + "Kurimu Sakurano" seen, menu_harem) |
| title | `MainTitle/MainTitle_Obj_d.NCGR`, `MainTitle_Tex05_u.NCBR`, `bg_00..03.NCGR`, `Title03.NCGR`, `word_00.NCBR` | menu items, logo 生徒会の一存 ～DSする生徒会～, 碧陽学園生徒会公認, 画面をタッチして下さい | logo: "The Student Council's Discretion" (official anime title) | **done** 2026-12-10 (reviewed per D15; logo, New Game / Options, copyright seen, warp title) |
| book_gallery | `Book/Book_Bg`, `Book_Interface`, `Gallery/Gallery_Bg`, `Gallery_Bg0`, `Gallery_Interface`, `Gallery_Thumbnail_43` | 碧陽美少女ファイル, tabs, 脳内描写！ 妄想開始！ 杉崎チャプター スライドでスクロール, らくがき | labels | **partial** 2026-12-10 (reviewed per D15; seen: "Hekiyou Beauty File", "Character" tab, "Sugisaki Chapter"; still JP on warp book: the フェイス ボイス サウンド シーン tabs (the unselected-tab art?) and 脳内描写！ top left) |
| sideways | `EventMain/Event_00_011,021,031,491,501` | DSを縦にもってね! | banner | **done** 2026-12-10 (offline checks only; not yet seen in game) |
| event_sub | `EventSub/Event_00_32..36.NCGR` | ☆くりむのおねがい☆ .. ☆善樹のおねがい☆ | banners | **done** 2026-12-10 (offline checks only; not yet seen in game) |
| trial | `Trial/TrialInterface/GameOver_00/01`, `TrialItem/*` | GAME OVER リトライ タイトル, アイテム | buttons | **done** 2026-12-10 (reviewed per D15; offline checks only: game over not reached by warp yet) |
| stamps | `EyeCatch/stamp.NCBR`, `Trial/Image/Fancy*/CharaFace*_05` (42) | 私立碧陽学園生徒会 公認 seal | stamp: "Hekiyou Academy Student Council / Approved" | **done** 2026-12-10 (reviewed per D15; offline checks only, not seen in game yet) |
| credits | `StaffRoll/StaffImage_00_01..17.NCBR` | full credits | D3 English | **done** 2026-12-10 (reviewed per D15; first page seen, warp staffroll; other pages not yet) |
| signs | `NormalMain/Bg_*` (18), `EventMain/Event_00_040,110,111,140,180,220` | gate plate, festival banners, stall prices | lowest priority; readable ones only | todo |
| leftovers | `MainTitle/bg_04..09`, `MainTitle01_00/01`, `MainTitleObject_00/01`, `Title01` | Strike Witches / Doki Majo files | unused (never seen in any warp): keep | keep |
| publisher logos | `Logo/LogoBG01/02.NCGR` | 角川書店, 富士見書房 | company logos (D5) | keep |
