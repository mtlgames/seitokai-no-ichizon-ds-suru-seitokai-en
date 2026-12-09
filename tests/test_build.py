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


def test_arm9_recompress_keeps_code(orig):
    """ndspy's BLZ recompression is not byte-exact for this arm9 (docs/re/rom.md), but must decode to the same
    code: a build that patches arm9 relies on that."""
    rom = build.unpack(orig)
    code = cc.decompress(rom.arm9)
    assert cc.decompress(cc.compress(code, True)) == code
