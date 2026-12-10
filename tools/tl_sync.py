"""tl_sync.py: copy script/ English back into work/tl/*.out.tsv where they differ (script/ is the truth).

    python -X utf8 tools/tl_sync.py [--write]

Lines fixed straight in script/ (visual-QA rewraps, hand fixes) leave the batch outputs stale, and a later
`batches.py merge --overwrite` (tools/fix_run.py, story_run.py) would revert them. Run this before any fixer run.
Without --write it only lists the differences. work/tl is gitignored work data; each rewritten row keeps its two
columns (asserted).
"""
import glob
import json
import sys
from pathlib import Path


def script_en():
    en = {}
    for p in glob.glob("script/**/*.json", recursive=True):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        if isinstance(d, dict) and "entries" in d:
            for e in d["entries"]:
                if e.get("en"):
                    en[e["id"]] = e["en"]
    return en


def main():
    write = "--write" in sys.argv[1:]
    en = script_en()
    total = 0
    for p in sorted(glob.glob("work/tl/b*.out.tsv")):
        path = Path(p)
        lines = path.read_text(encoding="utf-8").split("\n")
        changed = 0
        for k, line in enumerate(lines):
            if "\t" not in line:
                continue
            i, t = line.split("\t", 1)
            if i in en and en[i] != t:
                print(f"{path.name}\t{i}\t{t}\t->\t{en[i]}")
                lines[k] = f"{i}\t{en[i]}"
                assert lines[k].count("\t") == 1, lines[k]
                changed += 1
        if changed and write:
            path.write_text("\n".join(lines), encoding="utf-8")
        total += changed
    print(f"{total} rows differ" + (" (written)" if write else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
