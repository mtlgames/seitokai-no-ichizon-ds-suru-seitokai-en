"""reach.py: static reachability of script strings (phase 8 text coverage: which unshown lines no branch can reach).

    python -X utf8 tools/reach.py                 # -> work/qa/reach.tsv: id<TAB>why, one row per unreachable string
    python -X utf8 tools/reach.py --gaps FILE     # also: how many ids of FILE (one id per line) are unreachable

Control flow of one script (docs/re/script.md, docs/re/opcodes.md; label bytes checked against every file: each one
names a Label of the same script): execution starts at command 0 and falls through, except
  01 Jump l            -> l only
  02 If a b ...        -> a or b (the result picks +0x1C or +0x20, tools/lua/branchpick.lua), no fall-through
  2F Choice n; l[n]    -> one of l
  31 RandJump n; l[n]  -> one of l
  B8 SetEyeContact     falls through (the default branch plays), then the picked entry's label (entry byte 1)
  73 Switch u8 u16 u8 n; n x {u8 u16 u8 label}   -> an entry's label (byte 3 of each, a label in all 420), or on
                       (always followed by a Label; e.g. Room/0503_00:0694 after the proposal, SetThemeSelect 7B)
Found by checking the model against the tour logs: a line it called dead but the game showed (Room/0402_05:0242 ...)
was behind a Switch. Op 71 Calculate has no field that is always a label.
A string is unreachable when no path from command 0 gets to its command: dead code after a jump before the next
label something targets. Nothing outside a script names its labels (scripts are entered at command 0; trial pack
units by index), so this is complete for in-script branches. Whole scripts nothing loads are not judged here.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import script as sc  # noqa: E402

OUT = ROOT / "work/qa/reach.tsv"


def succ(cmds, i, where):
    """successor command indices of command i"""
    op, parts = cmds[i]
    if op == 0x01:
        targets, fall = [parts[0][0]], False
    elif op == 0x02:
        targets, fall = [parts[0][0], parts[0][1]], False
    elif op in (0x2F, 0x31):
        targets, fall = list(parts[1]), False
    elif op == 0xB8:
        body = parts[1]
        targets, fall = [body[k + 1] for k in range(0, len(body), 3)], True
    elif op == 0x73:
        body = parts[1]
        targets, fall = [body[k + 3] for k in range(0, len(body), 4)], True
    else:
        targets, fall = [], True
    out = [where[t] for t in targets]
    if fall and i + 1 < len(cmds):
        out.append(i + 1)
    return out


def reachable(s):
    where = {parts[0][0]: i for i, (op, parts) in enumerate(s.cmds) if op == 0x00}
    seen, todo = set(), [0] if s.cmds else []
    while todo:
        i = todo.pop()
        if i in seen:
            continue
        seen.add(i)
        todo.extend(succ(s.cmds, i, where))
    return seen


def dead_strings():
    """[(id, why)] for every string whose command no path reaches"""
    rom = extract.load_rom()
    out = []
    for path, data in extract.nitro_files(rom, "_Data/Script/").items():
        if not path.endswith(".dat"):
            continue
        base = path[len("_Data/Script/"):].rsplit(".", 1)[0]
        for idx, s in sc.parse_file(path, data):
            uid = base if idx is None else f"{base}#{idx}"
            seen = reachable(s)
            for n, (op, parts) in enumerate(s.cmds):
                if n in seen:
                    continue
                k = 0
                for p in parts:
                    if not isinstance(p, sc.Str):
                        continue
                    if p.role == "name":
                        sid = f"{uid}:{n:04d}.name"
                    elif p.role == "choice":
                        sid, k = f"{uid}:{n:04d}.c{k}", k + 1
                    else:
                        sid = f"{uid}:{n:04d}"
                    # the nearest command before it that ends a path, for the reason
                    j = n - 1
                    while j >= 0 and j not in seen:
                        j -= 1
                    lab = next((cmds_lab for cmds_lab in [s.cmds[m][1][0][0] for m in range(j + 1, n + 1)
                                                         if s.cmds[m][0] == 0x00]), None)
                    why = (f"dead code: after command {j:04d} (op {s.cmds[j][0]:02X}) no fall-through"
                           if j >= 0 else "dead code: before the first reachable command")
                    if lab is not None:
                        why += f"; label {lab} on the way is never targeted"
                    out.append((sid, why))
    return out


KIND = {0x01: "Jump", 0x02: "If", 0x2F: "Choice", 0x31: "RandJump", 0xB8: "Eye", 0x73: "Switch"}


def gates():
    """{string id: gate} where gate names what leads to the nearest Label above the string: the opcode kinds that
    target it ("If+Jump"), "entry" when no label is above it, "fall" when the label is reached only by
    fall-through. Triage for coverage gaps: which forcing would reach it."""
    rom = extract.load_rom()
    out = {}
    for path, data in extract.nitro_files(rom, "_Data/Script/").items():
        if not path.endswith(".dat"):
            continue
        base = path[len("_Data/Script/"):].rsplit(".", 1)[0]
        for idx, s in sc.parse_file(path, data):
            uid = base if idx is None else f"{base}#{idx}"
            where = {parts[0][0]: i for i, (op, parts) in enumerate(s.cmds) if op == 0x00}
            by = {}
            for i, (op, parts) in enumerate(s.cmds):
                if op in KIND:
                    ts = succ(s.cmds, i, where)
                    if op in (0xB8, 0x73) and i + 1 < len(s.cmds):
                        ts = ts[:-1]   # their fall-through (appended last) is not a branch target; an entry's
                        #                label can still be the next command (Room/1104_00 Switch -> label 09)
                    for t in ts:
                        by.setdefault(t, set()).add(KIND[op])
            lab = None
            for n, (op, parts) in enumerate(s.cmds):
                if op == 0x00:
                    lab = n
                if not any(isinstance(p, sc.Str) for p in parts):
                    continue
                g = "entry" if lab is None else "+".join(sorted(by.get(lab, {"fall"})))
                if idx is not None:
                    g = "trial " + g
                for p in parts:
                    if isinstance(p, sc.Str):
                        out.setdefault(f"{uid}:{n:04d}", g)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gaps", help="file of ids (one per line): report how many are unreachable, and count the "
                                   "rest by gate (what leads to the label above them)")
    a = ap.parse_args()
    rows = dead_strings()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(f"{i}\t{w}\n" for i, w in rows), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {len(rows)} unreachable strings")
    if a.gaps:
        gaps = [ln.strip() for ln in open(a.gaps, encoding="utf-8") if ln.strip()]
        dead = {i for i, _ in rows}
        print(f"{a.gaps}: {sum(g in dead for g in gaps)} of {len(gaps)} unreachable")
        gate = gates()
        count = {}
        for g in gaps:
            k = gate.get(g.split(".")[0], "?")
            count[k] = count.get(k, 0) + 1
        for k, v in sorted(count.items(), key=lambda kv: -kv[1]):
            print(f"{v:6d}  {k}")


if __name__ == "__main__":
    main()
