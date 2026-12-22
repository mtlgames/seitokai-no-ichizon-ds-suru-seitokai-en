"""build.py: build the English ROM.

    python -X utf8 tools/build.py              # -> build/seitokai_en.nds
    python -X utf8 tools/build.py --identity   # repack with no edits; exit 1 unless byte-identical
    python -X utf8 tools/build.py --marker     # every line = its marker number -> build/seitokai_marker.nds
    python -X utf8 tools/build.py --ruler      # every string = a width ruler (insert.RULER) -> build/seitokai_ruler.nds
    ... --qa "ID=TEXT" [--qa ...] [--out F]    # override single lines (stress / width tests)

Pipeline: check the dump (rom.sha1) -> unpack with ndspy -> apply edits (tools/insert.py: script/**.json "en",
untranslated entries keep their original bytes) -> repack -> fix ndspy's two non-exact spots (docs/re/rom.md):
  - save() writes the ROM size word into the zero gap at 0x1000: restore the original 4 bytes;
  - save() does not pad to the cartridge size: pad with 0xFF up to len(orig).
The header CRC keeps the dump's value (flashcart menus and nds-bootstrap look a game up by it): the reserved header
bytes 0xBE absorb the difference (crc_fill).
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

import ndspy.rom
from ndspy._common import crc16

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_rom  # noqa: E402

ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
OUT = ROOT / "build" / "seitokai_en.nds"
IDENTITY_OUT = ROOT / "build" / "identity.nds"
MARKER_OUT = ROOT / "build" / "seitokai_marker.nds"


def unpack(data: bytes) -> ndspy.rom.NintendoDSRom:
    return ndspy.rom.NintendoDSRom(data)


def crc_fill(head, tail, want):
    """The 2 bytes that make the header CRC-16 of head + them + tail equal `want`."""
    def back(c, bits):  # undo `bits` zero-input steps
        for _ in range(bits):
            c = ((c ^ 0xA001) << 1 | 1) if c & 0x8000 else c << 1
        return c
    for b in reversed(tail):
        want = back(want, 8) ^ b
    return (back(want, 16) ^ crc16(head)).to_bytes(2, "little")


def repack(rom: ndspy.rom.NintendoDSRom, orig: bytes) -> bytes:
    """ndspy save() plus the two fixes that make an unedited repack byte-identical, and the dump's header CRC."""
    out = bytearray(rom.save())
    out[0x1000:0x1004] = orig[0x1000:0x1004]
    if orig[0xBE:0xC0] != b"\0\0":
        sys.exit("reserved header bytes 0xBE are in use: can't keep the dump's header CRC there")
    out[0xBE:0xC0] = crc_fill(out[:0xBE], out[0xC0:0x15E], struct.unpack_from("<H", orig, 0x15E)[0])
    struct.pack_into("<H", out, 0x15E, crc16(out[:0x15E]))
    if len(out) > len(orig):
        sys.exit(f"built ROM is {len(out):#x} bytes, over the {len(orig):#x}-byte cartridge")
    out += b"\xFF" * (len(orig) - len(out))
    return bytes(out)


def apply_edits(rom: ndspy.rom.NintendoDSRom, marker: bool = False, qa=None, ruler: bool = False) -> None:
    """Every change to the ROM goes here: the English font (tools/font.py), the message-window VWF hook
    (tools/vwf.py, after the font: its width tables come from it), the text of script/**.json (tools/insert.py)."""
    import font
    import insert
    import vwf
    import arm9log
    arm9log.WRITES.clear()
    insert.ARM9_RELOCATED.clear()
    text_for = insert.en_text
    if ruler:
        import groups
        text_for = insert.ruler_text({r[0]: r[1] for r in groups.rows(rom)})
    font.apply(rom, log=print)
    vwf.apply(rom, log=print)
    if marker:
        insert.write_marker_ids(ROOT / "work" / "marker_ids.tsv")
        text_for = insert.marker_text()
    insert.apply(rom, text_for, qa=qa, log=print)
    if not (marker or ruler):
        import gfx
        gfx.apply(rom, log=print)
    if insert.ARM9_RELOCATED:
        print(f"arm9: {len(insert.ARM9_RELOCATED)} strings relocated to a new autoload block")


def allowed_files():
    """NitroFS files the build may change: the fonts and every file the text comes from."""
    import datafiles
    import font
    import gfx
    import insert
    return (set(font.FONTS) | set(datafiles.FILES) | {insert.BANNER_FILE} | gfx.files()
            | {s for s, _ in insert.load_docs() if s.startswith("_Data/")})


def rom_check(orig: bytes, built: bytes, english: bool = True) -> list:
    """pipeline.md §Checks, ROM level: arm9 main section vs the write log (romdiff.py), appended blocks, NitroFS,
    and (English builds) no Japanese that an arm9 pointer still reaches (jp_left.py)."""
    import arm9log
    return arm9log.check(orig, built, allowed_files(), english)


def build(orig: bytes, identity: bool = False, marker: bool = False, qa=None, ruler: bool = False) -> bytes:
    rom = unpack(orig)
    if not identity:
        apply_edits(rom, marker=marker, qa=qa, ruler=ruler)
    return repack(rom, orig)


def first_diff(a: bytes, b: bytes) -> int:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--identity", action="store_true", help="repack with no edits and compare to the original")
    ap.add_argument("--marker", action="store_true",
                    help="marker build: every line becomes its marker number + filler -> build/seitokai_marker.nds")
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT",
                    help="override one entry's text (script codec), e.g. --qa \"Other/Week/000:0059=Hello[n]world\"")
    ap.add_argument("--ruler", action="store_true",
                    help="ruler build: every string becomes a width ruler (insert.RULER) -> build/seitokai_ruler.nds")
    ap.add_argument("--out", type=Path, help="output path (default by mode)")
    args = ap.parse_args()
    qa = dict(a.split("=", 1) for a in args.qa)

    check_rom.check()
    orig = ROM.read_bytes()
    built = build(orig, identity=args.identity, marker=args.marker, qa=qa, ruler=args.ruler)
    out = args.out.resolve() if args.out else (IDENTITY_OUT if args.identity else MARKER_OUT if args.marker else
                                               ROOT / "build" / "seitokai_ruler.nds" if args.ruler else OUT)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(built)
    sha1 = hashlib.sha1(built).hexdigest()
    print(f"{out.relative_to(ROOT)}  {len(built):,} bytes  sha1 {sha1}")
    if args.identity:
        if built != orig:
            i = first_diff(built, orig)
            print(f"NOT identical: first difference at {i:#x} (sizes {len(built):#x} / {len(orig):#x})")
            return 1
        print("identical")
        return 0
    problems = rom_check(orig, built, english=not (args.marker or args.ruler or qa))
    for p in problems:
        print(f"ROM CHECK: {p}")
    print(f"rom check: {'FAILED' if problems else 'ok'} (arm9 romdiff with build/arm9_writes.txt, blocks, NitroFS)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
