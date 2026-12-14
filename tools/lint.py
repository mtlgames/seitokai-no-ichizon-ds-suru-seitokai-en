"""lint.py: pixel-width lint of the English text (tools/check.py runs it; exit 1 on any error).

    python -X utf8 tools/lint.py

Every English string ("en" in script/**.json) is checked against its text group's budget in docs/boxes.tsv
(groups: tools/groups.py). Budgets are key=value words in the note column:
  px=N      pixel budget per line: the sum of the shipped font's advances (tools/font.py tighten) of the line
  lines=N   most lines per box (stored [n] breaks)
  font=1212 | 1010 | rot   which font draws the group (default 1212); full-width characters advance 12 / 10 px;
            rot = Font1010ROT90 (sideways trial text), advances as tools/font.py tightens it (ink rows + 1)
  bytes=N   most bytes per line (Msg line buffer: 54, docs/re/fonts.md)
Errors: a line over px or bytes, a string over lines, an [n] count that breaks the 2-byte layout (insert.even pads
it, so only widths are checked here). A group with English but no budget is an error too: measure it first
(docs/boxes.tsv, $SKILL/scripts/boxes.py).
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

BOXES = ROOT / "docs" / "boxes.tsv"
FONT_FILES = {"1212": ("_Data/font/Font1212.NFTR", 12), "1010": ("_Data/font/Font1010.NFTR", 10),
              "rot": ("_Data/font/Font1010ROT90.NFTR", 10)}  # rot: sideways text, advance along the rows
TOKEN = re.compile(r"\[(n|c:[0-9A-Fa-f]{2}|\$[0-9A-Fa-f]{2})\]")


def budgets(path=BOXES):
    """{group: {key: value}} from the note column of docs/boxes.tsv"""
    out = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.reader((ln for ln in f if ln.strip() and not ln.startswith("#")), delimiter="\t",
                              quoting=csv.QUOTE_NONE):
            if row[0] == "group":
                continue
            kv = dict(w.split("=", 1) for w in row[4].split() if re.fullmatch(r"[a-z]+=\w+", w)) if len(row) > 4 else {}
            if row[1] == "stored":  # not drawn by the game's fonts: characters per stored line
                kv["chars"] = row[2]
            out[row[0]] = kv
    return out


def advance_tables(rom):
    """{font key: (advance per ASCII/katakana byte, full-width advance)} from the font as shipped"""
    import font
    from nftr import NFTR
    out = {}
    for key, (name, full) in FONT_FILES.items():
        f = NFTR(rom.getFileByName(name))
        font.tighten(f, rotated=key == "rot", letters=name == font.LETTERS_FONT)
        adv = {}
        for c in list(range(0x20, 0x7F)) + list(range(0xA1, 0xE0)):
            g = f.cmap.get(c)
            if g is not None:
                adv[c] = f.width(g)[2]
        out[key] = (adv, full)
    return out


def line_px(line, table):
    import script as sc
    adv, full = table
    b = sc.encode(TOKEN.sub("", line))
    px, i = 0, 0
    while i < len(b):
        c = b[i]
        if 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC:
            px, i = px + full, i + 2
        else:
            px, i = px + adv.get(c, 0), i + 1
    return px


def check(rows, bud, tables):
    import script as sc
    errors, unmeasured = [], {}
    for i, grp, jp, en in rows:
        if not en:
            continue
        b = bud.get(grp)
        if b is not None and "chars" in b:
            errors += [f"{i} [{grp}]: {len(ln)} chars > {b['chars']}: {ln}"
                       for ln in en.replace("[n]", "\n").split("\n") if len(ln) > int(b["chars"])]
            continue
        if b is None or "px" not in b:
            unmeasured.setdefault(grp, []).append(i)
            continue
        table = tables[b.get("font", "1212")]
        lines = en.split("[n]")
        if "lines" in b and len(lines) > int(b["lines"]):
            errors.append(f"{i} [{grp}]: {len(lines)} lines > {b['lines']}")
        for ln in lines:
            px = line_px(ln, table)
            if px > int(b["px"]):
                errors.append(f"{i} [{grp}]: {px} px > {b['px']}: {ln}")
            if "bytes" in b and len(sc.encode(ln)) > int(b["bytes"]):
                errors.append(f"{i} [{grp}]: {len(sc.encode(ln))} bytes > {b['bytes']}: {ln}")
    for grp, ids in unmeasured.items():
        errors.append(f"group {grp}: {len(ids)} English strings but no px budget in docs/boxes.tsv (e.g. {ids[0]})")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.parse_args()
    import extract
    import groups
    rom = extract.load_rom()
    rows = groups.rows(rom)
    if not any(r[3] for r in rows):
        print("lint: no English yet")
        return 0
    errors = check(rows, budgets(), advance_tables(rom))
    for e in errors:
        print(e)
    print(f"lint: {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
