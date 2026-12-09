"""The dump in rom/ is the one rom.sha1 pins (skips when the ROM is absent, e.g. on a fresh clone)."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_rom  # noqa: E402

ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"


@pytest.mark.skipif(not ROM.exists(), reason="no ROM")
def test_rom_hash():
    check_rom.check()
