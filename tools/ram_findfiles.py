"""ram_findfiles.py: which NitroFS files (or 32-byte windows of them) sit in a main-RAM dump, and where.

    python -X utf8 tools/ram_findfiles.py RAM.bin [--filter Script/]
Prints file path, file offset of the first matching window and the RAM address (0x02000000 based)."""
import sys
from pathlib import Path

import ndspy.rom

sys.path.insert(0, str(Path(__file__).parent))
from nds_ls import ROM, walk  # noqa: E402


def main():
    ram = Path(sys.argv[1]).read_bytes()
    flt = sys.argv[sys.argv.index("--filter") + 1] if "--filter" in sys.argv else ""
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    for fid, path in walk(rom.filenames):
        if flt not in path:
            continue
        data = rom.files[fid]
        for off in range(0, max(1, len(data) - 32), 256):
            win = data[off:off + 32]
            if len(win) < 16 or len(set(win)) < 6:
                continue
            at = ram.find(win)
            if at >= 0:
                print(f"{path} off={off:#x} ram={0x02000000 + at - off:#010x} size={len(data):#x}")
                break


if __name__ == "__main__":
    main()
