"""re_grammar.py: from streamlog.lua logs, print each opcode's field-read patterns (sizes) and how often each occurs.

    python -X utf8 tools/re_grammar.py LOG.txt [LOG2.txt ...]
An opcode read is a 1-byte read by OPCODE_LR; the reads after it until the next opcode read are its fields."""
import re
import sys
from collections import Counter, defaultdict

OPCODE_LR = "0207B6DC"
LINE = re.compile(r"pos=(\w+) size=(\d+) lr=(\w+) ?(.*)")


def main():
    pats = defaultdict(Counter)
    example = {}
    for path in sys.argv[1:]:
        cur = None
        fields = []
        for line in open(path, encoding="utf-8"):
            m = LINE.search(line)
            if not m:
                continue
            pos, size, lr, data = m.groups()
            if lr == OPCODE_LR and size == "1":
                if cur is not None:
                    key = " ".join(fields)
                    pats[cur][key] += 1
                    example.setdefault((cur, key), opos)
                cur, fields, opos = data.split()[0], [], pos
            else:
                fields.append(f"{size}@{lr[-4:]}")
        if cur is not None:
            pats[cur][" ".join(fields)] += 1
    for op in sorted(pats, key=lambda x: int(x, 16)):
        for key, n in pats[op].most_common():
            short = re.sub(r"(\d+@\w{4} )\1{3,}", lambda m: f"[{m.group(1).strip()}]* ", key + " ").strip()
            if len(short) > 160:
                short = short[:160] + "..."
            print(f"op {op} x{n:4d} @{example.get((op, key), '?')}: {short}")


if __name__ == "__main__":
    main()
