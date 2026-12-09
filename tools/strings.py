"""strings.py: build/strings.tsv for text coverage ($SKILL/scripts/textcover.py, references/emulator-qa.md §Text coverage).

    python -X utf8 tools/strings.py [--marker]    # -> build/strings.tsv (id<TAB>hex key), from script/**.json

One line per script string (Msg/MsgEx text and speaker names, Choice options: every id of _Data/Script/**). The key
is key() of the bytes the English build writes (insert.even of the English, or the original when there is none), the
same hash tools/lua/textlog.lua logs from the game's parsed copy, so it follows the build, not ROM addresses. Strings
with identical bytes share a key: showing one counts for all. Data files and arm9 strings are not listed: each of
their text groups has a measured shot in docs/boxes.tsv (boxes.py), and the tours show them.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import insert  # noqa: E402
import script as sc  # noqa: E402

MOD = 2147483647
OUT = ROOT / "build" / "strings.tsv"


def key(b: bytes) -> int:
    """Polynomial hash (x31 mod 2^31-1) over the bytes up to the first NUL, as textlog.lua computes it"""
    h = 0
    for c in b.split(b"\0", 1)[0]:
        h = (h * 31 + c) % MOD
    return h


def rows(docs=None):
    """(id, key, byte length) of every script string"""
    docs = docs if docs is not None else insert.load_docs()
    for source, ents in docs:
        if not source.startswith("_Data/Script/"):
            continue
        for e in ents:
            b = insert.even(sc.encode(e["en"])) if e.get("en") else sc.encode(e["jp"])
            yield e["id"], key(b), len(b)


def main():
    OUT.parent.mkdir(exist_ok=True)
    rs = list(rows())
    OUT.write_text("".join(f"{i}\t{k:X}\n" for i, k, _ in rs), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(rs)} strings, {len({k for _, k, _ in rs})} distinct keys")


if __name__ == "__main__":
    main()
