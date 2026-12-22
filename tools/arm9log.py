"""arm9log.py: one door for every write into arm9, and the build-time check that nothing else changed.

put() writes into an ndspy MainCodeFile and logs writes that land in the main section (RAM 0x02000000, file offset =
RAM - 0x02000000). check() then compares the built ROM with the clean original (pipeline.md §Checks):
  - arm9 main section: $SKILL/scripts/romdiff.py over the decompressed sections with the write log
    (build/arm9_writes.txt): fails when a byte changed with no logged write, the original didn't hold the bytes a
    write expected, or two writes overlap;
  - appended autoload blocks (VWF hook, relocated strings) sit end to end from the original main arena start, and
    the arena-lo literal reserves all of them;
  - NitroFS: every changed file is one the build is meant to change (scripts, text data files, fonts, banner copy);
  - arm9 overlays, both overlay tables and arm7 unchanged; header unchanged outside the layout fields ndspy rewrites
    (HEADER_FREE); banner unchanged outside its CRC and title slots (BANNER_FREE).
"""
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x02000000
WRITES = []   # (ram address, new bytes, writer)
# header fields ndspy's save() recomputes from the new layout: arm9 ROM offset/size, arm7 ROM offset/size, FNT/FAT/
# overlay-table offsets and sizes, icon/banner offset, total ROM size; plus the reserved bytes 0xBE that build.py sets
# to keep the dump's header CRC16. Everything else, the CRC included, must match.
HEADER_FREE = [(0x20, 0x24), (0x2C, 0x34), (0x3C, 0x60), (0x68, 0x6C), (0x80, 0x84), (0xBE, 0xC0)]
BANNER_FREE = [(0x02, 0x04), (0x240, 0x840)]   # CRC16, the 6 title slots (datafiles.banner_rebuild)


def section_at(code, addr, n=1):
    for s in code.sections:
        if s.ramAddress <= addr and addr + n <= s.ramAddress + len(s.data):
            return s
    raise ValueError(f"no arm9 section holds {addr:#x}..{addr + n:#x}")


def put(code, addr, data, by):
    s = section_at(code, addr, len(data))
    o = addr - s.ramAddress
    s.data = bytearray(s.data)
    s.data[o:o + len(data)] = data
    if s.ramAddress == BASE:
        # the arena-lo literal is set twice (VWF block, then relocated strings) and logs once; any other double
        # write stays in the log, where romdiff fails it as an overwrite
        if by == "arena-lo":
            WRITES[:] = [w for w in WRITES if not (w[0] == addr and len(w[1]) == len(data) and w[2] == by)]
        WRITES.append((addr, bytes(data), by))


def word(code, addr):
    s = section_at(code, addr, 4)
    return struct.unpack_from("<I", s.data, addr - s.ramAddress)[0]


def check(orig: bytes, built: bytes, allowed_files, english=True) -> list:
    """Problems (empty = clean). allowed_files: NitroFS paths the build may change."""
    import ndspy.rom
    import vwf
    from skill import SKILL
    a, b = ndspy.rom.NintendoDSRom(orig), ndspy.rom.NintendoDSRom(built)
    ca, cb = a.loadArm9(), b.loadArm9()
    out = []
    ma, mb = ca.sections[0], cb.sections[0]
    if ma.ramAddress != BASE or mb.ramAddress != BASE or len(ma.data) != len(mb.data):
        out.append("arm9 main section moved or changed size")
    build = ROOT / "build"
    (build / "arm9_orig.bin").write_bytes(bytes(ma.data))
    (build / "arm9_new.bin").write_bytes(bytes(mb.data))
    lines = [f"{addr - BASE:X} {bytes(ma.data[addr - BASE:addr - BASE + len(d)]).hex()} {d.hex()} {by}"
             for addr, d, by in WRITES]
    (build / "arm9_writes.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # module params (ndspy rewrites them on save): autoload list start/end, autoload start, bss start/end,
    # compressed static end; the only bytes allowed to change without a logged write
    params = f"{ca.codeSettingsOffs:X}-{ca.codeSettingsOffs + 0x17:X}"
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/romdiff.py"),
                        str(build / "arm9_orig.bin"), str(build / "arm9_new.bin"), params,
                        "--writes", str(build / "arm9_writes.txt")], capture_output=True, text=True)
    if r.returncode:
        out.append(f"romdiff arm9 main: {(r.stdout + r.stderr).strip()[-1500:]}")
    if english:   # marker and ruler builds keep the Japanese of strings their filler can't fit
        out += jp_left(bytes(mb.data), SKILL)
    old = [(s.ramAddress, len(s.data), s.bssSize) for s in ca.sections]
    new = [(s.ramAddress, len(s.data), s.bssSize) for s in cb.sections]
    if new[:len(old)] != old:
        out.append("arm9 original autoload blocks changed")
    at = vwf.HOOK_AT
    for addr, size, bss in new[len(old):]:
        if addr != at or bss:
            out.append(f"appended arm9 block at {addr:#x} (size {size:#x}, bss {bss}), expected {at:#x}, no bss")
        at = addr + size
    if word(cb, vwf.ARENA_LO_LIT) != at:
        out.append(f"arena-lo literal {word(cb, vwf.ARENA_LO_LIT):#x} does not reserve the appended blocks "
                   f"(end {at:#x})")
    names = {n for n in _names(a)} | {n for n in _names(b)}
    for n in sorted(names):
        try:
            fa, fb = a.getFileByName(n), b.getFileByName(n)
        except Exception:
            out.append(f"NitroFS file set differs at {n}")
            continue
        if fa != fb and n not in allowed_files:
            out.append(f"NitroFS file changed that the build should not touch: {n}")
    if a.arm7 != b.arm7 or len(a.files) != len(b.files):
        out.append("arm7 or file count changed")
    if a.arm7OverlayTable != b.arm7OverlayTable or a.arm9OverlayTable != b.arm9OverlayTable:
        out.append("an overlay table changed")
    hdr = [i for i in range(0x200) if orig[i] != built[i] and not any(lo <= i < hi for lo, hi in HEADER_FREE)]
    if hdr:
        out.append(f"header bytes changed outside the layout fields: {[hex(i) for i in hdr]}")
    ban = [i for i in range(max(len(a.iconBanner), len(b.iconBanner)))
           if a.iconBanner[i:i + 1] != b.iconBanner[i:i + 1] and not any(lo <= i < hi for lo, hi in BANNER_FREE)]
    if ban:
        out.append(f"banner bytes changed outside the title slots and CRC: {[hex(i) for i in ban[:16]]}")
    for i, (oa, ob) in enumerate(zip(a.loadArm9Overlays().values(), b.loadArm9Overlays().values())):
        if oa.data != ob.data:
            out.append(f"arm9 overlay {i} changed")
    return out


def jp_left(main: bytes, skill) -> list:
    """$SKILL/scripts/jp_left.py over the built main section, limited to what the extracted pointer slots reach
    (relocated strings leave their old Japanese unreferenced). Known: script/keep_jp.txt (glyph tables)."""
    import json
    es = json.loads((ROOT / "script/arm9.json").read_text(encoding="utf-8"))
    es = es["entries"] if isinstance(es, dict) else es
    slots = []
    for e in es:
        for p in e["ptrs"]:
            tgt = struct.unpack_from("<I", main, int(p, 16))[0] - BASE
            if 0 <= tgt < len(main):
                slots.append(f"{int(p, 16):X} {tgt:X}")
    keep = [ln.split("\t")[0].split(":")[1] for ln in (ROOT / "script/keep_jp.txt").read_text(encoding="utf-8")
            .splitlines() if ln.startswith("arm9:")]
    build = ROOT / "build"
    (build / "arm9_slots.txt").write_text("\n".join(slots) + "\n", encoding="utf-8")
    (build / "arm9_known.txt").write_text("".join(f"{k} script/keep_jp.txt\n" for k in keep), encoding="utf-8")
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(skill) / "scripts/jp_left.py"),
                        str(build / "arm9_new.bin"), "--sjis", "--min", "1", "--slots", str(build / "arm9_slots.txt"),
                        "--known", str(build / "arm9_known.txt")], capture_output=True, text=True, encoding="utf-8")
    text = (r.stdout + r.stderr).strip()
    return [] if r.returncode == 0 and "0 Japanese runs" in text else [f"jp_left arm9: {text[-1500:]}"]


def _names(rom):
    def walk(folder, prefix):
        for name in folder.files:
            yield prefix + name
        for name, sub in folder.folders:
            yield from walk(sub, prefix + name + "/")
    return list(walk(rom.filenames, ""))
