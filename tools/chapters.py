"""chapters.py: story-pass chapter files (references/translation.md §Review) from the merged English in script/.

    python -X utf8 tools/chapters.py [--max 16000]   -> work/qa/story/chapters/<chapter>.txt

A chapter is a run of script files of one family in story order (Week frame, Room events by month, one Theme, one
heroine's Chara events, Trial packs, system/data text), split when it passes --max JP characters. Each line:
`>> id | speaker | JP` then `   EN`. Files are rewritten every run; re-run `qa_gate.py init` after it.
Exit 1 if any entry in a chapter still has no English.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"
OUT = ROOT / "work/qa/story/chapters"
sys.path.insert(0, str(ROOT / "tools"))
HEROINE = {**{f"{i:02d}": "kurimu" for i in range(0, 6)}, **{f"{i:02d}": "chizuru" for i in range(6, 12)},
           **{f"{i:02d}": "minatsu" for i in range(12, 18)}, **{f"{i:02d}": "mafuyu" for i in range(18, 24)},
           **{f"{i:02d}": "meguru" for i in range(24, 27)}, **{f"{i:02d}": "magiru" for i in range(27, 31)},
           **{f"{i:02d}": "zenki" for i in range(31, 34)}, **{f"{i:02d}": "lilicia" for i in range(34, 37)}}


def family(rel):
    p = rel.split("/")
    if p[0] != "Script":
        return "system"
    if p[1] == "Other" and p[2] == "Week":
        return "week"
    if p[1] == "Other" and p[2] == "Room":
        return "room" + p[3][:2]
    if p[1] == "Theme":
        return "theme" + p[2]
    if p[1] == "Chara":
        return "chara_" + HEROINE.get(p[2], p[2])
    return "trial"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--max", type=int, default=16000)
    a = ap.parse_args()
    import batches
    fams = {}
    for path in sorted(SCRIPT.rglob("*.json")):
        rel = path.relative_to(SCRIPT).with_suffix("").as_posix()
        fams.setdefault(family(rel), []).append(path)
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.txt"):
        old.unlink()
    missing, n = 0, 0
    for fam, paths in fams.items():
        part, chars, lines = 1, 0, []

        def flush():
            nonlocal lines, chars, part, n
            if lines:
                name = f"{fam}_{part}" if part > 1 or chars > a.max else fam
                (OUT / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                n += 1
            lines, chars, part = [], 0, part + 1

        for path in paths:
            doc = json.loads(path.read_text(encoding="utf-8"))
            for e in doc["entries"]:
                if not e.get("jp") or e["id"] not in batches.text_groups():
                    continue
                if chars > a.max:
                    flush()
                lines.append(f">> {e['id']} | {batches.speaker_of(e)} | {e['jp']}")
                lines.append(f"   {e.get('en', '')}")
                chars += len(re.sub(r"\[[^\]]*\]", "", e["jp"]))
                missing += not e.get("en")
        flush()
    print(f"{n} chapter files in {OUT}; {missing} entries without English")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
