"""script.py: parse and rebuild script files (`_Data/Script/**.dat`), and the text codec for their strings.

    python -X utf8 tools/script.py FILE.dat|NITROFS_PATH [--cmds]   # list a script's strings (or every command)

Format (docs/re/script.md; layouts read from each command class's parse method and checked on every file by
tests/test_script.py against tools/script_emu.py, which runs the game's own parsers):
  header  u32 id, u8 slots, u16 command count
  command u8 opcode, then the fields in LAYOUT[opcode]
Trial/PackScriptNN.dat is a pack: u16 count, then count x {u16 size, u16 index, script[size]}.

A parsed command is (op, parts): each part is raw bytes, or a Str (a length-prefixed Shift-JIS string: u8 len +
bytes). build() writes the parts back with fresh length bytes, so a string may change length freely: the game parses
the file into objects at load and nothing addresses commands by offset (verified, docs/re/script.md).
"""
import re
import struct
import sys
from dataclasses import dataclass, field

# ---- field layouts --------------------------------------------------------------------------------------------
# Fixed layouts: field sizes in read order. Only opcodes that occur in the game's files are listed; any other
# opcode is an error (the game has 204, see tools/opnames.py).
FIXED = {
    0x00: "1", 0x01: "1", 0x04: "4", 0x05: "", 0x06: "", 0x07: "1 1", 0x08: "1 1", 0x09: "1 2", 0x0A: "1 2",
    0x0C: "1 1 2", 0x0D: "1 2 2", 0x0E: "1 2 2", 0x13: "1", 0x14: "1", 0x15: "1", 0x17: "1", 0x18: "1 2",
    0x19: "", 0x1B: "", 0x1C: "1 1", 0x1D: "2 1", 0x25: "1", 0x26: "1", 0x29: "", 0x2A: "1", 0x2C: "2",
    0x2D: "2", 0x2E: "2 1", 0x35: "2", 0x36: "2 2", 0x39: "", 0x3A: "1 1", 0x3B: "1 1 1 1", 0x3C: "1 1 2",
    0x3E: "1", 0x43: "1", 0x44: "1 1", 0x45: "", 0x46: "", 0x47: "4 4", 0x48: "1 1 1", 0x49: "1 1 2 1",
    0x4A: "1", 0x4B: "1", 0x4C: "1 4 4", 0x4D: "1", 0x4E: "1 2", 0x4F: "1 1", 0x51: "2", 0x5A: "1 1",
    0x5B: "1 1", 0x5C: "1 1", 0x5D: "2", 0x5F: "1 1 2 1", 0x67: "2", 0x69: "", 0x6A: "", 0x6E: "1 1 1 1",
    0x72: "2", 0x7B: "", 0x82: "1", 0x84: "1 1", 0x87: "1 2", 0x91: "2", 0x93: "1 1 2 2", 0x9C: "2", 0x9D: "2",
    0xAA: "4", 0xAE: "2 1 1 1", 0xB2: "1 2 2", 0xB4: "1", 0xB6: "", 0xB7: "", 0xB9: "1 1", 0xBA: "", 0xBB: "",
    0xBC: "", 0xBD: "1", 0xBE: "1", 0xBF: "1 1", 0xC0: "1 1", 0xC1: "1", 0xC2: "", 0xC3: "1", 0xC4: "1",
    0xC5: "", 0xC6: "", 0xC7: "", 0xC8: "", 0xC9: "1 1 1", 0xCA: "1 1 1", 0xCB: "1",
}
FIXED = {op: [int(n) for n in s.split()] for op, s in FIXED.items()}

MSG, CHOICE, MSG2 = 0x03, 0x2F, 0xA9   # the only opcodes with strings


@dataclass
class Str:
    """a length-prefixed string field: u8 len, then len bytes (Shift-JIS with 1B xx codes)"""
    raw: bytes
    role: str = "text"   # text | name (Msg speaker-name override) | choice


@dataclass
class Script:
    sid: bytes               # header u32 id + u8 slots (kept as bytes)
    cmds: list               # [(op, [bytes | Str, ...])]
    tail: bytes = b""        # bytes after the last command (Chara/10/01_0_000.dat has 3, never parsed by the game)
    offsets: list = field(default_factory=list)   # start of each command in the parsed bytes, then the end


class Reader:
    def __init__(self, data, pos=0):
        self.d, self.p = data, pos

    def take(self, n):
        if self.p + n > len(self.d):
            raise ValueError(f"read {n} at {self.p:#x} past end {len(self.d):#x}")
        b = self.d[self.p:self.p + n]
        self.p += n
        return b

    def u8(self):
        return self.take(1)[0]


def _msg(r, parts, role_name="name"):
    """Msg (03) fields, also the head of 0xA9: u8 speaker, u8 ?, u8 has_name; [Str name]; Str text"""
    head = r.take(3)
    parts.append(head)
    if head[2] == 1:
        parts.append(Str(r.take(r.u8()), role_name))
    parts.append(Str(r.take(r.u8())))


def _tree(r, parts):
    """condition tree of op 02 (parse 0x02077EE8): u8 n; n-1 operator bytes; n x {u8 kind: 0 subtree, 1 leaf}"""
    n = r.u8()
    parts.append(bytes([n]))
    if n == 0:
        return
    parts.append(r.take(n - 1))
    for _ in range(n):
        kind = r.u8()
        parts.append(bytes([kind]))
        if kind == 0:
            _tree(r, parts)
        elif kind == 1:
            parts.append(r.take(7))   # u8 u8 u16 u16 u8 (0x02078118)
        else:
            raise ValueError(f"op 02 tree node kind {kind} at {r.p - 1:#x}")


def _counted(r, parts, head, item, count_at=-1):
    """`head` fixed bytes whose byte `count_at` is n, then n items of `item` bytes"""
    h = r.take(head)
    parts.append(h)
    parts.append(r.take(h[count_at] * item))


def parse_cmd(r):
    op = r.u8()
    parts = []
    if op in FIXED:
        parts.append(r.take(sum(FIXED[op])))
    elif op == MSG:
        _msg(r, parts)
    elif op == MSG2:
        _msg(r, parts)
        parts.append(r.take(1))
    elif op == CHOICE:                       # u8 n; n x u8; n x Str
        n = r.u8()
        parts.append(bytes([n]))
        parts.append(r.take(n))
        for _ in range(n):
            parts.append(Str(r.take(r.u8()), "choice"))
    elif op == 0x02:                         # u8 u8 u8, condition tree
        parts.append(r.take(3))
        _tree(r, parts)
    elif op == 0x31:                         # u8 n; n x u8
        _counted(r, parts, 1, 1)
    elif op == 0x71:                         # u8 u8 u8 n; n x {u8 u8 u16 u8 u16}
        _counted(r, parts, 3, 7)
    elif op == 0x73:                         # u8 u16 u8 n; n x {u8 u16 u8}
        _counted(r, parts, 4, 4)
    elif op == 0xB8:                         # u8 u8 n; n x {u8 u8 u8}
        _counted(r, parts, 2, 3)
    else:
        raise ValueError(f"opcode {op:02X} at {r.p - 1:#x}: no layout (not used by any game file)")
    return op, parts


def parse(data: bytes) -> Script:
    r = Reader(bytes(data))
    sid = r.take(5)
    count = struct.unpack("<H", r.take(2))[0]
    cmds, offsets = [], []
    for _ in range(count):
        if r.p >= len(data):
            raise ValueError(f"command count {count} runs past the end after {len(cmds)}")
        offsets.append(r.p)
        cmds.append(parse_cmd(r))
    offsets.append(r.p)
    return Script(sid, cmds, bytes(data[r.p:]), offsets)


def build(s: Script) -> bytes:
    out = bytearray(s.sid)
    out += struct.pack("<H", len(s.cmds))
    for op, parts in s.cmds:
        out.append(op)
        for p in parts:
            if isinstance(p, Str):
                if len(p.raw) > 255:
                    raise ValueError(f"string over 255 bytes in op {op:02X}: {decode(p.raw)[:40]}")
                out.append(len(p.raw))
                out += p.raw
            else:
                out += p
    out += s.tail
    return bytes(out)


def is_pack(name: str) -> bool:
    return "/Trial/PackScript" in name


def parse_file(name: str, data: bytes):
    """-> [(index or None, Script)]: one script, or a pack's scripts with their index"""
    data = bytes(data)
    if not is_pack(name):
        return [(None, parse(data))]
    count = struct.unpack_from("<H", data, 0)[0]
    out, p = [], 2
    for _ in range(count):
        size, idx = struct.unpack_from("<HH", data, p)
        out.append((idx, parse(data[p + 4:p + 4 + size])))
        p += 4 + size
    if p != len(data):
        raise ValueError(f"{name}: pack ends at {p:#x} of {len(data):#x}")
    return out


def build_file(name: str, units) -> bytes:
    if not is_pack(name):
        return build(units[0][1])
    out = bytearray(struct.pack("<H", len(units)))
    for idx, s in units:
        b = build(s)
        if len(b) > 0xFFFF:
            raise ValueError(f"{name}#{idx}: {len(b)} bytes, over the u16 size")
        out += struct.pack("<HH", len(b), idx) + b
    return bytes(out)


# ---- text codec ---------------------------------------------------------------------------------------------
# Shift-JIS (cp932) and ASCII, plus control codes 1B xx: 1B 01 = "[n]" (line break), any other = "[c:XX]";
# 1B 14 1B xx is one 4-byte code (xx its argument, 01 included): "[c:14][c:XX]".
# A byte that is not valid Shift-JIS, or a character whose cp932 round trip is not exact, = "[$XX]" / "[$XXXX]".
# "[" in ASCII text would be ambiguous: it is written "[$5B]".
# lf=True (arm9 strings): the line break is 0x0A instead of 1B 01, also written "[n]".
TOKEN = re.compile(r"\[(n|c:[0-9A-F]{2}|\$[0-9A-F]{2}|\$[0-9A-F]{4})\]")


def decode(b: bytes, lf: bool = False) -> str:
    out, i = [], 0
    while i < len(b):
        c = b[i]
        if lf and c == 0x0A:
            out.append("[n]")
            i += 1
        elif c == 0x1B and i + 1 < len(b):
            # 1B 14 takes the next 1B xx as its argument (the layout parser 0x02072668 copies all 4 bytes as one
            # token), so 1B 14 1B 01 is "[c:14][c:01]", not a line break
            arg = i >= 2 and b[i - 2] == 0x1B and b[i - 1] == 0x14
            out.append("[n]" if b[i + 1] == 1 and not arg else f"[c:{b[i + 1]:02X}]")
            i += 2
        elif 0x20 <= c <= 0x7E:
            out.append("[$5B]" if c == 0x5B else chr(c))
            i += 1
        elif (0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC) and i + 1 < len(b):
            pair = b[i:i + 2]
            try:
                ch = pair.decode("cp932")
                ok = ch.encode("cp932") == pair
            except UnicodeError:
                ok = False
            out.append(ch if ok else f"[${pair.hex().upper()}]")
            i += 2
        elif 0xA1 <= c <= 0xDF:          # half-width katakana
            out.append(bytes([c]).decode("cp932"))
            i += 1
        else:
            out.append(f"[${c:02X}]")
            i += 1
    return "".join(out)


def encode(s: str, lf: bool = False) -> bytes:
    out = bytearray()
    i = 0
    while i < len(s):
        m = TOKEN.match(s, i)
        if m:
            t = m.group(1)
            if t == "n":
                out += b"\n" if lf else b"\x1b\x01"
            elif t.startswith("c:"):
                out += bytes([0x1B, int(t[2:], 16)])
            else:
                out += bytes.fromhex(t[1:])
            i = m.end()
            continue
        ch = s[i]
        try:
            out += ch.encode("cp932")
        except UnicodeEncodeError:
            raise ValueError(f"character {ch!r} (U+{ord(ch):04X}) has no Shift-JIS code: {s!r}")
        i += 1
    return bytes(out)


def main():
    import ndspy.rom
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    name = sys.argv[1]
    if Path(name).exists():
        data = Path(name).read_bytes()
    else:
        rom = ndspy.rom.NintendoDSRom.fromFile(root / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds")
        data = rom.getFileByName(name)
    for idx, s in parse_file(name, data):
        print(f"== {name}{'' if idx is None else f'#{idx}'}  id {s.sid[:4].hex()} slots {s.sid[4]} "
              f"{len(s.cmds)} commands, tail {s.tail.hex()}")
        for n, (op, parts) in enumerate(s.cmds):
            strs = [p for p in parts if isinstance(p, Str)]
            if "--cmds" in sys.argv or strs:
                raw = " ".join(p.hex() for p in parts if not isinstance(p, Str))
                print(f"{n:5d} {op:02X} {raw:20s} " + " | ".join(f"{p.role}:{decode(p.raw)}" for p in strs))


if __name__ == "__main__":
    main()
