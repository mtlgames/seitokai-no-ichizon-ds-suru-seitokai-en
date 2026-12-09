"""vwf.py: variable-width English in the message window (called by tools/build.py). Findings: docs/re/fonts.md §VWF.

The message engine lays text out in 2-byte units and counts the column in units: the layout step
(0x020727DC..0x02072844) adds 1 to the line's column counters (Msg+0x91C, +0x920) per unit, and the typewriter
draws each new unit with NNS DrawText at x = x0 + column*12 (0x02072B14; rotated text: y = column*10 at 0x02072A8C;
the wait cursor: 0x02072FB8). NNS itself honours CWDH advances inside a draw call, so English drawn a unit at a time
came out as letter pairs on a 12 px grid.

The hook makes the column counters count pixels: per unit it adds the unit's advance (a 2-byte Shift-JIS character =
the original cell, 12 px, or 10 px in rotated mode; two single-byte characters = the sum of their CWDH advances from a
256-byte table built from the shipped font), and the x/y multipliers become 1. Icons (1B 15..17) add one cell (12).

Code and tables live in a new arm9 autoload block at the main arena start (0x0217BDC0, the end of overlay 0); the
OS_GetInitArenaLo literal for the main arena is raised past it (docs/re/rom.md, platform note on hook RAM).
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from nftr import NFTR  # noqa: E402

HOOK_AT = 0x0217BDC0          # main arena start in the original (= overlay 0 end, incl. its bss)
ARENA_LO_LIT = 0x0200634C     # literal returned by OS_GetInitArenaLo(OS_ARENA_MAIN)
FONT = "_Data/font/Font1212.NFTR"
FONT_ROT = "_Data/font/Font1010ROT90.NFTR"
CELL, CELL_ROT = 12, 10

# (address, original word, new instruction or None = BL to the hook)
PATCHES = [
    (0x02072820, "add r2, r2, #1", None),            # layout: column += unit width (hook does both adds)
    (0x02072824, "add r1, r1, #1", "mov r0, r0"),
    (0x02072724, "add r0, r2, #1", "add r0, r2, #12"),   # icon 1B 15..17: one 12 px cell
    (0x02072730, "add r1, r1, #1", "add r1, r1, #12"),
    (0x02072B14, "mov r0, #0xc", "mov r0, #1"),      # draw x = x0 + column (pixels)
    (0x02072A8C, "mov r0, #0xa", "mov r0, #1"),      # rotated: y = y0 + column
    (0x02072FB8, "mov r0, #0xc", "mov r0, #1"),      # wait cursor x
]

# r3 = read position (Msg+0x668), unit at sl+4+r3; sl = Msg object. Adds the unit's width to r1 and r2.
# Keeps r0, r3, r4, sl. ip and lr are free here (lr is reloaded by the caller's pop).
HOOK_ASM = """
    push {r5, r6, r7}
    add r5, sl, r3
    ldrb r6, [r5, #4]
    ldr r7, [sl, #0x6a4]
    sub ip, r6, #0x81
    cmp ip, #0x1e
    bls full
    sub ip, r6, #0xe0
    cmp ip, #0x1c
    bls full
    adr ip, table
    cmp r7, #0
    addne ip, ip, #0x100
    ldrb r6, [ip, r6]
    ldrb r5, [r5, #5]
    ldrb r5, [ip, r5]
    add ip, r6, r5
    b done
full:
    cmp r7, #0
    moveq ip, #12
    movne ip, #10
done:
    add r2, r2, ip
    add r1, r1, ip
    pop {r5, r6, r7}
    bx lr
table:
"""


def _asm(src, addr):
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
    enc, _ = Ks(KS_ARCH_ARM, KS_MODE_ARM).asm(src, addr)
    return bytes(enc)


def _bl(frm, to):
    off = (to - frm - 8) >> 2
    if not -(1 << 23) <= off < (1 << 23):
        raise ValueError("BL out of range")
    return struct.pack("<I", 0xEB000000 | (off & 0xFFFFFF))


def width_table(font: NFTR, cell: int) -> bytes:
    """advance per single byte: ASCII and half-width katakana from CWDH, 0 for anything else (NUL, pads)"""
    t = bytearray(256)
    for b in list(range(0x20, 0x7F)) + list(range(0xA1, 0xE0)):
        g = font.cmap.get(b)
        if g is not None:
            t[b] = font.width(g)[2]
    return bytes(t)


def blob(font: NFTR, font_rot: NFTR) -> bytes:
    code = _asm(HOOK_ASM, HOOK_AT)
    return code + width_table(font, CELL) + width_table(font_rot, CELL_ROT)


def _word(code, addr):
    for s in code.sections:
        if s.ramAddress <= addr < s.ramAddress + len(s.data):
            return s, addr - s.ramAddress
    raise ValueError(f"{addr:#x} not in arm9")


def apply(rom, log=None):
    """Patch rom.arm9 (after font.apply, so the width tables match the shipped font)."""
    import ndspy.code
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
    cs = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    font, font_rot = NFTR(rom.getFileByName(FONT)), NFTR(rom.getFileByName(FONT_ROT))
    arm9 = rom.loadArm9()
    for addr, orig, new in PATCHES:
        s, o = _word(arm9, addr)
        ins = next(cs.disasm(bytes(s.data[o:o + 4]), addr))
        have = f"{ins.mnemonic} {ins.op_str}"
        if have.replace(" ", "") != orig.replace(" ", ""):
            raise ValueError(f"vwf: {addr:#x} is '{have}', expected '{orig}'")
        b = _bl(addr, HOOK_AT) if new is None else _asm(new, addr)
        s.data = bytearray(s.data)
        s.data[o:o + 4] = b
    data = blob(font, font_rot)
    size = (len(data) + 31) & ~31
    data += bytes(size - len(data))
    if any(s.ramAddress == HOOK_AT for s in arm9.sections):
        raise ValueError("vwf: hook section already present")
    arm9.sections.append(ndspy.code.MainCodeFile.Section(data, HOOK_AT, 0, implicit=False))
    s, o = _word(arm9, ARENA_LO_LIT)
    if struct.unpack_from("<I", s.data, o)[0] != HOOK_AT:
        raise ValueError("vwf: arena-lo literal not found")
    s.data[o:o + 4] = struct.pack("<I", HOOK_AT + size)
    rom.arm9 = arm9.save(compress=True)
    if log:
        log(f"vwf: hook {len(data)} bytes at {HOOK_AT:#x}, {len(PATCHES)} patches")
