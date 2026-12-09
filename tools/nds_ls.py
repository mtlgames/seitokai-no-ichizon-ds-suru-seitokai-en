"""nds_ls.py: list the NitroFS files of the ROM with size, magic and (if LZ-compressed) decompressed size.

    python -X utf8 tools/nds_ls.py [ROM] [--filter SUBSTR]"""
import sys
from pathlib import Path

import ndspy.rom
import ndspy.lz10

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"


def walk(folder, prefix=""):
    for i, name in enumerate(folder.files):
        yield folder.firstID + i, prefix + name
    for name, sub in folder.folders:
        yield from walk(sub, prefix + name + "/")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flt = sys.argv[sys.argv.index("--filter") + 1] if "--filter" in sys.argv else None
    if flt in args:
        args.remove(flt)
    rom = ndspy.rom.NintendoDSRom.fromFile(args[0] if args else ROM)
    print(f"title={rom.name!r} code={rom.idCode!r} arm9={len(rom.arm9)} arm7={len(rom.arm7)} "
          f"ov9={len(rom.loadArm9Overlays())} files={len(rom.files)}")
    for fid, path in walk(rom.filenames):
        if flt and flt not in path:
            continue
        data = rom.files[fid]
        magic = data[:4]
        note = ""
        if data[:1] in (b"\x10", b"\x11") and len(data) > 4:
            size = int.from_bytes(data[1:4], "little")
            note = f" lz{data[0]:02x}->{size}"
        print(f"{fid:5d} {len(data):9d} {magic!r:12} {path}{note}")


if __name__ == "__main__":
    main()
