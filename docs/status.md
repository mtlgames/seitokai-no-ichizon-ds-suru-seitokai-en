# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **v1.1, 2026-12-22:** v1.0 with the dump's header CRC (392E) kept, nothing else changed (tools/build.py crc_fill;
  ROM SHA-1 a9ba8a06). nds-bootstrap finds this game's anti-piracy fix (B7XJ-392E.ips) by game code + header CRC.
  Booted in DeSmuME; not tested on hardware. Packaged with release.py's own patch, re-apply, audit and zip steps; the
  tour, textcover and story gates were not re-run, since only 3 header bytes differ from v1.0.
- **Page screenshots, 2026-12-24:** 4 added in `docs/screenshots/`, shot on v1.1 (a9ba8a06) with warp.lua scenes `title`, `week_000` (x2), `map_0402`.
- **Phase:** 9. **v1.0 released 2026-12-16** as a GitHub release (tag v1.0) in the PRIVATE repo; the owner makes the repo public later (never change visibility without them). Build sha1 04782127; patch `release/Seitokai_no_Ichizon_DS_Suru_Seitokai_EN_v1.0.xdelta` (1.2 MB) + zip. Final gates: re-tour of reworded scenes `work/qa/tour_v1` 276/276 ok (4 chara scenes time out: chara_06/11/27/36), textcover 0 failing (86 waived, D23 + 6 v1 lines), older manifests waived for 04782127 (text-only change), patch audit per D25. Next: player bug reports (`gh issue list --label bug`) and a v1.0.1 when there are any.
- **Earlier:** **Session 2026-12-14 (v), "prepare release as v1.0":**
  - Tooling: `tools/release.py` (from the skill asset; steps build, check --slow, smoke, `tools/jpscan.py` (every
    built string, 0 Japanese), textcover, boxes, `tools/debug_off.py` (release build == rebuild from source)),
    README filled (hashes, credits), zip README `docs/release-readme.txt`, `docs/playtester-brief.md`,
    xdelta3 in `tools/xdelta3/` (gitignored).
  - Polish pass: all 660 lines of `docs/polish.md` ticked (645 fixed, 15 waived); rulings D17-D18.
  - RC1 (ef5451d9, `build/rc1.nds`): stress VQA 25/25 ok (`work/qa/stress_rc`); story gate 42/42; nine agent
    playtests (`work/qa/playtest/<name>`: prologue, title_full, trial_02, map_0402..1201). Their findings fixed in
    8b3e2b3 (D19-D21): straight `"`, rotated-font spacing (CWDH left counts along the reading axis), rotated ' ",
    "Stylus Hand", English watermark seal in Backup_BG_00..07_s, 34 lines. Ruled not bugs: Daydream View "ＬＬ" is
    the original art; epithet card "<John Doe> [John Doe]" repeats because the JP reading is ジョン・ドウ; trials
    with no visible clear condition (timer-based, as the original).
  - **RC2 = d4bafd05** (`build/rc2.nds`, = build/seitokai_en.nds at 8b3e2b3). Full tour running detached into
    `work/qa/tour` (log `tour.log`, `tour.done` when finished; RC1's killed partial tour is `work/qa/tour_rc1_partial`).
    **Next:** `qa_gate.py init work/qa/tour/manifest.tsv work/qa/tour --glob "*sheet*.png" --build
    build/seitokai_en.nds`, `tools/vqa_run.py work/qa/tour/manifest.tsv work/qa/tour/verdicts -j 2`; textcover
    (856 changed lines unshown before the tour) and `--runs-for` re-runs for the rest; cover/new, cover/x10,
    cover/trialnew are stale (font change): re-shoot or waive with a reason; then `tools/release.py --version 1.0`.
    Retired manifests (renamed `.retired`): cover/manifest.tsv, cover/old_trialnew_s, tour_9456, tour_check,
    vqa_test, stress/manifest.tsv, tour_old_6448, stress_rc/manifest.tsv.
  - **Session 2026-12-15 (w), release gates on RC2 d4bafd05:** tour 193/193 (4 emulator crashes redone with
    `--resume`; pass-1 summary `work/qa/tour/summary_pass1.tsv`), manifest 537 sheets. Stress re-shot as
    `work/qa/stress_rc2` (same routes/save as RC1, sheets `--cols 4 --div 1 --max 8 --changed 0.02`), 24 sheets.
    VQA of both: `vqa_run.py` (logs `vqa.log` in each dir). D22: cover/new and cover/x10 waived (glyph-only);
    trial re-shot: `tools/trialcover.py -j 2 --out work/qa/trial_rc2/trial` (log `work/qa/trial_rc2.log`), then
    `tools/trial_sheets.py --src "work/qa/trial_rc2/trial*" --out work/qa/trial_rc2/sheets` (new `--src`), init
    + vqa `--size 10`, retire `cover/trialnew/manifest.tsv`. textcover before the trial pass: 335 unshown (206
    Trial, ~130 branch lines): after it, `tools/cover.py --passes pick1-r2,...` for the rest (new `-r2` dirs).
    Then `tools/release.py --version 1.0`.
    VQA done: stress_rc2 24/24 ok; tour 535 ok + 2 issues fixed in script (Room/0904_00:0659 and Week/000 line
    1324 rewrapped; lint 0) but **not yet built** (the trial run reads build/seitokai_en.nds): after it, build, re-tour
    `--only "room_0904_00|week_000"`, re-init the tour manifest and VQA the changed sheets. 3 room_1003_01 sheets
    the reviewer skipped were controller-reviewed ok.
  Earlier (phase 8 done 2026-12-12):
  **Build 6448ea17** (`build/seitokai_en.nds`, 2026-12-11 ~23:45, smoke ok). Gates at 2026-12-12 01:10, all exit 0:
  textcover 19159/19187 + 28 waived (`build/strings.tsv` regenerated: run `tools/strings.py` after every text change,
  its keys follow the English bytes); boxes.py 0 problems; lint 0; qa_gate trial (`work/qa/cover/trialnew`, 166,
  verdicts in its `verdicts/`), tour (617, verdicts `work/qa/verdicts`), stress (14), cover/new (111), cover/x10 (18),
  story (42). tour/stress/cover-new/cover-x10 carry a build waiver for 6448ea17 (trial lines only).
  The old `work/qa/cover/manifest.tsv` (388 trial sheets of the earlier full-frame pages) is superseded by trialnew;
  don't gate on it.
  **Next (phase 9):** there is no `tools/release.py` yet, though AGENTS.md names it: write it per
  `references/pipeline.md` §Release (xdelta patch + re-apply verify; it runs `qa_gate.py check` on every manifest
  above, textcover, boxes.py, then `jp_left.py`; debug tool off in the release build; README hashes; zip = patch +
  README). Check `docs/polish.md` has no unticked line. Never `gh release create`.
  **Session 2026-12-14 (u): dialogue font redrawn (D16).** The user found the dialogue font hard to read (uneven
  strokes). Font1212 A-Z a-z ' " are now hand-drawn in the game's full-width style (`tools/font_glyphs.py`); text
  ~1% wider; 9 lines refitted (lint 0, check.py green, `build/strings.tsv` regenerated, one room scene shot in
  game). **The visual gates above (tour, stress, cover, trial, story) were shot with the old letters**: before
  release, re-run at least a sample of each (or record a waiver per manifest) on the new build. Font1010 is never
  loaded (arm9 names only Font1212 and Font1010ROT90; filling its letters solid changed nothing on screen); menu
  and status-screen labels are image redraws (tools/gfx_*), not a font.
  **Session 2026-12-12 (t).** Trial VQA (166 sheets) found sideways text running off its band and 3-line strings in
  2-line bands. Cause: the trial packs draw four boxes, all linted as `trial_msg` (228 px x 3). The textlog ROT keys
  show rotation is per pack (01 03 05 10 13 17 19 20 21 22), not unit #700 (docs/re/fonts.md corrected). New groups
  (`tools/groups.py` trial_group): trial_msg = upright #700 green window 228x3, trial_band = upright top band 228x2,
  trial_green = sideways #700 box 176x3, trial_rot = sideways band 186x2; lint `font=rot` = shipped ROT90 advances
  (shots `docs/boxes/trial_*.png`). 43 lines refitted (ab14996 + 17#102:0005). The 13 changed packs re-run on the new
  builds (old runs in `work/qa/cover/old_trial_s*`, trial4 = gap pass for 05#905). Trial story chapters trial_1-5
  re-checked: all ok. Ruled the game's own: the page arrow on line 3 of the sideways green box (JP 3rd lines reach
  it too) and garbage tiles at the Santa pack's landing (original ROM: `work/qa/jp03`). An emulator artifact, not the
  game: a translucent dark band over the top ~25 px in runs started 3 at a time (the same pack alone has none;
  docs/skill-gotchas.md). `tools/trial_sheets.py` now skips log keys the current build no longer has (shots of old
  text). A DeSmuME hang killed trial_22 once: the watchdog terminal of the first rerun never started (keep
  `hang_watchdog.ps1` in its own terminal and check it prints).
  **Session 2026-12-11 (s), later.** Cover VQA 110 ok + 1 issue (sheet_94, "upper-/classmen" hyphen split):
  rewrapped Room/0701_99:0071, re-toured (x9), verdict `fixed`. That cost room07 its story verdict: `story_run.py
  --only room07` found 5 Important (Mafuyu's nursing lines named her as the patient and broke the scene's twist;
  Kurimu's whines; Mafuyu's register), fixed and re-checked `fixed` (old reports in `work/qa/story/old_s/`). Trial
  sheets: `tools/trial_sheets.py` keeps one shot per trial line (3305 lines -> 166 sheets): segments between the log's
  UNIT frames, and in each the shot with the most new near-white pixels against the segment's median. About 1 tile in
  4 still shows no text (the line was up between two shots); the VQA brief now calls that ok.
  **Session 2026-12-11 (s).** Chains 6 and 7 ended 21:04: textcover 5 failing, all behind a Room's proposal Switch
  (0404_00, 0503_00, 1002_00). Cause: the eye-contact entry forced by --pick jumped to a scene end (0404: every
  entry; 0503: entry 3; 1002: entry 0); only the unpicked eye (0xFF) runs the default branch on to If -> propose ->
  Switch. New `tour.py --eye -1` (branchpick EYE_PICK<0 leaves it) and `--switch-fixed` (SWITCH_FIXED, no rotation);
  chain 8 (`work/qa/cover/chain8.sh`, runs in `x8/`) -> **textcover 19159/19187 shown, 28 waived, 0 failing**.
  Claude Code reaped chain 8's shell for low memory, but a1/a3's emulators finished and logged; a2 (1002_00) died,
  and its lines were shown anyway. `tools/hang_watchdog.ps1 -Until <file>` is the hang watchdog (kills a DeSmuME
  whose CPU grows < 1 s in 180 s).
  **Cover VQA, scoped:** reviewing all 10k cover sheets (~1000 review calls) is out of proportion: most repeat lines
  the tour gate passed. `tools/cover_pick.py` picks the fewest run dirs whose logs show every key the tour did not
  (6587 keys: 397 dirs, 185k shots); `tools/cover_sheets.py` keeps only shots showing the message box whose box crop
  (name-plate background and advance arrow masked) differs from every tour shot -> `work/qa/cover/new/f*.png`
  (`frames.tsv` maps each to its shot), sheets of 40. Left out on purpose: no-box shots (CGs, credits, the save
  screen's scrolling motto: 14k crops, one per scroll step), all covered by earlier gates, and trial screens (no
  message box: their own full-frame sheets, `work/qa/cover/manifest.tsv` = 388 trial sheets + `verdicts/`). Gate:
  `qa_gate init work/qa/cover/new/manifest.tsv work/qa/cover/new --glob "sheet*.png" --build build/seitokai_en.nds`,
  `tools/vqa_run.py work/qa/cover/new/manifest.tsv work/qa/cover/new/verdicts -j 2`.
  **Session 2026-12-11 (r).** Chain 3 ended 13:15: textcover **18876/19187, 308 failing** (FAIL scenes: dbg-c
  chara_15/26/29 hangs, pick2-c theme_000_099). Found why Room proposals were never shown: a Room's propose/leave-it
  Choice comes only after an eye branch and `--pick N` set Choice = Eye = Switch = N, so pick1/pick3 always left it
  and pick2's eye branch never reached it. Fixed (e746f20): `tour.py --choice K`, cover pass `pickNcK`; and
  `reach.gates` now counts a Switch entry whose label is the next command (the 93 "fall" gaps were all the
  proposal Switch: gates now Switch 107, Eye 88, Choice 58, If 26, trial RandJump 16, entry 8, Choice+Jump 3).
  **Chain 4** started 13:17 in Orca keep-open terminal "cover chain 4 (phase 8)": `sh work/qa/cover/chain4.sh`
  (passes dbg-c,pick2-c (resume = the FAIL reruns),pick1c0,pick3c0,pick5c0,trial3 -> `chain4.log`, then
  `chain4.done`). Keep a hang watchdog on it (kill a DeSmuME whose CPU grows < 1 s in 180 s; resume re-runs it).
  pick1c0 gave +7 (301 failing): its Switch entry 1 is the one the mashed theme select gives anyway; pick3c0 /
  pick5c0 force entries 0 / 2. **Chain 5** waits for chain4.done in terminal "cover chain 5 (phase 8)":
  `sh work/qa/cover/chain5.sh` = passes pick4 (eye entry 0 of a 4-entry B8: Theme/000/000 label 0b), if001, if01,
  if10 (new: `--if 001` / IF_FORCE='001' forces the i-th If to digit i, 476278a; Theme/000/000 label 05 = If 0,0,1)
  -> `chain5.log`, `chain5.done`.
  Chain 4 ended 15:40: pick3c0 +4, pick5c0 -> 201 failing, trial3 -> 181. Waived the 25 lines of the three
  0xFFFFFFFF placeholder scripts (Chara/00/00_0_000 debug menu, Theme/000/900, Chara/10/01_0_000) -> 148 failing
  during pick4. New choice patterns (286d215): `--choice 20` = digit i at the i-th choice (Week/016 needs 2 then
  0/1). **Chain 6** waits for chain5.done in terminal "cover chain 6 (phase 8)": `sh work/qa/cover/chain6.sh` =
  pick2c1 (Chara/11, 15 01_3_000 label 08: Switch entry 0/2 then option 1), pick1c20, pick1c21, pick3c2 ->
  `chain6.log`, `chain6.done`.
  Chain 5: pick4 -> 75 failing, if001 -> 69, if01 -> 49. New `tools/gap_paths.py` prints, per gap, the branch
  decisions on a shortest path (e.g. `C0@25 C2@57 I1@81 C1@100`); `tour.py --eye/--switch` override --pick
  per kind; cover passes `pickNcKiV`. **Chain 7** waits for chain6.done in terminal "cover chain 7 (phase 8)":
  `sh work/qa/cover/chain7.sh` = 20 single-scene runs from those recipes (logs `work/qa/cover/x7/<run>/`),
  then `chain7.cover.txt` (textcover) and `chain7.done`.
  **Next once chain7.done:** textcover; `reach.py --gaps work/qa/cover/gaps.txt` by gate; Eye gaps in Theme/000,
  006 /000 and Room/0503_00 (more eye picks? EYE_PICK rotates per use); Choice gaps in Chara/*/01_3_000 (touch
  mode); then resheet trial2 and VQA (below).
  **Session 2026-12-11 (q).** Chain 3 progress: dbg-c 99/102 (chara_15/26/29 FAIL = the hangs), pick1-c 45/45,
  pick2-c 43/44 (theme_000_099 FAIL), at 11:44 pick3-c 40/42; if1-c and if0-c still to run. textcover before
  pick3-c: **18867/19187, 317 failing** (`reach.py --gaps`: 0 unreachable; fall 93, Eye 88, Choice 58, If 35, trial
  RandJump 16, Switch 14, entry 8, Choice+Jump 3, Jump 1, trial entry 1; most in Room/0502_00 26, Room/0503_00 24,
  Chara/00/00_0_000 16, Theme/000/000 15). This session's PowerShell watchdog (scratchpad, same rule as p's) was
  reaped for low memory at ~11:40 with no kills logged, so it handed back. Next agent: same "Next once chain3.done"
  list below; re-run the 4 FAIL scenes (resume re-runs them), then triage "fall" gaps (labels reached only by
  fall-through: probably runs that ran out of frames).
  **Session 2026-12-11 (p).** DeSmuME **hangs at random** under the chain (0 CPU, all threads waiting, no dialog;
  chara_15/26/29 froze 06:54-07:17, chain 2's two exit-124 timeouts were the same; a rerun of the scene is fine).
  Each hang held a slot for emu.py's 3600 s timeout. Session p ran a watchdog (Monitor loop: kill any DeSmuME whose
  CPU time grows < 1 s in 180 s); killed scenes log FAIL without `_done.txt`, so re-run the pass with its resume.
  **Session 2026-12-11 (o).** Chain 2 ended 05:56: textcover 18158/19187, 1026 failing. Two tool bugs
  found and fixed (aa96c40): (1) **textlog.lua never logged a Choice option**: it hashed the option *objects*
  (Choice +0x1C) instead of the option texts (+0x20); 639 of the 1026 gaps were options (only 3 of 642 ever
  "seen"). (2) **warp.lua never landed** room_0502_00 / chara_19_01_3_000 under --debugger: AdvTalk cleared G+0x5150
  while the proc id still read the old proc, warp re-applied the scene and set it again. Every log written before
  aa96c40 lacks Choice options, so chain 3 re-runs the gap scenes into new dirs, in Orca keep-open terminal "cover
  chain 3 (phase 8)": `cover.py --passes dbg-c,pick1-c,pick2-c,pick3-c,if1-c,if0-c -j 3 > chain3.log`, then writes
  `work/qa/cover/chain3.done` (started 06:50, ~6 h). Gaps left by gate before it (`reach.gates()`): Jump 295, entry
  195 (mostly Choice options), Choice 166, If 135, Eye 100, fall 93, Switch 14, trial_01 RandJump 16 + #999 1
  (trial_01's queue did not finish: run a trial3 pass). **Next once chain3.done exists:** textcover; trial3; look at
  what is left by gate; resheet trial2 (`trialcover.py --resheet --out work/qa/cover/trial2`); VQA of the cover
  sheets (`-j 2`, memory). At 07:09 chain 3 was alive in dbg-c 24/102; this worker's wait for chain3.done was
  reaped for low memory, so it handed back: check `tasklist | grep -i desmume` and `chain3.log` first.
  **Session 2026-12-10 (n).** At 20:30 the first chain was stopped in pick1 (it would have run
  pick2..if0 before dbg, then again after) and the follow-up chain started at once in Orca keep-open terminal
  "cover chain 2 (phase 8)": `cover.py --passes dbg,trial2,pick1,pick2,pick3,if1,if0 -j 3 > chain2.log`, then
  `trialcover.py --resheet > resheet.log`, then it writes `work/qa/cover/chain.done`. The 26 pick1 chara dirs run
  without taps had their `_done.txt` removed (7 tapped ones kept). After the first `dbg` textcover: 15665/19187.
  At 21:00 chain 2 was alive in dbg 21/158; `chara_19_01_3_000 FAIL never landed` (warp miss under --debugger:
  re-run that one scene after the chain). This worker's background wait for chain.done was reaped for low memory,
  so it handed back with the chain still running: check `tasklist | grep -i desmume` and `chain2.log` first.
  Next once chain.done exists: resheet trial2 (`--resheet --out work/qa/cover/trial2`), textcover, VQA (below).
  **Session 2026-12-10 (m).** Build unchanged (**e8a41d13**). The chain was at pick1 33/116 at 20:10.
  - **Trial sheets were unreviewable:** they cropped tour.py's bottom strip, but the trial's text is a band across
    mid-screen (trial_00) or a rotated box down the left edge (trial_01). The first VQA chunks said so (20 issues
    "not reviewable"). `tools/trialcover.py` now makes full-frame sheets (5x4 a page) and has `--resheet` (rebuild
    from existing t*.png, no emulator). The resheet ran through trial_20 and was then killed by Claude Code for low
    system memory: **re-run `python -X utf8 tools/trialcover.py --resheet` after chain.done** (all packs, idempotent;
    trial2 passes write to their own out dir: resheet that too with `--out`). Stale trial verdicts/chunks deleted.
  - **Memory:** 15.5 GB box; the chain's 3 emulators leave ~4.7 GB, and any extra job (VQA reviewers, resheet) got
    reaped. Run VQA only after the chain ends, `-j 2`, and use `--size 10` for trial sheets (they are 1290x1544).
  **Session 2026-12-10 (l).** Build unchanged: `build/seitokai_en.nds` **e8a41d13**.
  - **Coverage chain** (same Orca terminal, `tools/cover.py -j 3`): trial pass done (textcover 15124/19187), pick1
    started 19:39. When `work/qa/cover/chain.done` exists run, in a keep-open terminal:
    `rm work/qa/cover/pick1/chara_*_01_3_000/_done.txt` (pick1 started before the touch taps below), then
    `python -X utf8 tools/cover.py --passes dbg,trial2,pick1,pick2,pick3,if1,if0 -j 3` (each resumes; gap scenes only).
  - **Found and fixed in the tools** (commit 910bf0e):
    - **JIT misses exec hooks** (QA fork too): textlog missed many scenes' first line (~300 "entry" gaps) and
      branchpick hooks missed calls. Branch runs (`tour.py --pick/--if`) now pass `--debugger` (fast enough: 13k
      frames 39 s); `tour.py --debugger` / cover pass `dbg` re-tours gap scenes under the interpreter.
    - **Switch (op 73)** `u8 src, u16 var, n; n x {u8 kind, s16 value, u8 label}` also branches to labels (execute
      slot 2 0x0207F764 clears +0x20, 0x0207F834 picks the first entry with kind 0 and value == the source's value or
      kind 1 = default; next = +0x20). `branchpick.lua SWITCH_PICK` (rotating; `SWITCH_FIXED` in trialcover) forces
      it; `tour.py --pick N` sets it, `trialcover.py` queues each unit up to its widest RandJump or Switch.
    - **Touch mode**: Chara/*/01_3_000 stop at LoadLiteTouch (op BE; a TOUCH button). One tap on the heroine (128,60)
      reloads the script; its If at command 6 goes to the Switch on the touch result (source 0x2D). `tour.py` taps
      every 900 frames from f3000 in files with op BE (`tools/lua/taps.lua`). Test: chara_03 --pick 2 81/121 (was 50).
    - `tools/reach.py`: static control flow (Jump, If a/b, Choice, RandJump, Eye entry byte 1, Switch entry byte 3).
      Checked against the logs: no line it calls dead was shown. Only 5 lines are dead (Chara/27/01_3_000 label 3,
      waived in `docs/text_unshown.tsv`). `reach.py --gaps work/qa/cover/gaps.txt` counts gaps by gate; after the
      trial pass: Eye 1274, Choice 1220, Jump-only 394, entry 300 (JIT), If 235+69 trial, Switch 134+179 trial,
      fall 167, RandJump 73 trial.
  - **VQA of the trial sheets started then stopped**: `work/qa/cover/manifest.tsv` holds the 388 trial sheets (init
    with `--glob "trial/*/sheet*.png"`); `vqa_run.py ... -j 3` was killed by Claude Code at 19:48 for low system
    memory (3 emulators + reviewers), a few verdicts written. Re-run it (it resumes from the verdicts) when memory
    allows, ideally after the chain ends; re-init with the full glob below after the gap passes.
  - **Then:** textcover again; for what is left use `reach.py --gaps` by gate, add runs or waive only proven
    unreachable lines; VQA the new cover sheets (`qa_gate init work/qa/cover/manifest.tsv work/qa/cover --glob
    "*/*/sheet*.png" --build build/seitokai_en.nds`, `tools/vqa_run.py work/qa/cover/manifest.tsv
    work/qa/cover/verdicts -j 3`).
  **Session 2026-12-10 (k).** Build unchanged: `build/seitokai_en.nds` **e8a41d13**.
  - **Stamps done** (docs/gfx_groups.md stamps row): the EyeCatch stamp is the stamp wipe into a room, seen English
    under an unfaded black (`tools/lua/unfade.lua`, `work/qa/stamp_unfade/zoom.png`); the CharaFace*_05 seal is a
    texture part the game never draws (real clear via `tools/lua/trialclear.lua`, `work/qa/trialclear/clr.png`;
    built texture English: `tools/seal_proof.py` -> `work/qa/seal_faces.png`). Every gfx group is now seen or proven
    undrawn. New probe `tools/lua/taps.lua` (touches at fixed frames).
  - **Coverage chain** (`tools/cover.py -j 3`, Orca keep-open terminal "cover (phase 8)") was restarted 18:47 and at
    19:10 was in the trial pass (9 of 23 packs; pick1..3, if1, if0 follow, roughly 1-1.5 h each). The session-j
    steps below still apply once `work/qa/cover/chain.done` exists.
  **Session 2026-12-10 (j).** Build unchanged: `build/seitokai_en.nds` **e8a41d13**.
  - **Stress gate passes:** `qa_gate check work/qa/stress/manifest.tsv work/qa/stress/verdicts` = 14/14 ok. Sheets:
    `s1_menus` (slot 1, 4/1, lv 1: route = the s2 route without the first `8 right;40 -`), `s2_menus` (slot 2,
    12/4, lv 99), `epi_full/sheet.png` (all 20 epithets unlocked + an open card, zoom 2). The 4 VQA issues were
    one-shot load frames in black fades: controller verdicts `controller_p8_session_j.tsv` (JP ROM shows the same
    brown band at f4000, `work/qa/stress/cmp_trans.png`; a re-shoot every 2 frames fades clean on both ROMs,
    `dense_cmp.png`).
  - **Epithet unlock bytes found:** G+0x508F..G+0x50A2 (0x020CAB0F.., one byte per epithet, read by 0x020222B0 when
    the list opens; G+0x508E read just before). Probe `tools/lua/epithets_all.lua` sets all 20.
  - **Text coverage tooling** (6958 strings unshown after the tour; gates: trial-pack RandJump 2802, Choice 1200,
    eye contact ~1300, unrun pack units/script starts ~300, If ~200):
    - `tools/lua/branchpick.lua`: RAND_PICK (RandJump rand at 0x02079520 r0), IF_FORCE (If result 0x02077CF4 r0),
      EYE_PICK (SetEyeContact B8 target getter 0x02081EF0: pick byte +0x2C, rotated per use; the interpreter asks
      once at the end of the default branch, so the forced eye branch plays after it). Rooms: B8 arms up to 4
      touch targets (labels), the default branch plays, then a Choice whose option 1 ("look around more") loops back.
    - `tools/lua/trialcover.lua` + `tools/trialcover.py`: the trial's unit loader 0x02036E60(trial, idx, mode),
      idx in r6 at 0x02036EBC (after remap) is swapped for a queue of every (unit, rand k); touches every 330
      frames (the trial ignores touches while a unit's text runs). `--gaps` = only units still unshown.
      Forcing #999 (clear) works: `work/qa/stamp999` (white fade then week card; no seal seen).
    - `tools/tour.py --pick N` now also sets EYE_PICK; `--if V`; `--gaps FILE`; branch runs get 2x frames.
    - `tools/cover.py`: chain tour (copies tour logs) -> trial -> pick1..3 -> if1 -> if0, recomputing
      `work/qa/cover/gaps.txt` before each; report = `textcover.py work/qa/cover build/strings.tsv --waive
      docs/text_unshown.tsv` (waiver file exists, empty).
    - **Running** in the Orca keep-open terminal "cover (phase 8)": `python -X utf8 tools/cover.py -j 3` ->
      `work/qa/cover/chain.log`, writes `work/qa/cover/chain.done` ("COVER_EXIT n") at the end (several hours).
      It started before the trialcover budget fix: packs whose queue did not finish (trial_01: 73/119) report FAIL
      but their logs count. **Next:** when chain.done exists, run `python -X utf8 tools/cover.py --passes
      trial2,pick1,pick2,pick3` (gap reruns), then look at what is left by gate kind (scratch approach: per unshown
      id, the label block it sits in and the ops that reference it) and either add runs or waive with reasons
      (`docs/text_unshown.tsv`, id<TAB>reason: only what is shown unreachable, e.g. a label nothing references).
      Then VQA the new sheets: `qa_gate init work/qa/cover/manifest.tsv work/qa/cover --glob "*/*/sheet*.png"
      --build build/seitokai_en.nds`, `tools/vqa_run.py work/qa/cover/manifest.tsv work/qa/cover/verdicts -j 3`.
  - **Stamps still open:** the trial seal (CharaFace*_05 region (192,0)) did not show on a forced #999 clear; the
    round icon at the trial's bottom-right is a cow-face item icon, not the seal. Ideas: the gallery (proc 19) may
    show cleared heroines with the seal (needs its unlock flags); find which code draws the (192,0) cell.
  **Session 2026-12-10 (i):** Build now `build/seitokai_en.nds` **e8a41d13** (smoke ok, check.py green).
  - **Tour gate passes:** full re-tour on f4e11cd3 finished (193/193, 11853/15786 strings shown). `qa_gate check
    work/qa/tour/manifest.tsv work/qa/verdicts` exits 0: 617 sheets ok (vqa_run + 3 controller verdicts in
    `work/qa/verdicts/controller_p8_session_i.tsv`: credits ghosting = scroll frames, same on JP `work/qa/staff_jp`;
    chara_99 stub), waived for e8a41d13 (the changed scenes were re-toured; the rest differ by j/plates only).
    Manifest rows whose sheet no longer exists were pruned (`old manifest` copy had 26).
    ROT check: all ROT keys are #700 / PackScript19#995 lines plus PackScript03#995 and PackScript22#995 (also
    rotated, drawn by the same fixed path; their sheets passed).
  - **Fixed from the VQA:** new graphics group **harem_event** (Event_00_240..311: the Harem Vision screen as story
    pictures in Chara/27 and Chara/30 was Japanese; `tools/gfx_harem_event.py` pastes group harem's English art);
    lowercase j narrowed (`tools/font.py`, "re ject"); pair plates "A & B" -> "A, B" (glossary pattern); rewraps
    Chara/16:0266, Room/1003_02:0224, 1004_99:0029, dash Theme/004/000:0194, "...is that" Room/1003_02:0428. Story
    re-checks `fix_run` tags p8v, p8v2: all fixed, story gate 42/42.
  - **Seen in game (docs/gfx_groups.md):** every credits page (`work/qa/staff_full`), GAME OVER / RETRY / TITLE
    (`work/qa/go_try4/gameover_zoom.png`; route: warp trial_00, then AFTER = "600 -" + 150 x ("6 t{100+(i%5)*15},
    {50+(i%3)*15}", "50 -", "6 a", "30 -") = skirt touches; game over by ~f8400), all five request banners + "Hold the
    DS vertically!" (`work/qa/event_sub_seen.png`; ChangeSubBg 0x2730+n before each trial).
  - **Still open for phase 8:**
    1. **stamps** not seen: EyeCatch/stamp did not appear at room_0502_04's SetEyeCatch (shots every 4 frames,
       `work/qa/eyecatch*`); the CharaFace*_05 seal is a separate region of the face texture drawn on a trial clear
       (forcing SetTrialFace 5 at 0x02080040 only changes the expression). Trial 00 = chiropractic: varied short taps,
       no repeats, no skirt; #999 = clear, #998 = fail at time-up (`work/qa/clear1/2` got close, no clear). Try
       mapping which touch points give #6/#12/#18 (good) and repeat that cycle, or find the trial's score in RAM.
    2. **Stress sheets** shot on the test build (same sources): `work/qa/stress/s2_menus` (slot 2, 12/4, lv 99: load
       prompt, menu, save cards, Harem Vision, Epithets, Options). Make sheets into a manifest (`qa_gate init
       work/qa/stress/manifest.tsv work/qa/stress --glob "sheet*.png"`), vqa_run, add slot 1 (lv 1). Route: SCENE
       load + AFTER "60 -;8 right;40 -;8 a;90 -;8 left;40 -;8 a;1000 -;8 x;150 -" then down/a per menu item.
    3. **Epithet list** shows only "John Doe" (index 0 of the table at 0x020BE808); unlock flags are NOT at slot
       P+0x142.. or P+0x147.. (set to 1: still ????), nor in G+0x480C; no read of 0x020BE808 seen with readrange
       during the list (the list may draw from overlay 0 or a copy). Needed for the "full lists" stress case and to
       see the arm9 epithet names on screen.
    4. **textcover** (`textcover.py work/qa/tour build/strings.tsv --waive docs/text_unshown.tsv`): waiver file still
       missing; choice branches via `tour.py --pick N --out work/qa/tour_pickN`. Note build/strings.tsv is now
       e8a41d13's; logs of the 182 scenes not re-toured carry f4e1c keys (only ~6 strings differ).
  **Session 2026-12-10 (h):**
  - book_gallery **done** (d256c45): `gfx.decode` zero-pads a partial last row, so Book_Interface (tab cells,
    "Imagine!") and the Doodles thumbnail are in `gfx/book_gallery.tsv`; every tab seen English on warp book_voice.
    Every row of `docs/gfx_groups.md` is now done (or keep).
  - **Re-tour on build f4e11cd3** (= `build/seitokai_en.nds`, built 16:29 with book_gallery, before the fixes below).
    Old tour moved to `work/qa/tour_9456` (its manifest.tsv; verdicts stay in `work/qa/verdicts`). The tour runs
    in an Orca keep-open terminal titled "tour (phase 8)": `python -X utf8 tools/tour.py -j 3 --resume` -> log
    `work/qa/tour_f4e1c.log`; when it ends it writes `work/qa/tour_f4e1c.done` ("TOUR_EXIT n"). ~69/193 done at
    handover, about 1.5 h left. **Do not start another tour and do not write build/seitokai_en.nds until that file
    exists** (the --resume stamp is the ROM's size+mtime; test builds go to `--out work/build_test/...`). If the
    terminal died (no python tour.py process, no .done), re-run the same command (foreground: `timeout 580 ...`
    chunks; it resumes).
  - Then: (1) ROT check: `grep ROT work/qa/tour/*/log.txt` keys all #700/#995 lines, look at a few ROT shots
    (`sheet.py --rotate`). (2) Gate: `cp work/qa/tour_9456/manifest.tsv work/qa/tour/manifest.tsv` (unchanged sheets
    keep their verdicts, changed ones lose them), then BEFORE any rebuild `qa_gate.py init work/qa/tour/manifest.tsv
    work/qa/tour --build build/seitokai_en.nds`, then `python -X utf8 tools/vqa_run.py work/qa/tour/manifest.tsv
    work/qa/verdicts -j 3` (foreground rounds), fix issues, re-check. (3) Rebuild `build/` (picks up the 3 fixes
    below: none draws in a dialogue box, so the tour sheets stay valid) and `qa_gate.py waive work/qa/tour/manifest.tsv
    "backup prompt panels, unlock notices, book list centring only: no dialogue-box change; each inkbox-checked"`;
    smoke the build. (4) textcover (`textcover.py work/qa/tour build/strings.tsv --waive docs/text_unshown.tsv`:
    the waiver file does not exist yet; choice branches via `tour.py --pick N --out work/qa/tour_pickN`).
  - **Centring fixed** (each measured with inkbox against the JP ROM's shot): save/load prompt panels "Save the
    game?" / "Load the game?" / "Game saved." (`tools/gfx_backup.py` panel x 104 -> 101; 44/38 -> 41/41, JP 48/49);
    unlock notices "Sugisaki Chapter added!" / "Hekiyou Beauty File added!" (code centred by byte count; vwf.py
    PATCHES at 0x0203433C/0x02034630; 18/45 -> 32/31, 38/36); book list entries (vwf.py 0x0209ACD8/DC; 0/16 ->
    7/7). Sweep for other byte-count centring: none left (docs/re/fonts.md §VWF end). Choice boxes are left-aligned
    in the original (no check). Other centred boxes already passed: name plate, slot-card epithets (all 20), menu
    labels. Test build with all fixes: `work/build_test/seitokai_en.nds` (ed3c63e7).
  - **Stress save:** `tools/debug/make_stress.py` -> `work/saves/stress_slots.dsv` (4 used slots, 4/1, 12/4, 3/4,
    10/3; levels 1 / 99). Seen: load screen with all 4 cards (`work/qa/stress_load/z.png`), slot 2 loaded on 12/4,
    status "Month 12 Week 4", Harem Vision (a heart, no number), save prompt -> Saving -> Game saved
    (`work/qa/ib_save`). Playtime offset not found (P+0x508 and the two header words before P are "used" flags);
    its digits are fixed width. Routes that work: `--var SCENE='load' --var "AFTER='60 -;8 right;40 -;8 a;90 -;8
    left;40 -;8 a;1000 -;8 x;150 -'"` (confirm boxes default to No: press left before A). The `menu_save` warp
    scene ignores A on the slots (use the load route + X > Save instead). Stress sheets still need the VQA gate:
    put the shots in a manifest (e.g. `work/qa/stress/`) with `qa_gate init ... --glob "*.png"`.
  **Phase 8 so far (2026-12-10):** `warp_all.py --rom build/seitokai_en.nds --states -j 3` on the English build
  (sha1 6f1036ef): 265/265 scenes land (room_1002_99 timed out under load at -j 3, ok alone:
  `work/qa/warp_all_en_retry/`); proofs and sheets `work/qa/warp_all_en/`, states `work/states/`. The proof sheets
  are not reviewed yet.
  Dialogue tour tool done and tested (room_0402_00: 76/79 strings, every line shot fully typed):
  `python -X utf8 tools/tour.py [-j 3] [--only REGEX]` -> `work/qa/tour/<scene>/sheet*.png` (message box crops, 40 a
  page) + `log.txt` TEXT keys + `summary.tsv`; ~45 s per scene, so all 193 script scenes take ~1 h at -j 3. It writes
  `build/strings.tsv` (`tools/strings.py`: 19187 script strings keyed by a hash of the built bytes; `textlog.lua`
  logs the same hash from Msg/MsgEx/Choice execute, RE in the lua header). A press while a line types skips it
  unseen, so warp.lua's MASH_TEXT now waits ~2.2 frames per byte of the current message (TL_MSG_AT from textlog).
  **Session 2026-12-10 (b):** graphics pipeline + pilot done: `tools/gfx.py` (draws English in palette-index space,
  nearest colour among the rect's original indices; `render`/`check`; build applies every `gfx/<group>.tsv`; group
  modules `tools/gfx_<group>.py` for agents), `tests/test_gfx.py`, font Nunito (OFL, `fonts/`, docs/fonts.md).
  Pilot `gfx/chapter_cards.tsv`: all 25 chapter title cards English, seen in game (week_000 shows the 610 card,
  `work/qa/cc_week000/sheet_2.png`). Group plan for the rest: `docs/gfx_groups.md`; agent brief
  `docs/graphics-brief.md`. Visual QA: `docs/visual-qa-brief.md`, runner `tools/vqa_run.py MANIFEST VERDICTS [-j 4]`
  (qa_gate todo chunks -> review_agent.py per chunk -> verdict TSVs; tested on chara_00: works, found a one-word last
  line "too!"). Expect many "one-word last line" issues: line breaks are the stored `[n]`, so fix them in script/
  (a rewrap pass over flagged ids, then rebuild).
  **Session 2026-12-10 (c):** the old tour (build 6f1036ef, 21 scenes) was dead; moved to `work/qa/tour_6f10`.
  `build/seitokai_en.nds` rebuilt (sha1 94566945, chapter cards, before the centring hooks below) and the tour
  restarted with new `--resume` (per-scene `_done.txt` stamp = ROM size+mtime; a killed run loses only running
  scenes). **Claude Code killed it for low system memory at 79/193** (tour -j 5 + 2 graphics agents on 16 GB): resume
  with `python -X utf8 tools/tour.py -j 3 --resume` and do NOT rebuild `build/seitokai_en.nds` until it ends (the
  stamp needs the same file; test builds go to `--out work/...`). Run graphics agents only while the tour is not.
  Choice branches: `tour.py --pick N --out work/qa/tour_pickN` (only files with choices; warp.lua CHOICE_PICK presses
  down N times at each new choice; tested on room_0404_99: pick 1 shows 4 strings pick 0 never reached).
  Centring fixed in code (tools/vwf.py hooks): name plate and the save-slot card epithet/new-game label were centred
  by byte count; now by VWF pixel width. All 20 epithets pass inkbox on the card (`tools/lua/epithet.lua --var EPI=n`
  forces one on `load_slot` with `--sav work/saves/slot1_0402.dsv`); "Ken" sits on the base the JP names used.
  Choice boxes are left-aligned in the original (no centring check; lint px=168 covers fit). The tour sheets since
  79 scenes ago show the pre-hook plates (3 px left): when gating, waive the build change with that reason or re-tour.
  Graphics: `tools/gfx_run.py GROUPS.. -j N` (headless agents, D15: read each module before building/committing it;
  `GFX_ONLY=a,b` env limits build/tests to reviewed groups). Done and committed: menu, options, week_card, sideways,
  event_sub, status, locations, emblems, nicknames (`docs/gfx_groups.md`). Killed mid-way (no output): backup,trial
  and talk_ui,harem. Still todo: those + title, book_gallery,stamps, credits, signs.
  **Session 2026-12-10 (d):** resumed the tour (`-j 3 --resume`, nothing else running, 3.6 GB free at start);
  Claude Code killed it again for low system memory at **155/193** (last done week_020; log
  `work/qa/tour_resume.log`). Nothing else changed. The machine has too little free RAM even at -j 3: free memory
  (close other apps/sessions) or resume at `-j 2`.
  **Session 2026-12-10 (e):** resumed at `-j 2` (4.5 GB free, nothing else running); Claude Code killed it again
  for low system memory at **169/193** (last done theme_000_099; log `work/qa/tour_resume2.log`). Claude Code's
  rule: a killed background job is not restarted by the agent. To finish, free RAM first, or start Claude Code with
  `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1`, or run `python -X utf8 tools/tour.py -j 2 --resume` in a plain
  terminal (24 scenes left, ~10 min).
  **Session 2026-12-10 (f):** the tour is **complete**: ran in the foreground in 580 s chunks (`timeout 580 ... --resume`;
  foreground jobs are not reaped) -> 193/193 scenes ok, 11853/15786 toured strings shown, `work/qa/tour/summary.tsv`.
  Gate: `qa_gate init` (628 sheets, build 94566945) + `vqa_run.py -j 3` (2 foreground rounds, ~15 min) -> 100 issue
  sheets, list `work/qa/vqa_issues.tsv`. Causes: "Magiru-sensei" plates off-centre (52, the pre-hook build; fixed by
  the centring hooks, seen centred on 4d7f79c9), sideways banner still JP (tour build predates the gfx; English now),
  harem/talk_ui banners (groups now done), 16 one-word last lines (rewrapped), "I-I" stammer read as "H" (hyphen gets
  a blank column before the bar, `tools/font.py`; 3 lines rewrapped for the +1 px), week_011 empty box (fine on the
  new build). Spot re-tour of 6 scenes (`work/qa/tour_check`, verdicts `work/qa/verdicts_check`) confirmed these and
  found: **(A) rotated sideways text is broken** (every Trial #700 unit + PackScript19#995: glyph pitch, lost spaces,
  clipped M/W, runs off screen; findings + next steps in `docs/re/fonts.md` §Rotated; textlog.lua now logs `ROT`);
  **(B) chara_99_01_3_000 never loads after its warp** (black tiles, garbage strips; check on the JP ROM: warp bug?);
  **(C) 162 more one-word last lines** that fit on the line above (prev line not ending a sentence): regenerate
  with the snippet idea in this session (work/text.tsv, `\n` = break, lint.line_px of prev+" "+last <= px), list in
  `work/one_word.tsv`; rewrap pass via translator agents (Edit tool only), lint after.
  Graphics: backup, trial, talk_ui, harem done (D15-reviewed, seen in game except trial's game over), build
  fcfa2620. Then title, credits, book_gallery, stamps done by agents, D15-reviewed and committed (build 34412a78,
  223 images; book_gallery **partial**: book tabs フェイス/ボイス/サウンド/シーン + 脳内描写！ still JP, see
  `docs/gfx_groups.md`). **signs**: its agent was killed by Claude Code for low memory after hand-off (output may be incomplete;
  re-run `tools/gfx_run.py signs` in the foreground or start fresh; `work/gfx_run2.log`; if
  `gfx/signs.tsv` + `tools/gfx_signs.py` exist, they are NOT reviewed: read per D15, `gfx.py check --group signs`,
  build, see in game, commit). Commit with `GFX_ONLY=<reviewed groups>` while any unreviewed gfx/*.tsv exists (the
  pre-commit gfx test reads every one).
  **Session 2026-12-10 (g):** signs group reviewed (D15), sunset-gate residue fixed, all 10 pictures seen in game
  (`tools/gfx_seen.py`, `docs/gfx_groups.md`), committed 9bdaf31. **(A) rotated text fixed** (2406536: ROT90 advance
  along glyph rows, 5 px M/W/m/w; `docs/re/fonts.md` §Rotated; seen on a torture line). **(B) is not a bug:**
  Chara/99/01_3_000.dat is a 10-byte stub (one op 9C, no text, no background); the JP ROM shows the same black
  screen (`work/qa/c99_jp`): waive its tour/warp sheets with that reason. **(C)** list regenerated on the current
  script: 167 ids (`work/one_word2.tsv`, findings `work/qa/one_word_findings.tsv`); `tools/tl_sync.py --write` first
  (19 script-only rewraps copied into work/tl), then `tools/fix_run.py work/qa/one_word_findings.tsv --tag ow -j 2`
  (resumable; foreground chunks). **Done:** 166 lines rewrapped, wording unchanged (checked), committed 2548a3b;
  re-checks all fixed except room10_1 (controller verdict `work/qa/story/verdicts/room10_1.ow2.tsv`: 1003_01:0116
  "My." stands alone as the JP's あら。 does; 1003_02:0120 scream split restored to the JP split, the one KEEP in
  `tools/one_word.py`). Story gate: 42/42 current, 0 not ok. `tools/one_word.py` exits 0 (run `groups.py` first).
  Note: chunked `timeout` runs of fix_run cut re-check agents ("re-check gave no verdict"): delete that chapter's
  `verdicts/<ch>.<tag>.tsv` + `reports/<ch>.<tag>.recheck.md` and re-run.
  **Build now: `build/seitokai_en.nds` sha1 dd8fffd0, smoke ok** (signs + rotated fix + rewraps). build/strings.tsv
  may be from a test ROM (tour.py rewrites it): the next tour on build/ rewrites it again.
  **Next (session g's list; (1) and the tour start are done, see session h above):** (1) book_gallery leftovers (the フェイス/ボイス/サウンド/シーン tabs and 脳内描写！, see
  `docs/gfx_groups.md`), then rebuild; (2) full re-tour on the final build in foreground chunks (`timeout 580 python
  -X utf8 tools/tour.py -j 2 --resume`, ~8 chunks), check the logs' ROT keys are all #700/#995 lines and look at a few
  ROT shots (rotate 90); (3) `qa_gate init` + `vqa_run.py`, fix, repeat until `qa_gate check` exits 0 (waive the
  chara_99_01_3_000 sheets: stub file, see (B)); then textcover, inkbox, stress saves (phase-8 done-when).
  `warp_all.py` needs `--rom build/seitokai_en.nds`: its default is the JP ROM.
  **Next:** (0) finish/review the last graphics groups; (1) fix (A) rotated text, (B), (C); (2) rebuild, full re-tour
  on the final build in foreground chunks (`timeout 580 python -X utf8 tools/tour.py -j 2 --resume`; the build
  changed, so every scene re-runs), check the logs' ROT keys against #700/#995, `qa_gate init`, `vqa_run.py`
  (re-review changed sheets), fix, repeat until `qa_gate check` exits 0;
  (2) `textcover.py work/qa/tour build/strings.tsv`: add choice-branch runs (A takes the default option) and
  waivers for the rest; (3) graphics redraws by group (`docs/gfx_groups.md`; no nested workers: headless
  `claude -p` agents as in D10 with `docs/graphics-brief.md`, or one group at a time in the main thread; the menu
  group needs the label-centring check in game first); (4) inkbox on choice and centred menu boxes; stress saves;
  menus/screens sheets from warp_all into the gate. Note: the gfx build changes build/seitokai_en.nds, so the gate's
  recorded build hash changes after any graphics rebuild (re-tour or `qa_gate waive` with the reason). Which graphics are
  still Japanese: `docs/gfx_groups.md` (status column). The arm9 epithets (One-Way Street...) were not seen on screen yet: find where
  they draw. Mottos draw in the load-screen ticker (seen, relocated, ok).
  Phase-7 notes: save-slot dates stay "Mo.04 / Wk.2" (34 px field; D4 flagged cut; relocation now allows longer
  strings if phase 8 widens the field). The full-width digit and "．" glyph tables stay (keep_jp.txt): check that
  numbers drawn from them don't look too wide.
  Any line changed now costs its chapter its story verdict (re-run `chapters.py`, `qa_gate init`, re-review that chapter).
- **Phase-7 review follow-up (2026-12-10, harness review `phase7.md`):** banner title inserted (all 6 slots of the
  cartridge banner and `_Data/Banner/Student.bnr`, CRC16 recomputed, D14); `insert.apply` now fails when a source
  writes fewer entries than have text (20325 written). `even()` now pads arm9 strings too (58 relocated);
  "Initializing backup memory..." checked in game (not drawn by DrawText; docs/re/fonts.md). ROM check also compares
  the header (outside ndspy's layout fields), banner (outside title slots + CRC), both overlay tables, and scans
  overlays for pointers at or into moved strings; arena-lo is the only deduped write. The pre-commit `check.py` now
  runs the ROM check (fast test) and the box gate. Lint: stub last lines, blank edges and `%d` counted as codes,
  waivers in `script/lint_waive.txt` (9 orphaned last lines are in docs/polish.md). Build sha1 6f1036ef...
- **Phase-6 review follow-up (2026-12-10, harness review `phase6.md`):** the 196 translator NEW TERM reports are
  merged: 36 recurring terms are new lint-enforced glossary rows, the rest are under "Decisions from earlier batches".
  The translator brief has reviewer lessons, and both reviewer briefs now say a voice finding is never Minor. D13 sets
  who says "Ufufu"; D8 is back in order. `tools/fix_run.py FINDINGS.tsv --tag T` applies controller findings line by
  line (fixer, merge, re-check per chapter). Run `p6r` (`work/qa/story/p6r_findings.tsv`, 157 findings, 147 ids,
  33 chapters) fixed the term drift (全時空, どんと、たっち、みー, やれやれだぜ, 捏造イクナイ, closing call, 攻略対象,
  Theme/003:0121), 64 of Mafuyu's 66 "I" lines (the other 2 are an idiom and a quote), 54 voice lines from polish.md
  rated Important, Meguru's laugh, and Zenki's "Sugisaki-kun" (Chara/31:0240, Week/026:0124). The re-checks flagged
  4 lines, fixed by hand. Story gate 42/42 current, `check.py` 0 problems.
  polish.md: 55 lines ticked, 6 duplicates merged, 652 open (UNSURE triage and the rest of the Zenki lines were added).
  work/tl outputs were re-synced to script/ first: D12 had been edited in script/ only, so a merge would have
  reverted it. `review_run.py` now passes each batch's UNSURE notes to its reviewer.
  **D4 cuts for the end-of-run report** (shortened to fit, from UNSURE triage): Chara/16:0245.c0-c2 ("...apart" without
  "from you", 1 px over 168), Chara/26:0189 "vice president" (kept full; check), Chara/33:0188.c0-c2, Chara/34:0085
  ("bewitching" without "beauty"), Other/Room/1004_99:0032.c1 and 0080.c2, Theme/002/099:0069.c2, Theme/007
  0036/0063/0378 (rows of dots), save-slot dates "Mo./Wk." (phase 7).
- **Phase 6 pipeline (2026-12-09):** `glossary.md` (names, terms; lint-enforced), `docs/synopsis.md`,
  `docs/style-reference.md` (voices + prologue pilot pairs), `docs/translator-brief.md`, `docs/reviewer-brief.md`.
  Name plates done by hand (D9: given names). `tools/batches.py split` made b001-b137 in `work/tl/` (gitignored:
  the merged English in `script/` is what counts); `batches.py fit GROUP "text"` = dry-run px per line.
  Translators: `tools/tl_run.py [-j 6 --per 4]` (headless `claude -p` sessions, D10; logs `work/tl/logs/`; re-run it
  to redo anything not passing). Review: `tools/review_run.py [-j 4 --per 4]` (review agent per D8, report
  `work/qa/review/<b>.md`, then a fixer session for Critical/Important, Minors to `docs/polish.md`; state
  `work/qa/review/state.tsv`). Then `batches.py merge <b..>` into `script/` and commit. Then the story pass:
  `tools/chapters.py` -> `work/qa/story/chapters/`, `qa_gate.py init work/qa/story/manifest.tsv ...`, one review per
  chapter (`docs/` has no story brief yet: use `$SKILL/assets/story-reviewer-brief.md`).
  **Batches done (2026-12-09, run 2):** all 137 batches pass check, are reviewed (approved/fixed, state
  `work/qa/review/state.tsv`) and merged; `chapters.py` reports 0 entries without English. Memory was fine at
  3 translators + 2 reviewers. b007 needed D11 (Book "Council Room N") and a check change: name-plate ids skip the
  "JP term present" glossary rule (D9 given names; Avoid spellings still apply).
  **Story pass:** `tools/story_run.py [-j 4]` (brief `docs/story-reviewer-brief.md`): review per chapter ->
  `work/qa/story/reports/`, fixer on work/tl + merge + `chapters.py` + `qa_gate init`, read-only re-check ->
  `work/qa/story/verdicts/<ch>.fix.tsv`. Re-run resumes. Gate: `qa_gate.py check work/qa/story/manifest.tsv
  work/qa/story/verdicts`.
  Story run 2 (2026-12-09, `-j 2`): all 42 chapters reviewed; 31 `ok` (current verdicts). 11 had Critical/Important
  findings and were fixed (no FIX FAILED): chara_kurimu, chara_mafuyu, chara_magiru, chara_minatsu, room06_1, room09_1,
  room12, theme001, theme006, theme008, week_1 (batches b009 b010 b018 b022 b023 b027 b050 b057 b059 b075 b077 b098
  b107 b108 b110 b111; 23 lines, mostly Mafuyu's third-person speech, "Big Sis", "serious" for 本気). The run's merge
  failed (story_run passed no `--overwrite`; fixed now, and a failed merge now stops the run); merged by hand,
  `chapters.py` + `qa_gate init` re-run, `check.py` green. Claude Code then killed the run for low system memory
  during the re-checks. Reviewer Minors went to `docs/polish.md`.
  The 11 re-checks then finished (all `fixed`, `work/qa/story/verdicts/<ch>.fix.tsv`); D12 (Mafuyu says "Big Sis")
  applied across the script and committed 2026-12-10.
  work/ is gitignored: if work/tl is lost, `batches.py split` re-batches whatever has no English in script/.
  Last builds 2026-12-10: `build/seitokai_en.nds` (all English, sha1 c7e30ce9..., smoke ok, rom check ok),
  `build/seitokai_marker.nds` (rom check ok). arm9 relocation and the ROM check: docs/re/text-locations.md §Free space.
- **Done:**
  - Step 0: DeSmuME QA fork `qa-3` in `tools/desmume/desmume-qa/`, guard hook, pre-commit runs `tools/check.py`,
    `rom.sha1`, AGENTS.md. Smoke and scripted input work.
  - Phase 1 recon: `docs/re/` (rom, script, text-locations, fonts, graphics + `graphics_survey.tsv`). Text is
    Shift-JIS in `_Data/Script/**.dat` bytecode (op 0x03 Msg); the loader parses files into command objects, so
    strings can change length with no pointer fixes. 19 MiB free at the ROM end.
  - Phase 2 debug tool (`tools/debug/`, RAM map in `docs/re/state.md`):
    - `warp.lua` + `scenes.tsv` (263 scenes; `secret_open` added and checked 2026-12-09, generated by `make_scenes.py`): every script file (week, room, theme,
      chara: the game is made to load it in place of Week/000 after New Game, with the week card showing its date;
      the loaded file's header id is checked against the TSV), every trial stage, the map screen of every week with
      rooms, title (plain / with save + extras unlocked), first-boot save formatting, options, gallery, book (5 tabs),
      staff roll, status/Harem Vision, the in-game X menu and each item (save, load, Harem Vision, nicknames + an open
      nickname card, options), load screen with a filled slot.
    - `warp_all.py`: all scenes from a cold boot, proof shot each (`work/qa/warp_all/proof/<scene>.png`, sheets),
      exit 1 on a miss. Last full run 2026-12-09, original ROM: **262/262 ok** (every script scene's loaded id matched;
      a few script proofs are black because the script opens on a long fade: the id check is the proof there).
    - `save.py` (+ `save_layout.md`): edits month/week, character levels, any play-data byte of a slot and fixes the
      slot checksum (byte sum at P+0x50C); `tests/test_save.py -m slow` loads an edited save in game (LOAD_OK 10/3).
      Fixtures (gitignored, the hook refuses `.dsv`): `work/saves/blank.dsv` (formatted empty), `slot1_0402.dsv`
      (slot 1 on the 4/2 map); regenerate both with `python -X utf8 tools/debug/make_saves.py`.
    - `tools/opnames.py`: all 204 opcodes and 23 proc ids named from RTTI (head start for phase 4).
  - Phase 3 identity build: `tools/build.py` (ndspy unpack -> `apply_edits()` (empty) -> repack, restore
    `orig[0x1000:0x1004]`, pad 0xFF to 128 MiB); `--identity` writes `build/identity.nds` and checks it.
    `tests/test_build.py`: byte-identical, also with every file written back; arm9 BLZ recompress is not byte-exact
    but decodes to the same code (docs/re/rom.md). No nested archives to roundtrip.
  - Phase 4 extract: `tools/script.py` (script parser/writer + Shift-JIS codec: `[n]` = 1B 01, `[c:XX]` = other
    1B codes, `[$XX]` = raw byte), `tools/script_emu.py` (the game's own parse methods in unicorn = layout oracle),
    `tools/datafiles.py` (CharaName, Book x5, proposal_str, arm9 strings, banner), `tools/extract.py` ->
    `script/**.json`: 223 files, 20,337 strings, 468,876 chars (19,187 script strings incl. 53 name overrides and 642
    choices; 39 name plates; 1,004 book; 28 proposal; 98 arm9; banner). Tests: `tests/test_script.py` (240 files
    byte-exact, command offsets = game parser's, codec, length changes, pack sizes), `tests/test_extract.py` (JSON jp =
    ROM, data files byte-exact + length changes, coverage of arm9/overlay/every NitroFS file). Docs: `docs/re/script.md`,
    `opcodes.md`, `text-locations.md`.
  - Phase 5 so far: `tools/insert.py` (script/**.json -> ROM: scripts via `script.build_file`, data files via
    `datafiles.FILES`, arm9 in place up to `bytes`; banner not yet), wired into `build.py` (`--marker`, `--qa ID=TEXT`,
    `--out`). Marker build: each entry starts with full-width `＃<n>` (rest of the JP kept, so boxes keep
    their size); `work/marker_ids.tsv` maps n -> id (written by `--marker`). `tools/nftr.py` (NFTR read/patch).
    `tests/test_insert.py`. No auto-wrap; line breaks are only the stored `[n]`.
  - **Font/VWF decision: proportional VWF, done and verified in game** (`docs/re/fonts.md` §VWF; torture line
    `work/qa/spike5/zoom.png`). `tools/font.py` (ASCII CWDH = ink width + 1, space 3, "`" = zero-width pad),
    `tools/vwf.py` (hook: the Msg layout counts columns in pixels; code + width tables in a new arm9 autoload block
    at 0x0217BDC0, arena-lo raised), `insert.even()` (pads text to the engine's 2-byte units; applied to script and
    data-file strings, **not yet to arm9 strings**). Both run on every non-identity build. 45-char pangram fits one
    line. Probe `tools/lua/drawlog.lua` logs every NNS DrawText call (x, y, string).
  - Phase 5 width gate so far (2026-12-09): `tools/groups.py` -> `work/text.tsv` (20,325 strings in 21 groups; arm9
    digits ０-９, ．, ☆ excluded as not text: `groups.NOT_TEXT`); `build.py --ruler` -> `build/seitokai_ruler.nds`
    (every string = `insert.RULER` "A23456789B2345..": 6 px a char in Font1212, 5 in Font1010; msg-type groups get
    4 lines, arm9 strings cut to their byte budget, `date` format strings kept); `tools/inkx.py SHOT x,y,w,h` (ink
    extent + text lines of a rect: read the clip x off a ruler shot); `tools/lint.py` (px/lines/bytes per group from
    the note of `docs/boxes.tsv`, run by check.py; "no English yet" until phase 6); `tests/test_groups.py`.
    **Measured** (`docs/boxes.tsv`, shots `docs/boxes/`): `msg` px=228 lines=3 (text x=19, the text is NOT clipped at
    the frame: it runs on to the screen edge), `name` + `nameplate` px=84 (plate green x 10..95, centred by bytes).
    2026-12-09 (second session): msgex + trial_msg px=228 lines=3 (same layout as msg), choice px=168, the five book
    fields px=96 (one screen, rows 1-5), dialog px=228 (1-line bar; lines 2+ fall below it), unlock px=180 (window
    width is a code immediate), nickname/newgame px=104 + date px=34 (save-slot card; the 自称 field and nickname
    cards are graphics), motto px=432 (scrolling ticker), banner stored 32. choice_label = GUESS (log speaker name,
    nameplate budget; the log viewer was not found). Every row's note says where and how it was measured.
    New tools: warp scene `secret_open` (proc 12 with state 6 forced: the unlock notices), `tools/lua/dialogruler.lua`
    (points the first-boot dialog at a ruler string). RE notes for both: `docs/re/state.md`.
  - Phase 5 close (2026-12-09, third session): theme selector reached and measured. `proposal_slogan` px=174 (list,
    4 rows, scrolls), `proposal_aside` px=228 (one line per string; a record holds 1-2 lines and
    `datafiles.proposal_rebuild` keeps each record's line count). Warp scenes `theme_select` (4/2) and
    `theme_select_all` (Room/0603_00, proposals 1-10); warp.lua `props=` / `select=`; probe `tools/lua/themelog.lua`;
    RE in `docs/re/state.md` §Theme select (proposal states at play +0x450). Codec fix: `1B 14 1B xx` is one code, so
    the two "4-line" msg strings were 3 lines with `[c:14][c:01]` (`docs/re/script.md`). Marker tour of 29 screen
    scenes (`warp_all.py --rom build/seitokai_marker.nds`): markers show in every text box; the Japanese left on
    screen is graphics already in `docs/re/graphics_survey.tsv`.
- **Next (phase 6):** translate in batches per `references/translation.md` (glossary.md, decisions D1-D8), with the
  limits from `docs/boxes.tsv` (`tools/lint.py` checks px/lines/bytes per group). Tell translators: proposal asides
  keep the JP line count per record (1 or 2 strings); `[c:14][c:xx]` codes stay with their text.
  Carried to phase 7 (insertion): arm9 relocation for strings over their `bytes` budget (mottos/dialogs will be
  longer in English; free RAM: the VWF autoload block can grow), `insert.even()` for arm9 strings, banner title,
  an English-width marker build (`#n` + filler at each group's width) toured before the full insert.
  Speaker 0 lines in Trial packs are probably the heroine (guess; check in the marker build).
  Phase 8 rechecks from the gate: the Book value and slot-card centring with real English, choice_label's real box
  (find the message log viewer), the unlock windows' widths (code immediates), newgame on a cleared save.
- **Debug-tool gaps (add when a later phase needs them):** trial game over (`GameOver_00/01`) has no scene (needs the
  trial's fail state); gallery/杉崎チャプター entries are empty on a fresh save (unlock flags not mapped, nor where the
  G+0x480C block sits in the EEPROM); each ending's staff roll uses ending=0 only (G+0x5401, **guess**); week scripts
  chained from a chapter start get that chapter's date on the card (approximate). Week/031 and Chara/98/00_3_000
  are dispatchers and land on Week/028 (var 0x38 = 0); Week/029, 030 have their own scenes.
- **Open bugs:** none.
- **Waiting on the user:** nothing (D1-D8 in docs/decisions.md). Long emulator jobs: run them in the foreground in
  chunks of under 10 min with `--resume`, because Claude Code kills idle background jobs when RAM is low. Non-blocking: the leftover Strike Witches / Doki Majo
  title files in `MainTitle/` look unused; plan is to leave them.
