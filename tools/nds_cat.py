"""nds_cat.py: hex dump (with Shift-JIS decode of each line) of a NitroFS file, or write it out.

    python -X utf8 tools/nds_cat.py PATH [--off N] [--len N] [--out FILE]"""
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    path = sys.argv[1]
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    data = rom.getFileByName(path)
    if "--out" in sys.argv:
        Path(opt("--out", "")).write_bytes(data)
        print(f"{len(data)} bytes")
        return
    off = int(opt("--off", "0"), 0)
    n = int(opt("--len", "512"), 0)
    for a in range(off, min(off + n, len(data)), 16):
        row = data[a:a + 16]
        print(f"{a:06x}  {row.hex(' '):48}  {row.decode('cp932', 'replace')!r}")


if __name__ == "__main__":
    main()
