# Glossary - Seitokai no Ichizon: DS Suru Seitokai

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`tools/batches.py check` enforces the tables: when a JP term is in a line, one of its EN forms (separated by `/`) must
be in the English; spellings in the Avoid column fail. Terms match whole kanji/kana runs only.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Kurimu-senpai, Magiru-sensei). Name order: Western (Ken Sugisaki).
- Romanisation source: official English names (Sentai Filmworks anime, "The Student Council's Discretion"), else an
  earlier fan patch (none exists), else Hepburn without macrons.
- Credits: English.
- Register / flavour: light JP flavour (senpai, sensei, -san, -kun, -chan stay; bento, yukata stay). Casual, quick,
  modern English comedy; meta jokes about games, anime, light novels and the fourth wall stay meta.
- Sound effects and laughs: romanised-English interjections ("Hehe", "Ufufu" for Chizuru's フフッ, "Ugh", "Whoa").
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening (D4).
- Name plates (CharaName, 84 px): given names only, as English VNs do (D9); full names appear in dialogue.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> "..." (titles of works: "..." too), ・・・/…… -> `...`, ！？ -> `!?`,
  ～ (stretched vowel) -> repeat the letter or `~` (ASCII tilde is in the font), ー (long dash in shouts) -> `--` or
  stretched letters. No full-width characters except Ω (drawn as a heart), ♪ and ☆, kept where the JP has them.
- Thoughts: the JP marks Ken's inner voice with （ ） and a full-width space indent on wrapped lines. English: keep
  the parentheses `( ... )`; drop the indent spaces.
- Line breaks: the game has no auto-wrap. Every box is at most 3 lines (`[n]` between them), each line within the
  limit in the batch's limit column (228 px for dialogue, about 40 characters). Check with `tools/batches.py fit`.
- Spelling: American (honor, rumor, favorite, color, realize), as the official anime subtitles and the
  Lv. 2 Portable translation.
- Voices: see `docs/style-reference.md`.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 杉崎鍵 | Ken Sugisaki / Ken / Sugisaki | | the player character, vice president (2nd year); self-declared harem king, perverted but sincere | Kei |
| 杉崎 | Sugisaki | | what most girls call him | |
| キー君 | Key-kun | | Chizuru's pet name for Ken (鍵 = key) | |
| 桜野くりむ | Kurimu Sakurano / Kurimu / Sakurano | | student council president (3rd year), tiny and childish, quotes "something she read in a book" | Kurimu Sakuragi |
| くりむ | Kurimu | | | |
| アカちゃん | Aka-chan | | Chizuru's pet name for Kurimu | |
| 紅葉知弦 | Chizuru Akaba / Chizuru / Akaba | | secretary (3rd year), cool, sadistic, teases | Chizuru Momiji |
| 知弦 | Chizuru | | | |
| 椎名深夏 | Minatsu Shiina / Minatsu | | vice president (2nd year, Ken's class), tomboy, hot-blooded, shonen-manga talk | |
| 深夏 | Minatsu | | | |
| 椎名真冬 | Mafuyu Shiina / Mafuyu | | treasurer (1st year), Minatsu's little sister, shy gamer and BL fan, says "Mafuyu" for "I"; calls Minatsu (お姉ちゃん) "Big Sis", never "my sister" / "Onee-chan" (D12) | |
| 真冬 | Mafuyu | | | |
| 椎名 | Shiina | | | |
| 真儀瑠紗鳥 | Satori Magiru / Magiru | | the council's adviser, a teacher; blunt, lazy, bossy | |
| 真儀瑠 | Magiru | | | |
| 真儀瑠先生 | Magiru-sensei | | | Ms. Magiru |
| 藤堂リリシア | Lilicia Todo / Lilicia | | head of the newspaper club, haughty ojou-sama | Lilycia / Lilisia |
| リリシア | Lilicia | | | |
| 宇宙巡 | Meguru Uchu / Meguru | | idol, Ken's classmate, in love with Ken | Uchuu |
| 宇宙守 | Mamoru Uchu / Mamoru | | Meguru's twin brother, claims psychic powers | Uchuu |
| 中目黒善樹 | Zenki Nakameguro / Zenki / Nakameguro | | Ken's classmate, a pretty boy (Mafuyu ships him with Ken) | |
| 中目黒 | Nakameguro | | | |
| 善樹 | Zenki | | | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 碧陽学園 | Hekiyou Academy | | the school | Hekiyo |
| 生徒会室 | student council room / council room | | "council room" only where the full term can't fit (Book scene list, 96 px: D11); dialogue uses the full term | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 生徒会の一存 | The Student Council's Discretion | | the series title (meta jokes) | |
| 生徒会 | student council / council | | | |
| 生徒会長 | student council president / president | | | |
| 会長 | President / Prez | | how Ken and the others address Kurimu; "President" by default, "Prez" only where the JP is cheeky | |
| 副会長 | vice president | | | |
| 書記 | secretary | | | |
| 会計 | treasurer | | | |
| 顧問 | adviser | | | |
| 先輩 | senpai | | as a suffix: Kurimu-senpai; alone as a form of address: Senpai | |
| 議事録 | minutes | | the council's meeting minutes (Ken writes them up as novels) | |
| 議題 | topic / agenda | | the day's agenda topic | |
| 杉崎提案 | Sugisaki Proposal | | the proposal system (proposal_str) | |
| 駄弁りパート | Chatter Part | | game section | |
| 放課後パート | After-School Part | | game section | |
| 議事録作成パート | Minutes Part | | game section | |
| ハーレムエンド | harem ending | | | |
| ハーレム | harem | | | |
| ギャルゲ | dating sim / galge | | "galge" only in otaku talk | |
| 妄想 | daydream / fantas / delusion / imagin | | Ken's 妄想 scenes: "daydream" by default (prefixes accept fantasy/fantasize, imagine/imagination) | |
| アイコンタクト | eye contact | | アイコンタクトモード = Eye Contact Mode | |
| 二つ名 | epithet / title / nickname | | | |
| 湿布 | compress | | the medicated compress running gag | |
| 主人様 | master | | ご主人様 in maid talk: "Master" | |
| オールナイト | All Night | | the council's radio show 『オールナイト全時空』 | |
| 全時空 | Omniverse | | "All Night Omniverse" (Kurimu's show) | All-Spacetime |
| 超時空 | Super Dimension | | "All Night Super Dimension" (Ken's version): the Macross title (超時空要塞マクロス = Super Dimension Fortress Macross), which Ken's "Kira☆" in Theme/001/099 pays off (polish pass 2026-12-14) | Hyperspace |
| 神時空 | Godspace | | "All Night Godspace" | |
| ハーレムビジョン | Harem Vision | | the status screen | |
| ハーレム王 | Harem King | | Ken's self-title | |
| 鍵盤連合 | Keyboard Alliance | | Ken's old gang, a pun on 鍵 "key" | Key Syndicate |
| ダメ男 | Loser | | Ken's class in the RPG ("Loser Ken") | |
| 最終兵器 | Ultimate Weapon | | Minatsu's nickname | |
| 残響死滅 | Reverb Annihilation | | Minatsu's special move | |
| 湿布道 | Way of the Compress | | | |
| 蕩れ | tore | | Ken's buzzword, "beyond moe" | |
| 萌え | moe | | | |
| 瑠璃色の堕天使 | Lapis Fallen Angel | | Mafuyu's online handle | |
| ウィンター | Winter | | Mafuyu's online-game name | |
| サマー | Summer | | Minatsu's online-game name | |
| モミジ | Maple | | Chizuru's online-game name (紅葉 = maple) | |
| カイチョー | PREZ | | Kurimu's phoenix character | |
| きなこ太郎 | Kinako Taro | | | |
| 中目黒マン | Nakameguro-Man | | | |
| 名無権兵 | John Doe | | the default epithet (8-byte arm9 slot) | |
| 内地 | mainland | | where Minatsu and Mafuyu would move | |
| 新聞部 | newspaper club | | Lilicia's club | |
| 保健室 | nurse | | "nurse's office" | |
| 執事喫茶 | butler cafe | | | |
| メイド喫茶 | maid cafe | | | |
| 腐女子 | fujoshi | | | |
| 中二病 | chuunibyou | | | |
| 乙女ゲー | otome game | | | |
| 両思い | mutual | | "the feeling's mutual" (Mafuyu's confession, Week/025) | |
| 秘孔 | pressure point | | Fist of the North Star parody | |
| 世界樹 | World Tree | | | |
| もみの木 | fir | | the legendary fir tree | |
| やれやれだぜ | Good grief | | Minatsu's JoJo catchphrase, not "Gimme a break" | |
| どんと、たっち、みー | Don't, touch, me | | Mafuyu's trial running gag: "Don't, touch, me!" | Don't. Touch. Me |
| 捏造イクナイ | Fakery iz bad | | Ken's minutes catchphrase, net-slang spelling kept | Fabrication: NOT COOL / Faking it is a no-no / No fakin' it |

## Decisions from earlier batches
Translator NEW TERM reports, merged after phase 6 (2026-12-10). Recurring terms are in the tables above; these are
the one-scene or context-dependent ones. Keep them when a line comes back for polish.
- Laughs (D13): "Ufufu" is Chizuru's フフッ and anyone's literal うふふ (Mafuyu's fujoshi giggle); other speakers'
  ふふ/ふふっ get their own laugh ("Hehehe", "Fufufu" for Lilicia's haughty ふふふ).
- The meeting-closing call 終了～～っ！ -> "...is ooover!" (e.g. "Today's student council meeting! Is ooover!").
- じっちゃんの名にかけて (Kindaichi) -> "I swear on my grandpa's name!!" in every use.
- 攻略対象 -> romanceable (攻略対象外 -> non-romanceable), not "capturable".
- 優良枠 -> the honor student seat; 好感度 -> affection (affection meter), "approval ratings" only for the council's
  popularity (Theme/006); 五月病 -> May sickness; 体育祭 -> sports festival.
- People: 林檎 -> Ringo-chan (Ken's sister); 星野巡 -> Meguru Hoshino (stage name); 香澄さん -> Kasumi-san; 南ちゃん ->
  Minami-chan; 日向君 -> Hyuga-kun; 坂崎先輩 -> Sakazaki-senpai; 紅葉先輩 -> Akaba-senpai; 藤堂さん -> Todo-san.
- Plates: 鍵＆知弦 -> "Ken, Chizuru" (D9 pattern); 杉崎以外 -> "All but Ken"; みんな -> "Everyone"; 椎名（姉）/（妹） ->
  "Shiina (elder)" / "Shiina (younger)".
- Media names: BGM 駄弁り Idle Chatter, 妄想タッチ Daydream Touch, 議事録作成 Writing the Minutes, 和らぎ Tranquility,
  思惑 Ulterior Motives, 悲愛 Tragic Love, 〇〇のテーマ "<Name>'s Theme"; backgrounds 廊下 Hallway, 体育館 Gym, 屋上
  Rooftop, 生徒玄関 School Entrance, 校庭 Schoolyard, 校門前 School Gate, 電算室 Computer Room, 伝説のもみの木 Legendary
  Fir, 妄想中 Daydreaming, 星空 Starry Sky; voice lists 会話NN Conversation NN, システムNN System NN, 妄想ボイスNN
  Daydream Voice NN, タイトルコール Title Call, 格言NN Quote NN (the President's book quotes); faces 恍惚 Ecstatic, 尊大 Haughty, 尊敬 Admiring, 意地悪
  Mean, 懇願 Pleading, 驚き Surprised, 笑い Laughing, 燃え Fired Up, 企み Scheming.
- Titles: 『せい☆ぞん』 Sei☆Zon; 『内臓破裂』 Ruptured Organs (Mafuyu's blog); 『深夏ズ・ブート・キャンプ』 Minatsu's Boot
  Camp; ふつおた Reg-Mail; ラクラククエスト Easy-Peasy Quest; 真儀瑠の一存 "Magiru's Discretion"; 杉崎の愚の三日間
  Sugisaki's Three Days of Folly; 終わらない夏休み Endless Summer Vacation; 校内一武道会 School Martial Arts Tournament;
  クラブ対抗仮装リレー Inter-Club Costume Relay; 全国壁新聞サミット優秀賞 National Wall Newspaper Summit Excellence Award.
- Parodies: マギえもん Magi-emon, 五次元ポケット Fifth-Dimensional Pocket; ネズミーランド Mousey Land; 帝都バナナ Capital
  Banana; 小宇宙/第七感 Cosmo / Seventh Sense; スケバン刑事 Sukeban Deka; 守護者/守護聖 guardians / Holy Guardians (the
  mismatch is the joke); 閃閃風神 the Flashing Wind God; 世紀末救世主伝説 the Savior of the Century's End legend.
- Words: 社長 -> CEO (never "President"); 主任 -> Chief; 受け/攻め -> uke/seme; ドＳ/ドＭ -> hardcore sadist/masochist;
  俺の嫁 -> my waifu; 甘酸っぱい (Ken on Zenki) -> "So sappy!"; 煮物 -> stew; アホ毛 -> cowlick; 大和撫子 -> Yamato
  Nadeshiko; 道民 -> Hokkaido people; 禁則事項です -> "That's classified information."; 続きはwebで -> "to be continued on
  the web!"; 夏休みボケ -> summer airheads (ボケ/ツッコミ = airhead / straight man); 適当に書く -> "Write whatever" (D24: the
  Room minutes' 34 lines and their 適当 = "what fits" pun); Theme/006/099 and 007/099 keep "Write it as I see fit",
  which 007/099's own "as I see fit ... properly and appropriately" pun is built on.
