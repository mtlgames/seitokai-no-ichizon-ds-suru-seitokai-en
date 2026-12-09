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

## Decisions from earlier batches
- <batch> <JP> -> <EN> (reason)
