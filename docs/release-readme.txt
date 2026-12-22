Seitokai no Ichizon: DS Suru Seitokai - English translation v{VERSION}
=====================================================================

Unofficial English fan translation of Seitokai no Ichizon: DS Suru Seitokai (Nintendo DS, Kadokawa Shoten, 2009),
the DS game of "The Student Council's Discretion".
This zip holds only a patch. No game data is included: you need your own dump of the Japanese cartridge.
Do not share patched ROMs.

How to patch
------------
1. Get the Japanese ROM (No-Intro: "Seitokai no Ichizon - DS Suru Seitokai (Japan)"). It must match:
     {BASE}
   A trimmed or otherwise modified ROM will not work: check the SHA-1.
2. Apply the .xdelta file with an xdelta3 patcher: Delta Patcher (https://github.com/marco-calautti/DeltaPatcher),
   xdelta UI, or on the command line:
     xdelta3 -d -s "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds" <patch>.xdelta seitokai_en.nds
3. The patched ROM should be:
     {PATCHED}

Play it in an emulator (tested in DeSmuME on Windows) or on a DS with a flashcart.
Start from a cold boot of the patched ROM, not from a savestate made with the Japanese version: savestates carry
the old text.

What is translated
------------------
- Every story scene: the weekly chapters, the student council room scenes, the meeting topics, every character's
  scenes, the trial events and the endings: English.
- Menus, status screen, epithets, Harem Vision, save and load, options, the Hekiyou Beauties File gallery,
  proposals, name plates and system messages: English.
- Graphics with text: title screen, chapter cards, menus, buttons, location plates, banners, seals, signs and
  the staff credits: redrawn in English.
- Left in Japanese: the voice acting, and the Kadokawa Shoten / Fujimi Shobo company logos.
- Names follow the official English spellings (the anime's "The Student Council's Discretion"), with honorifics
  kept, and match the English translation of Seitokai no Ichizon Lv. 2 Portable (PSP).

Changes
-------
v1.1  The ROM's header checksum now matches the original Japanese ROM. Some flashcart menus and nds-bootstrap use
      it to recognise a game. Text and graphics are the same as v1.0. Not tested on real DS hardware.
v1.0  First release.

Known issues
------------
- Tested in DeSmuME only; not yet tried on real DS hardware.
- The week card reads "4 Month 1 Week": the date is built from the game's own digit sprites.
- Report bugs at https://github.com/mtlgames/seitokai-no-ichizon-ds-suru-seitokai-en/issues (a savestate helps).

Credits
-------
Translation, hacking and tools: minhnhattonthat, with extensive AI assistance (Claude by Anthropic).
Corrections are very welcome.
Seitokai no Ichizon: DS Suru Seitokai is (c) Kadokawa Shoten; Seitokai no Ichizon (c) Sekina Aoi / Fujimi Shobo.
This project is not affiliated with them.

Fonts: the game's own fonts, with the dialogue letters redrawn for this patch; chapter cards in Nunito (OFL 1.1).
