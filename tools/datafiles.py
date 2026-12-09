"""datafiles.py: the text outside the script files (docs/re/text-locations.md): parse each format into its strings
and rebuild it from (possibly changed) strings.

Each format has strings(data) -> [bytes] and rebuild(data, [bytes]) -> bytes, with rebuild(d, strings(d)) == d
(tests/test_extract.py). Counts and size fields are recomputed, so strings may change length.

  _Data/AdvTalk/CharaName.dat   u8 count; count x {u8 len, sjis[len], u8 params[8], u8 n, u8 members[n]}
  _Data/Book/book01,04,05       u32 count; count x {u16 id, u8 len, sjis[len]}
  _Data/Book/book02,03          u32 groups; u32 bytes[groups]; per group (one character): u32 count, count records
                                as above
  _Data/Proposal/proposal_str   u32 groups; u32 bytes[groups]; per group: u8 records, per record: u8 lines,
                                lines x {u8 len, sjis[len]}
  arm9                          NUL-terminated strings at fixed addresses, each reached by one pointer (ARM9_STRINGS)
  banner                        UTF-16LE title, 6 language slots of 0x100 bytes at banner+0x240
"""
import struct


class R:
    def __init__(self, d, p=0):
        self.d, self.p = bytes(d), p

    def take(self, n):
        if self.p + n > len(self.d):
            raise ValueError(f"read {n} at {self.p:#x} past end {len(self.d):#x}")
        b = self.d[self.p:self.p + n]
        self.p += n
        return b

    def u8(self):
        return self.take(1)[0]

    def u16(self):
        return struct.unpack("<H", self.take(2))[0]

    def u32(self):
        return struct.unpack("<I", self.take(4))[0]


def _done(r):
    if r.p != len(r.d):
        raise ValueError(f"parsed to {r.p:#x} of {len(r.d):#x}")


def _lstr(s):
    if len(s) > 255:
        raise ValueError(f"string over 255 bytes: {s[:40]!r}")
    return bytes([len(s)]) + s


# ---- CharaName.dat --------------------------------------------------------------------------------------------
def charaname_records(data):
    """[(name, params8, members)]"""
    r = R(data)
    out = []
    for _ in range(r.u8()):
        name = r.take(r.u8())
        params = r.take(8)
        members = r.take(r.u8())
        out.append((name, params, members))
    _done(r)
    return out


def charaname_strings(data):
    return [n for n, _, _ in charaname_records(data)]


def charaname_rebuild(data, strings):
    recs = charaname_records(data)
    out = bytearray([len(recs)])
    for (_, params, members), s in zip(recs, strings, strict=True):
        out += _lstr(s) + params + bytes([len(members)]) + members
    return bytes(out)


# ---- Book ------------------------------------------------------------------------------------------------------
def _book_recs(r, end):
    out = [(r.u16(), r.take(r.u8())) for _ in range(r.u32())]
    if r.p != end:
        raise ValueError(f"book group ends at {r.p:#x}, size says {end:#x}")
    return out


def book_groups(data, grouped):
    """[[(id, string)]]: one group for book01/04/05, `groups` for book02/03"""
    r = R(data)
    n = r.u32()
    if not grouped:
        recs = [(r.u16(), r.take(r.u8())) for _ in range(n)]
        _done(r)
        return [recs]
    sizes = [r.u32() for _ in range(n)]
    groups = []
    for size in sizes:
        groups.append(_book_recs(r, r.p + size))
    _done(r)
    return groups


def book_strings(data, grouped):
    return [s for g in book_groups(data, grouped) for _, s in g]


def book_rebuild(data, strings, grouped):
    groups = book_groups(data, grouped)
    it = iter(strings)
    blobs = [struct.pack("<I", len(g)) + b"".join(struct.pack("<H", i) + _lstr(next(it)) for i, _ in g)
             for g in groups]
    if next(it, None) is not None:
        raise ValueError("too many strings")
    if not grouped:
        return blobs[0]
    return struct.pack("<I", len(blobs)) + b"".join(struct.pack("<I", len(b)) for b in blobs) + b"".join(blobs)


# ---- proposal_str.bin ------------------------------------------------------------------------------------------
def proposal_groups(data):
    """[[[line, ...] per record] per group]: a group is one proposal (slogan record, then Ken's aside record)"""
    r = R(data)
    sizes = [r.u32() for _ in range(r.u32())]
    groups = []
    for size in sizes:
        end = r.p + size
        g = [[r.take(r.u8()) for _ in range(r.u8())] for _ in range(r.u8())]
        if r.p != end:
            raise ValueError(f"proposal group ends at {r.p:#x}, size says {end:#x}")
        groups.append(g)
    _done(r)
    return groups


def proposal_strings(data):
    return [s for g in proposal_groups(data) for rec in g for s in rec]


def proposal_rebuild(data, strings):
    it = iter(strings)
    blobs = [bytes([len(g)]) + b"".join(bytes([len(rec)]) + b"".join(_lstr(next(it)) for _ in rec) for rec in g)
             for g in proposal_groups(data)]
    if next(it, None) is not None:
        raise ValueError("too many strings")
    return struct.pack("<I", len(blobs)) + b"".join(struct.pack("<I", len(b)) for b in blobs) + b"".join(blobs)


# ---- registry: NitroFS data files with text --------------------------------------------------------------------
FILES = {
    "_Data/AdvTalk/CharaName.dat": (charaname_strings, charaname_rebuild),
    "_Data/Book/book01_chara.bin": (lambda d: book_strings(d, False), lambda d, s: book_rebuild(d, s, False)),
    "_Data/Book/book02_face.bin": (lambda d: book_strings(d, True), lambda d, s: book_rebuild(d, s, True)),
    "_Data/Book/book03_voice.bin": (lambda d: book_strings(d, True), lambda d, s: book_rebuild(d, s, True)),
    "_Data/Book/book04_bgm.bin": (lambda d: book_strings(d, False), lambda d, s: book_rebuild(d, s, False)),
    "_Data/Book/book05_bg.bin": (lambda d: book_strings(d, False), lambda d, s: book_rebuild(d, s, False)),
    "_Data/Proposal/proposal_str.bin": (proposal_strings, proposal_rebuild),
}


# ---- arm9 ------------------------------------------------------------------------------------------------------
ARM9_BASE = 0x02000000
ARM9_TEXT = (0x0B1000, 0x0BF000)   # the data section holding every arm9 string (decompressed arm9 file offsets)


def arm9_strings(arm9: bytes):
    """[(offset, bytes, [pointer offsets])]: every NUL-terminated Shift-JIS string with at least one 2-byte
    character in ARM9_TEXT that a 32-bit word in arm9 points at (tests/test_extract.py checks that nothing
    Japanese in the range is left out)."""
    arm9 = bytes(arm9)
    refs = {}
    for o in range(0, len(arm9) - 3, 4):
        refs.setdefault(struct.unpack_from("<I", arm9, o)[0], []).append(o)
    out = []
    for off, s in _nul_runs(arm9, *ARM9_TEXT):
        ptrs = refs.get(ARM9_BASE + off, [])
        if ptrs:
            out.append((off, s, ptrs))
    return out


def _nul_runs(buf, start, end):
    """(offset, bytes) of NUL-terminated runs of Shift-JIS/ASCII/LF holding >= 1 two-byte character"""
    i = start
    while i < end:
        j, two = i, 0
        while j < end:
            c = buf[j]
            if (0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC) and 0x40 <= buf[j + 1] <= 0xFC and buf[j + 1] != 0x7F:
                j, two = j + 2, two + 1
            elif 0x20 <= c <= 0x7E or c == 0x0A:
                j += 1
            else:
                break
        if j > i and buf[j] == 0 and two:
            yield i, buf[i:j]
            i = j + 1
        else:
            i = j if j > i else i + 1


# ---- banner ----------------------------------------------------------------------------------------------------
BANNER_TITLES = 0x240   # 6 x 0x100 bytes: Japanese, English, French, German, Italian, Spanish


def banner_titles(banner: bytes):
    return [bytes(banner[BANNER_TITLES + 0x100 * k:BANNER_TITLES + 0x100 * (k + 1)]).decode("utf-16-le").rstrip("\0")
            for k in range(6)]


BANNER_CRC = (0x02, 0x20, 0x840)   # version-1 banner: CRC16 at +2 over 0x20..0x840 (icon, palette, 6 titles)


def crc16(data: bytes) -> int:
    """CRC-16/MODBUS (poly 0xA001 reflected, init 0xFFFF): the DS banner checksum"""
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def banner_rebuild(banner: bytes, title: str) -> bytes:
    """banner with title (codec [n] = newline) in all 6 language slots (D14) and its CRC16 recomputed"""
    raw = title.replace("[n]", "\n").encode("utf-16-le")
    if len(raw) > 0xFE:
        raise ValueError(f"banner title is {len(raw)} bytes, slot holds 0xFE + terminator")
    out = bytearray(banner)
    if out[0] != 1:
        raise ValueError(f"banner version {out[0]}: only version 1 (one CRC) is handled")
    for k in range(6):
        at = BANNER_TITLES + 0x100 * k
        out[at:at + 0x100] = raw + bytes(0x100 - len(raw))
    pos, lo, hi = BANNER_CRC
    struct.pack_into("<H", out, pos, crc16(out[lo:hi]))
    return bytes(out)
