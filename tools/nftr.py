"""nftr.py: read and patch Nitro fonts (NFTR: FINF, CGLP glyph bitmaps, CWDH widths, CMAP code -> glyph).

    python -X utf8 tools/nftr.py FONT.NFTR|NITROFS_PATH [--ascii]   # header, blocks; --ascii: per-glyph widths + ink

Only what the project needs: glyph lookup by code, the CWDH triple (left, glyph width, advance) per glyph, the ink
extent of each bitmap, and in-place edits of CWDH and glyph bitmaps (sizes never change, so offsets stay valid).
"""
import struct
import sys


class NFTR:
    def __init__(self, data):
        self.d = bytearray(data)
        if self.d[:4] != b"RTFN":
            raise ValueError("not an NFTR")
        p = struct.unpack_from("<H", self.d, 0xC)[0]   # header size -> FINF block
        if self.d[p:p + 4] != b"FNIF":
            raise ValueError("no FINF")
        f = p + 8
        self.line_feed = self.d[f + 1]
        self.encoding = self.d[f + 7]
        self.p_cglp, self.p_cwdh, self.p_cmap = struct.unpack_from("<III", self.d, f + 8)
        c = self.p_cglp
        self.cell_w, self.cell_h, self.cell_size = self.d[c], self.d[c + 1], struct.unpack_from("<H", self.d, c + 2)[0]
        self.baseline, self.max_w, self.bpp, self.rot = self.d[c + 4], self.d[c + 5], self.d[c + 6], self.d[c + 7]
        self.glyph0 = c + 8
        self.cwdh = []   # [(first, last, data offset)]
        p = self.p_cwdh
        while p:
            first, last, nxt = struct.unpack_from("<HHI", self.d, p)
            self.cwdh.append((first, last, p + 8))
            p = nxt
        self.cmap = {}
        p = self.p_cmap
        while p:
            begin, end, method, _, nxt = struct.unpack_from("<HHHHI", self.d, p)
            q = p + 12
            if method == 0:
                base = struct.unpack_from("<H", self.d, q)[0]
                for code in range(begin, end + 1):
                    self.cmap[code] = base + code - begin
            elif method == 1:
                for k, code in enumerate(range(begin, end + 1)):
                    g = struct.unpack_from("<H", self.d, q + 2 * k)[0]
                    if g != 0xFFFF:
                        self.cmap[code] = g
            else:
                n = struct.unpack_from("<H", self.d, q)[0]
                for k in range(n):
                    code, g = struct.unpack_from("<HH", self.d, q + 2 + 4 * k)
                    self.cmap[code] = g
            p = nxt

    def _cwdh_off(self, g):
        for first, last, off in self.cwdh:
            if first <= g <= last:
                return off + 3 * (g - first)
        raise KeyError(f"glyph {g} has no CWDH entry")

    def width(self, g):
        """(left, glyph width, advance)"""
        o = self._cwdh_off(g)
        return tuple(self.d[o:o + 3])

    def set_width(self, g, left, gw, adv):
        o = self._cwdh_off(g)
        self.d[o:o + 3] = bytes([left, gw, adv])

    def bitmap(self, g):
        """rows of pixel values (cell_h x cell_w)"""
        o = self.glyph0 + g * self.cell_size
        bits = int.from_bytes(self.d[o:o + self.cell_size], "big")
        n = self.cell_size * 8
        px = [(bits >> (n - self.bpp * (k + 1))) & ((1 << self.bpp) - 1) for k in range(self.cell_w * self.cell_h)]
        return [px[r * self.cell_w:(r + 1) * self.cell_w] for r in range(self.cell_h)]

    def set_bitmap(self, g, rows):
        bits, n = 0, self.cell_size * 8
        k = 0
        for row in rows:
            for v in row:
                bits |= (v & ((1 << self.bpp) - 1)) << (n - self.bpp * (k + 1))
                k += 1
        o = self.glyph0 + g * self.cell_size
        self.d[o:o + self.cell_size] = bits.to_bytes(self.cell_size, "big")

    def ink(self, g):
        """(first, last) ink column, or None for a blank glyph"""
        cols = [x for x in range(self.cell_w) if any(r[x] for r in self.bitmap(g))]
        return (cols[0], cols[-1]) if cols else None

    def save(self):
        return bytes(self.d)


def main():
    import argparse
    from pathlib import Path
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("font")
    ap.add_argument("--ascii", action="store_true")
    a = ap.parse_args()
    if Path(a.font).exists():
        data = Path(a.font).read_bytes()
    else:
        import ndspy.rom
        root = Path(__file__).resolve().parents[1]
        rom = ndspy.rom.NintendoDSRom.fromFile(root / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds")
        data = rom.getFileByName(a.font)
    f = NFTR(data)
    print(f"cell {f.cell_w}x{f.cell_h} size {f.cell_size} bpp {f.bpp} rot {f.rot} baseline {f.baseline} "
          f"max_w {f.max_w} line_feed {f.line_feed} enc {f.encoding} glyphs mapped {len(f.cmap)}")
    if a.ascii:
        for code in range(0x20, 0x7F):
            g = f.cmap.get(code)
            if g is None:
                print(f"{code:02X} {chr(code)!r} unmapped")
                continue
            print(f"{code:02X} {chr(code)} g{g} cwdh {f.width(g)} ink {f.ink(g)}")


if __name__ == "__main__":
    main()
