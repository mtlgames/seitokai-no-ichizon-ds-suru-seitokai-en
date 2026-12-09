"""script_emu.py: run the game's own script-command parsers (arm9 code, in unicorn) over script files.

    python -X utf8 tools/script_emu.py [--grammar OUT.tsv] [GLOB ...]   # default: every _Data/Script/**.dat

For each command: read the opcode byte, call the factory 0x02079B14(obj, op) (constructor), then the class's parse
method (vtable+0xC). The memory-stream read 0x02049D3C and the heap alloc 0x020676D8 are replaced by Python; every
other instruction is the game's. Logs each field read (offset, size) per command. This is ground truth for the field
layouts in tools/script.py (docs/re/script.md); tests/test_script.py checks the two agree on every file.
Needs work/re/arm9.bin (decompressed arm9, docs/re/README.md) and the ROM."""
import argparse
import fnmatch
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_MODE_ARM, Uc, UcError
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, \
    UC_ARM_REG_SP

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x02000000
STREAM_READ = 0x02049D3C       # (stream, dst, n) -> n
HEAP_ALLOC = 0x020676D8        # (heap, size, align) -> ptr
FACTORY = 0x02079B14           # (scriptobj, op) -> command object
NOPS = {0x02049EE8, 0x02043998, 0x0207B774}   # heap mode toggle, list append, set index: not needed here
OBJ = 0x02300000               # fake script object (the stream sits at OBJ+4)
HEAP = 0x02310000
STACK_TOP = 0x023F0000
SENTINEL = 0x023FFF00


def script_files(rom=None):
    """{path: bytes} of every _Data/Script/**.dat in the original ROM."""
    import ndspy.rom
    if rom is None:
        rom = ndspy.rom.NintendoDSRom((ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds")
                                      .read_bytes())
    out = {}
    for fid, name in sorted(((rom.filenames.idOf(n), n) for n in _walk(rom.filenames, ""))):
        if name.startswith("_Data/Script/") and name.endswith(".dat"):
            out[name] = bytes(rom.files[fid])
    return out


def units(name, data):
    """[(label, bytes)] of the scripts in a file: Trial/PackScript files are packs
    (u16 count, then count x {u16 size, u16 index, script[size]}); every other file is one script."""
    if "/Trial/PackScript" not in name:
        return [(name, data)]
    count = struct.unpack_from("<H", data, 0)[0]
    out, p = [], 2
    for _ in range(count):
        size, idx = struct.unpack_from("<HH", data, p)
        out.append((f"{name}#{idx}", data[p + 4:p + 4 + size]))
        p += 4 + size
    if p != len(data):
        raise ValueError(f"{name}: pack ends at {p:#x} of {len(data):#x}")
    return out


def _walk(folder, prefix):
    for f in folder.files:
        yield prefix + f
    for name, sub in folder.folders:
        yield from _walk(sub, prefix + name + "/")


def ensure_arm9(rom=None):
    """work/re/arm9.bin (decompressed arm9; tools/opnames.py reads it too): written from the ROM if missing"""
    path = ROOT / "work/re/arm9.bin"
    if not path.exists():
        import ndspy.rom
        rom = rom or ndspy.rom.NintendoDSRom.fromFile(ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai "
                                                                     "(Japan).nds")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(rom.loadArm9().save(compress=False))
    return path


class Emu:
    def __init__(self):
        arm9 = ensure_arm9().read_bytes()
        self.uc = uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.mem_map(BASE, 0x400000)
        uc.mem_write(BASE, arm9)
        uc.mem_map(0x01FF8000, 0x8000)     # ITCM
        uc.mem_map(0x027E0000, 0x4000)     # DTCM
        self.snapshot = uc.context_save()
        self.ram0 = bytes(uc.mem_read(BASE, 0x400000))
        uc.hook_add(UC_HOOK_CODE, self._hook_read, begin=STREAM_READ, end=STREAM_READ)
        uc.hook_add(UC_HOOK_CODE, self._hook_alloc, begin=HEAP_ALLOC, end=HEAP_ALLOC)
        for a in NOPS:
            uc.hook_add(UC_HOOK_CODE, self._hook_ret0, begin=a, end=a)
        self.data = b""
        self.pos = 0
        self.reads = []

    def _ret(self, value):
        uc = self.uc
        uc.reg_write(UC_ARM_REG_R0, value)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def _hook_read(self, uc, addr, size, _):
        dst, n = uc.reg_read(UC_ARM_REG_R1), uc.reg_read(UC_ARM_REG_R2)
        chunk = self.data[self.pos:self.pos + n]
        if len(chunk) < n:
            raise EOFError(f"read {n} at {self.pos:#x} past end {len(self.data):#x}")
        uc.mem_write(dst, chunk)
        self.reads.append((self.pos, n, uc.reg_read(UC_ARM_REG_LR)))
        self.pos += n
        self._ret(n)

    def _hook_alloc(self, uc, addr, size, _):
        n = (uc.reg_read(UC_ARM_REG_R1) + 7) & ~7
        p = self.heap
        self.heap += n + 8
        uc.mem_write(p, b"\0" * n)
        self._ret(p)

    def _hook_ret0(self, uc, addr, size, _):
        self._ret(0)

    def call(self, fn, *args):
        uc = self.uc
        for reg, v in zip((UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2), args):
            uc.reg_write(reg, v)
        uc.reg_write(UC_ARM_REG_SP, STACK_TOP)
        uc.reg_write(UC_ARM_REG_LR, SENTINEL)
        uc.emu_start(fn, SENTINEL, count=200000)
        return uc.reg_read(UC_ARM_REG_R0)

    def vtables(self):
        """{op: vtable} found statically (tools/opnames.py walks case -> constructor -> RTTI-named vtable)."""
        if not hasattr(self, "_vts"):
            import opnames
            self._vts = {}
            for op in range(opnames.NCASES):
                ctor = opnames.case_ctor(op)
                vt = opnames.ctor_vtable(ctor) if ctor else None
                if vt:
                    self._vts[op] = vt
        return self._vts

    def run_file(self, data):
        """-> (header (id, slots, count), [(offset, op, [(pos, size, lr)...])], end offset)"""
        self.uc.mem_write(BASE, self.ram0)
        self.heap = HEAP
        self.data, self.pos = data, 0
        sid, slots, count = struct.unpack_from("<IBH", data, 0)
        self.pos = 7
        cmds = []
        for _ in range(count):
            at = self.pos
            op = data[at]
            self.cur = (at, op)
            self.pos += 1
            self.reads = []
            heap0 = self.heap
            try:
                obj = self.call(FACTORY, OBJ, op)
                vt = struct.unpack("<I", self.uc.mem_read(obj, 4))[0]
            except UcError:
                # some constructors touch game managers (null here): use a zeroed object with the class vtable
                if op not in self.vtables():
                    raise EOFError(f"opcode {op:02X} at {at:#x} has no command class")
                vt = self.vtables()[op]
                obj = heap0
                self.heap = heap0 + 0x400
                self.uc.mem_write(obj, b"\0" * 0x400)
                self.uc.mem_write(obj, struct.pack("<I", vt))
            parse = struct.unpack("<I", self.uc.mem_read(vt + 0xC, 4))[0]
            self.uc.mem_write(obj + 0x10, struct.pack("<I", OBJ))  # the parse reads [obj+0x10] = script obj
            self.call(parse, obj)
            cmds.append((at, op, list(self.reads)))
        return (sid, slots, count), cmds, self.pos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("globs", nargs="*")
    ap.add_argument("--grammar", help="write per-opcode read patterns (sizes) as TSV")
    args = ap.parse_args()
    files = script_files()
    emu = Emu()
    pats = defaultdict(Counter)
    bad = 0
    work = []
    for fname, fdata in files.items():
        if args.globs and not any(fnmatch.fnmatch(fname, g) for g in args.globs):
            continue
        work += units(fname, fdata)
    for name, data in work:
        if data[:4] == b"\xff\xff\xff\xff" and len(data) < 32:
            continue  # Extra stubs: the loader never reaches their commands (docs/re/script.md)
        try:
            hdr, cmds, end = emu.run_file(data)
        except (EOFError, UcError) as e:
            pc = emu.uc.reg_read(UC_ARM_REG_PC)
            print(f"FAIL {name}: {e} (pc {pc:#x}, op {emu.cur[1]:02X} at {emu.cur[0]:#x}, stream at {emu.pos:#x})")
            bad += 1
            continue
        if end != len(data):
            print(f"END {name}: parsed to {end:#x} of {len(data):#x}")
            bad += 1
        for at, op, reads in cmds:
            pats[op][" ".join(str(n) for _, n, _ in reads)] += 1
    if args.grammar:
        with open(args.grammar, "w", encoding="utf-8") as f:
            f.write("op\tcount\tsizes\n")
            for op in sorted(pats):
                for k, n in pats[op].most_common():
                    f.write(f"{op:02X}\t{n}\t{k}\n")
    print(f"{len(pats)} opcodes seen, {bad} files failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
