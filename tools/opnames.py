"""opnames.py: map each script opcode (factory 0x02079B14, cases 0x00-0xCB) to its command class name.

    python -X utf8 tools/opnames.py [--procs] [--tsv OUT]
Follows case -> constructor (the BL after the 0x02049E68 alloc) -> vtable literal stored to [r0] -> type_info ->
RTTI name string ("21CScriptChangeNextWeek"): [vtable-4] = type_info {vtable, name*, base*}. Needs work/re/arm9.bin (decompressed arm9, see docs/re/README.md)."""
import re
import struct
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs

ROOT = Path(__file__).resolve().parent.parent
BASE = 0x02000000
ARM9 = (ROOT / "work/re/arm9.bin").read_bytes()
FACTORY, NCASES, ALLOC = 0x02079B14, 0xCC, 0x02049E68
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)


def word(a):
    o = a - BASE
    return struct.unpack_from("<I", ARM9, o)[0] if 0 <= o <= len(ARM9) - 4 else None


def insns(a, n):
    o = a - BASE
    return list(md.disasm(ARM9[o:o + 4 * n], a))


def cstr(a):
    o = a - BASE
    if not 0 <= o < len(ARM9):
        return None
    e = ARM9.find(b"\0", o)
    s = ARM9[o:e]
    return s.decode("ascii") if re.fullmatch(rb"\d+C[A-Za-z0-9_]+", s) else None


def lit(i):
    """value of an `ldr rX, [pc, #imm]`"""
    m = re.fullmatch(r"(r\d+|sb|sl|fp|ip|lr), \[pc, #(-?0x[0-9a-f]+|-?\d+)\]", i.op_str)
    return word(i.address + 8 + int(m.group(2), 0)) if i.mnemonic == "ldr" and m else None


def rtti_name(vt):
    # here: [vtable-4] = type_info, laid out {type_info vtable, name*, base*}
    ti = word(vt - 4)
    if ti and BASE <= ti < BASE + len(ARM9) - 8:
        return cstr(word(ti + 4) or 0)
    return None


def ctor_name(ctor, depth=0):
    names = []
    for i in insns(ctor, 48):
        v = lit(i)
        if v and BASE <= v < BASE + len(ARM9):
            n = rtti_name(v)
            if n:
                names.append(n)
        if i.mnemonic in ("bx",) or (i.mnemonic.startswith("pop") and "pc" in i.op_str):
            break
    return names[-1] if names else None


def main():
    rows = []
    # --procs: the proc (screen) factory 0x020237DC instead; its id is what 0x020237D4(mgr, id) queues
    table, ncases = (0x020237F0, 0x17) if "--procs" in sys.argv else (FACTORY + 0x18, NCASES)
    for op in range(ncases):
        b = insns(table + 4 * op, 1)[0]
        tgt = int(b.op_str.lstrip("#"), 0)
        size, ctor = None, None
        for i in insns(tgt, 10):
            if i.mnemonic == "mov" and i.op_str.startswith("r0, #") and size is None:
                size = int(i.op_str[5:], 0)
            if i.mnemonic == "ldr" and i.op_str.startswith("r0, [pc") and size is None:
                size = lit(i)
            if i.mnemonic == "pop" or (i.mnemonic == "b" and i.address != tgt and ctor is None and
                                       int(i.op_str.lstrip("#"), 0) > tgt + 0x40):
                break
            if i.mnemonic == "bl":
                t = int(i.op_str.lstrip("#"), 0)
                if t != ALLOC:
                    ctor = t
                    break
        name = ctor_name(ctor) if ctor else None
        rows.append((op, size, ctor, name))
    out = ["op\tsize\tctor\tclass"] + [f"{op:02X}\t{s if s is not None else ''}\t{c:08X}\t{n or '?'}" if c else
                                       f"{op:02X}\t\t\t?" for op, s, c, n in rows]
    if "--tsv" in sys.argv:
        Path(sys.argv[sys.argv.index("--tsv") + 1]).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
