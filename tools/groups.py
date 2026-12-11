"""groups.py: which box each string is drawn in (its text group), for the width gate and the pixel lint.

    python -X utf8 tools/groups.py            # -> work/text.tsv (id, group, jp, en), one row per string
    python -X utf8 tools/groups.py --stats    # strings per group

A group is one box: a window type, a menu field, a list column. docs/boxes.tsv holds one row per group (measured in
game, with a shot); $SKILL/scripts/boxes.py work/text.tsv docs/boxes.tsv checks that every group has one, and
tools/lint.py checks every English line against its group's pixel budget.

Groups (docs/boxes.tsv has the measurements and where each one is drawn):
  msg                 op 03 Msg text (Trial/ packs: the four trial_* groups below)
  trial_msg           unit #700 of an upright trial pack: green window on the bottom screen
  trial_band          other units of an upright trial pack: purple band across the top screen
  trial_green         unit #700 of a sideways pack (ROT_PACKS): green box down the bottom screen's left edge
  trial_rot           other units of a sideways pack: purple band down the top screen's left edge
  msgex               op A9 MsgEx text (inner voice lines)
  name                op 03 Msg speaker-name override (drawn in the name plate)
  choice              op 2F Choice options
  nameplate           AdvTalk/CharaName.dat
  book_chara, book_face, book_voice, book_bgm, book_bg     Book/book0N_*.bin list fields
  proposal_slogan, proposal_aside                          Proposal/proposal_str.bin (record 0 / record 1)
  dialog              arm9 save/load/settings error and formatting messages
  unlock              arm9 "... added" notices
  nickname            arm9 20 four-kanji nicknames
  motto               arm9 50 Kurimu mottos
  newgame             arm9 "New ☆ Game" label
  date                arm9 %d月 / %d週 formats
  choice_label        arm9 選択肢 (choice log label)
  banner              banner title
Not text (left out of text.tsv, never translated): arm9 digits ０-９, ．, ☆ (glyphs the game builds numbers and
marks from; see NOT_TEXT).
"""
import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import datafiles  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import script as sc  # noqa: E402

OUT = ROOT / "work" / "text.tsv"

BOOK = {"book01_chara": "book_chara", "book02_face": "book_face", "book03_voice": "book_voice",
        "book04_bgm": "book_bgm", "book05_bg": "book_bg"}

# arm9 string offset -> group (offsets from script/arm9.json)
ARM9 = {}
for _o in (0x0B1CF8, 0x0B1D40, 0x0B1DE0, 0x0B20EC, 0x0B249C, 0x0B24E4, 0x0BD440, 0x0BED70, 0x0BEDB8, 0x0BEE00,
           0x0BEE48):
    ARM9[_o] = "dialog"
ARM9[0x0B2458] = ARM9[0x0B2478] = "unlock"
ARM9[0x0BABA4] = "choice_label"
ARM9[0x0BEE90] = ARM9[0x0BEE9C] = "newgame"
ARM9[0x0BEEA8] = ARM9[0x0BEEB0] = ARM9[0x0BEEB8] = "date"
NOT_TEXT = {0x0B1D64, 0x0BEEC0} | set(range(0x0B9E1C, 0x0B9E44, 4))
NICKNAMES = (0x0BDCF0, 0x0BDDD4)
MOTTOS = (0x0BDDFC, 0x0BE7BC)


def arm9_group(off):
    if off in NOT_TEXT:
        return None
    if off in ARM9:
        return ARM9[off]
    if NICKNAMES[0] <= off <= NICKNAMES[1]:
        return "nickname"
    if MOTTOS[0] <= off <= MOTTOS[1]:
        return "motto"
    raise KeyError(f"arm9:{off:06X} has no group: add it to groups.ARM9")


# Trial packs drawn sideways (hold the DS sideways, Font1010ROT90): every line of these packs draws rotated, found
# from the textlog ROT keys of the trial cover runs (work/qa/cover/trial: the other packs log no ROT line at all).
ROT_PACKS = {f"Trial/PackScript{n:02d}" for n in (1, 3, 5, 10, 13, 17, 19, 20, 21, 22)}


def trial_group(base, idx):
    """Unit #700 (the talk before and after the touching) = the green window on the bottom screen, the other units
    = the purple band on the top screen; sideways in ROT_PACKS packs."""
    if base in ROT_PACKS:
        return "trial_green" if idx == 700 else "trial_rot"
    return "trial_msg" if idx == 700 else "trial_band"


def script_groups(rom):
    """{entry id: group} for every script string, numbered as extract.script_entries numbers them"""
    out = {}
    for path, data in extract.nitro_files(rom, "_Data/Script/").items():
        if not path.endswith(".dat"):
            continue
        base = path[len("_Data/Script/"):].rsplit(".", 1)[0]
        trial = base.startswith("Trial/")
        for idx, s in sc.parse_file(path, data):
            uid = base if idx is None else f"{base}#{idx}"
            for n, (op, parts) in enumerate(s.cmds):
                k = 0
                for p in parts:
                    if not isinstance(p, sc.Str):
                        continue
                    if p.role == "name":
                        out[f"{uid}:{n:04d}.name"] = "name"
                    elif p.role == "choice":
                        out[f"{uid}:{n:04d}.c{k}"] = "choice"
                        k += 1
                    elif op == 0xA9:
                        out[f"{uid}:{n:04d}"] = "msgex"
                    elif op in (sc.MSG, sc.MSG2):
                        out[f"{uid}:{n:04d}"] = trial_group(base, idx) if trial else "msg"
                    else:
                        raise KeyError(f"{uid}:{n:04d}: text in op {op:#x} has no group")
    return out


def proposal_groups(rom):
    """{entry id: group}: record 0 of each proposal = slogan, record 1 = Ken's aside"""
    out, k = {}, 0
    strings = datafiles.proposal_groups(rom.getFileByName("_Data/Proposal/proposal_str.bin"))
    w = len(str(sum(len(r) for g in strings for r in g) - 1))
    for g in strings:
        for ri, rec in enumerate(g):
            for _ in rec:
                out[f"proposal_str:{k:0{w}d}"] = "proposal_slogan" if ri == 0 else "proposal_aside"
                k += 1
    return out


def rows(rom=None, docs=None):
    """[(id, group, jp, en)] for every text string, in script/ order"""
    rom = rom or extract.load_rom()
    docs = docs if docs is not None else insert.load_docs()
    g = script_groups(rom)
    g.update(proposal_groups(rom))
    out = []
    for source, ents in docs:
        for e in ents:
            i = e["id"]
            if i in g:
                grp = g[i]
            elif source == "arm9":
                grp = arm9_group(int(i[5:], 16))
            elif source == "banner":
                grp = "banner"
            elif source.endswith("CharaName.dat"):
                grp = "nameplate"
            elif i.split(":")[0] in BOOK:
                grp = BOOK[i.split(":")[0]]
            else:
                raise KeyError(f"{i} ({source}) has no group")
            if grp:
                out.append((i, grp, e["jp"], e.get("en", "")))
    return out


def tsv_field(s):
    return s.replace("\t", " ").replace("[n]", "\\n").replace("\n", "\\n")


def write(path, rs):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# id\tgroup\tjp\ten\n")  # commented: boxes.py reads every other line as a string
        for r in rs:
            f.write("\t".join(tsv_field(x) for x in r) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--stats", action="store_true")
    a = ap.parse_args()
    rs = rows()
    if a.stats:
        for grp, n in sorted(collections.Counter(r[1] for r in rs).items()):
            print(f"{grp}\t{n}")
        return
    write(a.out, rs)
    print(f"{a.out}: {len(rs)} strings")


if __name__ == "__main__":
    main()
