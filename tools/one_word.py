"""one_word.py: one-word last lines that would fit on the line above (phase-8 visual QA finding).

    python -X utf8 tools/groups.py && python -X utf8 tools/one_word.py > work/one_word.tsv

Reads work/text.tsv (tools/groups.py; breaks are a literal \\n). Lists id<TAB>en where the last line is one word,
the line before it does not end a sentence, and prev + " " + last fits the group's px budget (tools/lint.py).
Feed the list to tools/fix_run.py as findings (run tools/tl_sync.py --write first). Count on stderr.
Known keep: Other/Room/1003_02:0120 (a scream split mid-word as the JP splits it).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import extract  # noqa: E402
import lint  # noqa: E402

END = tuple(".!?…)」』”\"~♪")
KEEP = {"Other/Room/1003_02:0120"}


def main():
    bud = lint.budgets()
    tables = lint.advance_tables(extract.load_rom())
    n = 0
    with open("work/text.tsv", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if row[0].startswith("#") or len(row) < 4 or not row[3] or row[0] in KEEP:
                continue
            i, grp, _, en = row[:4]
            b = bud.get(grp)
            if not b or "px" not in b:
                continue
            lines = en.replace("[n]", "\\n").split("\\n")
            if len(lines) < 2:
                continue
            last, prev = lines[-1].strip(), lines[-2].rstrip()
            if " " in last or not last or prev.endswith(END):
                continue
            if lint.line_px(prev + " " + last, tables[b.get("font", "1212")]) <= int(b["px"]):
                print(f"{i}\t{en}")
                n += 1
    print(n, file=sys.stderr)
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
