"""Identity build: unpack + repack with no edits gives the original ROM byte for byte (skips without the ROM)."""
import sys
from pathlib import Path

import ndspy.codeCompression as cc
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.exists(), reason="no ROM")


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


def test_identity_build(orig):
    built = build.build(orig, identity=True)
    assert len(built) == len(orig)
    assert built == orig, f"first difference at {build.first_diff(built, orig):#x}"


def test_identity_after_touching_every_file(orig):
    """Writing every NitroFS file back (as the text inserter will) must not move anything."""
    rom = build.unpack(orig)
    rom.files = [bytes(f) for f in rom.files]
    assert build.repack(rom, orig) == orig


@pytest.fixture(scope="module")
def english(orig):
    return build.build(orig)


def test_english_build_rom_check(orig, english):
    """pipeline.md §Checks: arm9 changes only where logged (romdiff), appended blocks reserved, NitroFS as meant,
    header and banner only in their allowed fields. Not marked slow: the pre-commit check must run it (~10 s)."""
    assert build.rom_check(orig, english) == []


def test_banner_title_is_english(english):
    """script/banner.json's English in all 6 title slots of both banner copies, CRC16 valid"""
    import json
    import struct
    import datafiles
    import insert
    en = json.loads((ROOT / "script/banner.json").read_text(encoding="utf-8"))["entries"][0]["en"]
    rom = build.unpack(english)
    for ban in (rom.iconBanner, rom.getFileByName(insert.BANNER_FILE)):
        assert datafiles.banner_titles(ban) == [en.replace("[n]", "\n")] * 6
        pos, lo, hi = datafiles.BANNER_CRC
        assert struct.unpack_from("<H", ban, pos)[0] == datafiles.crc16(ban[lo:hi])


def test_relocated_arm9_strings_are_reached(english):
    """Every arm9 string over its in-place budget: each extracted pointer now leads to its English, NUL-ended,
    inside an appended block below the raised arena-lo."""
    import arm9log
    import datafiles
    import insert
    import script as sc
    import vwf
    code = build.unpack(english).loadArm9()
    lo = arm9log.word(code, vwf.ARENA_LO_LIT)
    moved = 0
    for e in next(es for s, es in insert.load_docs() if s == "arm9"):
        b = insert.even(sc.encode(e["en"], lf=True)) if e.get("en") else b""
        if len(b) <= e["bytes"]:
            continue
        moved += 1
        for p in e["ptrs"]:
            addr = arm9log.word(code, datafiles.ARM9_BASE + int(p, 16))
            assert vwf.HOOK_AT <= addr < lo, e["id"]
            s = arm9log.section_at(code, addr, len(b) + 1)
            o = addr - s.ramAddress
            assert bytes(s.data[o:o + len(b) + 1]) == b + b"\0", e["id"]
    assert moved


def test_arm9_recompress_keeps_code(orig):
    """ndspy's BLZ recompression is not byte-exact for this arm9 (docs/re/rom.md), but must decode to the same
    code: a build that patches arm9 relies on that."""
    rom = build.unpack(orig)
    code = cc.decompress(rom.arm9)
    assert cc.decompress(cc.compress(code, True)) == code
