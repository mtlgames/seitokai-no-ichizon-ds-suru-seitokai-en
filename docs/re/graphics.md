# Graphics text survey (phase 1)

Scope per D5: translate all of it; keep the Japanese logo only where no official English one exists.

## How it was made

Static sweep of **every** Nitro graphic in the ROM: `tools/nitro_gfx.py sweep work/gfx` rendered all 882 RGCN files
(0 skipped) with their palettes: 45 as screens (NSCR), 158 as sprite banks (NCER cells), 607 row-major bitmaps
(`.NCBR`, linear flag), 72 tile sheets. `tools/gfx_sheets.py` packed them into 68 numbered pages and
`tools/gfx_survey_run.py` sent the pages in 8 chunks to independent read-only reviewers
(`review_agent.py claude:claude-opus-5-5:high`); every chunk reported `DONE` with its full render count (882 total).
Result, one row per render with Japanese: [`graphics_survey.tsv`](graphics_survey.tsv) (283 rows: path, text read,
kind). Formats are in the `nitro_gfx.py` docstring (verified: Menu.NCBR, Title_TEX_00_m, GameOver_00, Week_02 render
exactly as on screen, see the title/status screenshots in `work/qa/input-orig`).

Not rendered (recorded, not dropped): `_Data/TalkChara/TalkCharaPack.spp` (7.6 MB custom pack of the dialogue
bust-up portraits; art, check for lettering on the marker tour), `Trial/Image/**/*.mpu` + `.dat` (trial sprite
params beside their NCBR), and no 3D textures exist (no BTX0/NSBTX in the filesystem).

## Groups (283 renders)

| Group | Files | Text | Kind / plan |
|---|---|---|---|
| Title screen | `MainTitle/MainTitle_Obj_d.NCGR`, `MainTitle_Tex05_u.NCBR`, `MainTitle/bg_00-03.NCGR`, `Title03.NCGR`, `word_00.NCBR` | はじめから / つづきから / オプション / 碧陽美少女ファイル / 杉崎チャプター, logo 生徒会の一存 ～DSする生徒会～, 碧陽学園生徒会公認, 画面をタッチして下さい, © line | logo: official English title exists (anime "The Student Council's Discretion") → redraw |
| Leftovers from other games (same engine) | `MainTitle/bg_04-09.NCGR`, `MainTitle01_00/01.NCBR`, `MainTitleObject_00/01.NCBR`, `Title01.NCGR` | Strike Witches character cards, どき魔女ぷらす / どきどき魔女神判2 menus | **guess: unused**; confirm never shown (marker tour), then leave |
| Publisher logos | `Logo/LogoBG01/02.NCGR` | 角川書店, 富士見書房 | company logos: no official English, keep (D5) |
| Start menu / status (top screen) | `Compo/PocketBook/PocketBook_MainBG.NCGR`, `PocketBook_Info.NCGR`, `PocketBook_Pos_00-35`, `PocketBook_Emblem_00-19`, `Week/Week_01/02.NCBR` | ステータス, 生徒会 副会長 杉崎 鍵, 日付, 現在位置, 自称, 36 location names, 20 nickname emblems, 月 / 週 | menu labels, cards |
| Menus | `Menu/Menu.NCBR`, `BackUp/Backup_TEX_00/01*`, `BackUp/Backup_BG_00-07_s`, `Backup_OBJ_01_s`, `Option/Option_BG_00_m`, `Option_OBJ_00_m`, `AdvTalk/Interface_00_m`, `AdvMove/Image/AdvMove_Info_m/place_m`, `Memo/MemoOBJ.NCGR` | メニュー セーブ ロード 二つ名 オプション ハーレムビジョン, save/load prompts, option names and values, メモ / アイコンタクト / もどる, move-to-location list | buttons, labels |
| Nicknames (二つ名) | `Title/Title_TEX_00/01_m`, `Title_Contents_TEX_00-19_m`, `Title_BG_00_m` | 20 four-kanji titles with katakana readings and descriptions; これが俺の二つ名だ・・・！ はい いいえ | cards: heavy text; also arm9 string table (text-locations.md) |
| Gallery / book | `Book/Book_Bg`, `Book_Interface`, `Gallery/Gallery_Bg*`, `Gallery_Interface`, `Gallery_Thumbnail_43` | 碧陽美少女ファイル, キャラクター/フェイス/ボイス/サウンド/シーン, 脳内描写！ 妄想開始！, 杉崎チャプター, らくがき | labels |
| Chapter title cards | `EventMain/Event_00_370-610` (25) | 「始まる生徒会」 ... 「ゲーム化する生徒会」 (one per week) | title cards: warp to each in phase 8 |
| Harem Vision / eye contact | `EventMain/Event_00_390-481`, `Status/Status_BG_00_m`, `Status_Chara_00-11_m`, `AdvTalk/EyeContact_00` | ハーレムビジョン + heroine names, アイコンタクト, メモ | titles, cards |
| Hold-DS-sideways prompts | `EventMain/Event_00_011,021,031,491,501` | DSを縦にもってね! | banner |
| Event sub banners | `EventSub/Event_00_32-36.NCGR` | ☆くりむのおねがい☆ ... ☆善樹のおねがい☆ | banners |
| Trial (mini-game) | `Trial/TrialInterface/GameOver_00/01`, `TrialItem/*`, `Trial/Image/Fancy*/CharaFace*_05` (42) | GAME OVER リトライ タイトル, アイテム, 公認 seal stamps | buttons, stamp |
| Stamps | `EyeCatch/stamp.NCBR`, Trial seal faces | 私立碧陽学園生徒会 公認 | stamp: redraw as "Hekiyou Academy Student Council / Approved" |
| Staff roll | `StaffRoll/StaffImage_00_01-17.NCBR` | full credits | D3: English credits → redraw |
| Signs in background art | `NormalMain/Bg_*` (18), `EventMain/Event_00_040,110,111,140,180,220` | 碧陽学園 gate plate, 碧陽祭 banners, food stall prices, 執事喫茶, 富士見書房 | sign-in-art: lowest priority; translate the readable ones where it doesn't damage the art, list the rest |

## Still to do in the survey (later phases)

- Marker tour (phase 5): any Japanese that stays after every string is a marker is either in this table or new
  (add it). Check the `TalkCharaPack.spp` portraits and the leftover title files there.
- Warp to every chapter card, game over and the staff roll with the debug tool (phase 2/8).
