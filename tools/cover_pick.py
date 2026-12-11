"""cover_pick.py: the fewest coverage-run scene dirs whose sheets show every line the verified tour did not (phase 8:
visual QA of the coverage runs without reviewing all ~10k sheets, most of which repeat lines the tour gate passed).

    python -X utf8 tools/cover_pick.py [--tour work/qa/tour] [--cover work/qa/cover] [--out work/qa/cover/pick.txt]

Reads each run dir's log.txt TEXT keys (tools/lua/textlog.lua), takes the keys of --tour as already reviewed, and
picks dirs greedily (most new keys first, ties: fewer sheets). Writes one dir per line (relative to --cover) and
prints keys / dirs / sheets. Then `qa_gate.py init MANIFEST work/qa/cover --glob` per dir (see --globs)."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def keys(log: Path):
    return {ln.split()[1] for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.startswith("TEXT ") and len(ln.split()) > 1}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tour", default=str(ROOT / "work/qa/tour"))
    ap.add_argument("--cover", default=str(ROOT / "work/qa/cover"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/cover/pick.txt"))
    a = ap.parse_args()
    seen = set()
    for log in Path(a.tour).glob("**/log.txt"):
        seen |= keys(log)
    cover = Path(a.cover)
    runs = {}
    for log in cover.glob("**/log.txt"):
        d = log.parent
        sheets = len(list(d.glob("sheet*.png")))
        if sheets:
            runs[d] = (keys(log) - seen, sheets)
    want = set().union(*(k for k, _ in runs.values())) if runs else set()
    left, pick = set(want), []
    while left:
        d = max(runs, key=lambda r: (len(runs[r][0] & left), -runs[r][1]))
        new = runs[d][0] & left
        if not new:
            break
        pick.append(d)
        left -= new
    Path(a.out).write_text("".join(d.relative_to(cover).as_posix() + "\n" for d in pick), encoding="utf-8")
    print(f"{len(want)} keys beyond the tour, {len(pick)} dirs, {sum(runs[d][1] for d in pick)} sheets "
          f"(of {sum(s for _, s in runs.values())}); {len(left)} keys uncovered -> {a.out}")


if __name__ == "__main__":
    main()
