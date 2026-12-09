# Synopsis - Seitokai no Ichizon: DS Suru Seitokai (Kadokawa, NDS, 2009)

Built from the light-novel/anime series and a read of the extracted script. The script decides the wording.

## Premise
Hekiyou Academy elects its student council by popularity vote, so the council is four beautiful girls - plus Ken
Sugisaki, who got the "honour student" seat by topping the exams so he could join them. Ken openly declares he will
win all four and build a harem; they mostly treat him as a pervert and a punching bag, but they are fond of him.
Nothing much happens: the council sits in its room and chatters about a "topic" Kurimu brings in (always something
she read in a book), full of meta jokes about light novels, anime, games and the fourth wall. This game is the
council deciding how to turn "The Student Council's Discretion" into a DS game; the prologue (Week/000) is that
meeting, and the characters often comment on the game they are in (save, flags, endings, the budget, the player).

## Who is who
- Ken Sugisaki (杉崎鍵): the player. 2nd-year vice president. Shameless harem talk, quick tsukkomi, sincere when it
  counts; writes the council's minutes as novels. Inner voice in ( ).
- Kurimu Sakurano (桜野くりむ): 3rd-year president. Looks like a child, acts like one (snacks, tantrums, "That's
  enough!"), opens meetings with a quote she read somewhere. Calls Ken "Sugisaki".
- Chizuru Akaba (紅葉知弦): 3rd-year secretary. Cool, mature, teasing, quietly sadistic; dotes on Kurimu ("Aka-chan")
  and calls Ken "Key-kun". Laughs "Ufufu".
- Minatsu Shiina (椎名深夏): 2nd-year vice president, Ken's classmate. Athletic tomboy, hot-blooded, talks like a
  shonen-manga hero, calls Ken "Ken" (鍵) and punches him. Dotes on her sister.
- Mafuyu Shiina (椎名真冬): 1st-year treasurer, Minatsu's sister. Frail, shy, polite (desu/masu), a hardcore gamer
  and BL fan who pairs Ken with Zenki. Refers to herself as "Mafuyu". Calls Ken "Senpai" / "Sugisaki-senpai".
- Magiru-sensei (真儀瑠紗鳥, Satori Magiru): the council's adviser, a teacher. Blunt, lazy, imperious, mannish
  speech; bullies Ken. In the game she is a full side heroine.
- Lilicia Todo (藤堂リリシア): head of the newspaper club, haughty rich-girl speech ("Ohohoho"), rival of the
  council, schemes for scoops.
- Meguru Uchu (宇宙巡): idol, Ken's classmate, in love with Ken and blunt about it; casual girl talk.
- Mamoru Uchu (宇宙守): her twin brother, claims to be psychic.
- Zenki Nakameguro (中目黒善樹): Ken's classmate, a gentle pretty boy who admires Ken ("Sugisaki-kun").

## Game structure (how the script files fit)
- Other/Week/000-030: the weekly frame, April to March. Week/000 = prologue (the meeting about making the game).
  Each week opens on the council room; the day's topic; then the player picks where to go after school.
- Other/Room/MMDD_NN: room events on given dates (council room, classroom, rooftop...): short scenes with whoever
  is there, choices raise a heroine's level.
- Theme/000-009: the "Sugisaki Proposal" topics Ken puts to the council (000 = files proposals; 099 = results,
  900 = proposal menu). Each proposal turns into a chatter meeting.
- Chara/00-36: per-heroine event scenes in route order: 00-05 Kurimu, 06-11 Chizuru, 12-17 Minatsu, 18-23 Mafuyu,
  24-26 Meguru, 27-30 Magiru-sensei, 31-33 Zenki, 34-36 Lilicia. Later events assume the earlier ones happened.
- Trial/PackScript00-22: the "trial" (massage / chiropractic mini-game, 整体) scenes: one heroine lies down and
  reacts while Ken works; short reaction lines, mostly the heroine speaking (speaker blank = the heroine).
- Endings: individual heroine endings and a harem ending (ハーレムエンド); the staff roll follows.

## Tone
Rapid-fire comedy dialogue; every line is a setup or a punchline. Keep the rhythm short and the jokes landing.
Romantic beats in the late Chara events are played straight: let them be sincere.
