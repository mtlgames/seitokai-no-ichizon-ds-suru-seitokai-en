"""make_scenes.py: write tools/debug/scenes.tsv, the warp scene list (one row per script file plus the screens).

    python -X utf8 tools/debug/make_scenes.py [--check]
Script rows carry the file's header id (id=0x...), which warp.lua compares with what the game loaded. Hand-made rows
(screens, procs) live in EXTRA below; edit them here, not in the TSV. --check exits 1 if the TSV is out of date."""
import struct
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from nds_ls import ROM, walk  # noqa: E402

OUT = ROOT / "tools/debug/scenes.tsv"

# Week scripts are started either by CProcWeekStart from _Data/Week/week_start_adv_data.bin (chapter starts: script
# 0 on 4/1, 1 on 6/2, 5 on 7/4, 11 on 10/1, 17 on 11/2, 20 on 12/3) or chained from those by ChangeWeekScript (op 91).
# A chained script gets its chapter start's date here: the card shows that week (approximate for branches).
CHAPTER_START = [(0, 4, 1), (1, 6, 2), (5, 7, 4), (11, 10, 1), (17, 11, 2), (20, 12, 3)]

# Screens reached by switching proc from the title menu (proc ids: docs/re/state.md).
EXTRA = [
    ("title", "title", "", "title menu (はじめから / オプション with no save)"),
    ("title_full", "title", "unlock=1 sav=slot1_0402", "title menu with a save and both extras unlocked"),
    ("load_slot", "proc", "id=10 sav=slot1_0402", "load screen with slot 1 filled (4/2)"),
    ("backup_init", "boot", "at=400 sav=none", "first boot with no save file: the game formats it (message box)"),
    ("newgame", "newgame", "", "New Game as the game starts it: status screen, 4/1 card, Week/000"),
    ("option", "proc", "id=14", "CProcOption (options screen)"),
    ("gallery", "proc", "id=19", "CProcGallery"),
    ("book", "proc", "id=20", "CProcBook (character/voice/BGM/background book)"),
    ("staffroll", "proc", "id=13 ending=0", "CProcStaffRoll (credits), ending 0"),
    ("load", "proc", "id=10", "CProcTitleDataLoad (load screen from the title)"),
    ("secret_open", "proc", "id=12 secret=3",
     "CProcSystemSave with both unlock notices (杉崎チャプター / 碧陽美少女ファイルが追加されました)"),
    ("menu", "date", "month=4 week=2 menu=-1", "in-game menu (X on the map)"),
    ("menu_save", "date", "month=4 week=2 menu=0", "menu > セーブ"),
    ("menu_load", "date", "month=4 week=2 menu=1", "menu > ロード"),
    ("menu_harem", "date", "month=4 week=2 menu=2", "menu > ハーレムビジョン"),
    ("menu_nickname", "date", "month=4 week=2 menu=3", "menu > 二つ名 (nickname cards)"),
    ("menu_option", "date", "month=4 week=2 menu=4", "menu > オプション"),
    # Switching straight to procs 7, 9, 12, 21, 22 in game leaves the top screen as garbage (VRAM not set up the
    # way the menu does): use the menu_* scenes. Status (18) switches cleanly.
    ("status", "proc", "id=18 ng=1", "CProcStatus (status screen / Harem Vision, in game)"),
    # Theme selector (op 7B in Room/0402_05 cmd 213): lists only open proposals (play +0x450, docs/re/state.md)
    ("theme_select", "script", "type=room idx=5 month=4 week=2 id=0x134 props=1 select=30",
     "theme selector (議題を提案してみる) with proposal 0 open, as on 4/2"),
    ("theme_select_all", "script", "type=room idx=0 month=6 week=3 id=0x25d props=21111111111 select=30",
     "theme selector in Room/0603_00 with proposals 1-10 open (6/3: proposal_data.bin allows all)"),
]
# The map screen (CProcAdvMapMove, proc 5) of every week that has room scripts: New Game started on that week.
# List screens opened on an entry (keys= runs after landing; tools/debug/warp.lua).
BOOK_TABS = ["character", "face", "voice", "sound", "scene"]
EXTRA += [(f"book_{t}", "proc", "id=20 keys=" + ",".join(["120:-"] + ["8:down,30:-"] * i + ["8:a,200:-,8:a,200:-"]),
           f"Book > tab {i} ({t}) with its entry list") for i, t in enumerate(BOOK_TABS)]
EXTRA += [("gallery_entry", "proc", "id=19 keys=120:-,8:a,200:-,8:a,200:-",
           "Gallery (杉崎チャプター) after A: empty on a fresh save; needs unlock flags (not mapped yet)"),
          ("nickname_entry", "date", "month=4 week=2 keys=200:-,8:x,90:-,8:down,40:-,8:down,40:-,8:down,40:-,"
           "8:a,200:-,8:a,200:-", "menu > 二つ名, first card opened")]
MAP_WEEKS = ["0402", "0403", "0404", "0501", "0502", "0503", "0504", "0601", "0603", "0604", "0701", "0702", "0703",
             "0901", "0902", "0903", "0904", "1002", "1003", "1004", "1101", "1104", "1201", "1202"]
EXTRA += [(f"map_{mw}", "date", f"month={int(mw[:2])} week={int(mw[2:])}", f"map screen, {int(mw[:2])}/{int(mw[2:])}")
          for mw in MAP_WEEKS]


# Scripts that only dispatch (Switch on var 0x38 -> ChangeWeekScript 28/29/30, no text): expected id = Week/028's.
DISPATCH = {"_Data/Script/Other/Week/031.dat": 0x4F2, "_Data/Script/Chara/98/00_3_000.dat": 0x4F2}


def week_date(i):
    m, w = 4, 1
    for start, mm, ww in CHAPTER_START:
        if i >= start:
            m, w = mm, ww
    return m, w


def rows():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    out = [(n, k, p, note) for n, k, p, note in EXTRA]
    for fid, path in walk(rom.filenames):
        if not path.startswith("_Data/Script/"):
            continue
        data = rom.files[fid]
        sid = struct.unpack_from("<I", data)[0]
        rel = path[len("_Data/Script/"):-len(".dat")]
        parts = rel.split("/")
        if parts[0] == "Trial":    # pack format, loaded by CProcTrial (stage = G+0x5160)
            n = int(parts[1][len("PackScript"):])
            out.append((f"trial_{n:02d}", "proc", f"id=6 trial={n}", path))
            continue
        if sid >= 0x1000:          # Extra/ stubs (FF FF FF FF): no text
            continue
        if path in DISPATCH:       # switch on var 0x38 -> ChangeWeekScript; with the var at 0 it loads Week/028
            sid, path = DISPATCH[path], path + " (dispatcher: lands on Week/028)"
        if parts[:2] == ["Other", "Week"]:
            i = int(parts[2])
            m, w = week_date(i)
            out.append((f"week_{i:03d}", "script", f"type=week idx={i} month={m} week={w} id={sid:#x}", path))
        elif parts[:2] == ["Other", "Room"]:
            mw, idx = parts[2].split("_")
            out.append((f"room_{parts[2]}", "script",
                        f"type=room idx={int(idx)} month={int(mw[:2])} week={int(mw[2:])} id={sid:#x}", path))
        elif parts[0] == "Theme":
            t, i = int(parts[1]), int(parts[2])
            out.append((f"theme_{t:03d}_{i:03d}", "script", f"type=theme theme={t} idx={i} id={sid:#x}", path))
        elif parts[0] == "Chara":
            c = int(parts[1])
            a, b, i = (int(x) for x in parts[2].split("_"))
            out.append((f"chara_{c:02d}_{parts[2]}", "script",
                        f"type=chara chara={c} ca={a} cb={b} idx={i} id={sid:#x}", path))
    return out


def render():
    lines = ["name\tkind\tparams\tnote"] + ["\t".join(r) for r in rows()]
    for ln in lines:
        assert ln.count("\t") == 3, ln
    return "\n".join(lines) + "\n"


def main():
    text = render()
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("scenes.tsv up to date" if ok else "scenes.tsv out of date: run tools/debug/make_scenes.py")
        sys.exit(0 if ok else 1)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {text.count(chr(10)) - 1} scenes")


if __name__ == "__main__":
    main()
