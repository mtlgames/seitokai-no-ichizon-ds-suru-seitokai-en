"""Graphics redraws (tools/gfx.py): RGCN decode/encode roundtrips byte-exact (linear and tiled, 4 and 8 bpp), every
row with English fits its rect and changes no pixel outside it, and the file keeps its size."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import gfx  # noqa: E402

pytestmark = pytest.mark.skipif(not extract.ROM.exists(), reason="no ROM")

SAMPLES = ["_Data/EventMain/Event_00_370.NCBR",  # 8bpp linear
           "_Data/Menu/Menu.NCBR",  # 4bpp linear
           "_Data/Title/Title_BG_00_m.NCGR"]  # tiled


@pytest.fixture(scope="module")
def rom():
    return extract.load_rom()


@pytest.mark.parametrize("path", SAMPLES)
def test_roundtrip(rom, path):
    data = bytes(rom.getFileByName(path))
    vals, w, h, g = gfx.decode(data)
    assert gfx.encode(data, vals, w, g) == data


def test_rows_stay_in_their_rect(rom):
    n = 0
    for path, new, _, _, grp, row in gfx.edits(rom.getFileByName):
        old = bytes(rom.getFileByName(path))
        assert len(new) == len(old), path
        a, b = gfx.decode(old), gfx.decode(new)
        assert not gfx.diff_outside(a[0], b[0], gfx.rects(grp, row), a[1]), path
        assert a[0] != b[0], f"{path}: nothing drawn"
        n += 1
    assert n == sum(1 for grp in gfx.groups() for r in gfx.rows(grp) if r["en"].strip())
