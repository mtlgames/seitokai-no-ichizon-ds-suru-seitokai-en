"""save.py: the checksum matches game-written saves, and an edited save loads in game with the edited values."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
sys.path.insert(0, str(ROOT / "tools"))
import save  # noqa: E402

FIXTURE = ROOT / "work/saves/slot1_0402.dsv"   # regenerate: python -X utf8 tools/debug/make_saves.py
ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"

pytestmark = pytest.mark.skipif(not FIXTURE.exists(), reason="no save fixture: run tools/debug/make_saves.py")


def test_fixture_checksum():
    data = save.load(FIXTURE)
    assert save.used(data, 1) and not save.used(data, 2)
    assert save.stored_sum(data, 1) == save.checksum(data, 1) > 0
    assert (data[save.p_base(1) + save.MONTH], data[save.p_base(1) + save.WEEK]) == (4, 2)


def test_edit_keeps_checksum(tmp_path):
    out = tmp_path / "ed.dsv"
    subprocess.check_call([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/save.py"), "edit", str(FIXTURE),
                           str(out), "--month", "10", "--week", "3", "--level", "1=7"], stdout=subprocess.DEVNULL)
    data = save.load(out)
    old = save.stored_sum(save.load(FIXTURE), 1)
    assert save.stored_sum(data, 1) == save.checksum(data, 1) == old + (10 - 4) + (3 - 2) + 7
    assert len(data) == len(FIXTURE.read_bytes())   # DeSmuME footer kept


@pytest.mark.slow
@pytest.mark.skipif(not ROM.exists(), reason="no ROM")
def test_edited_save_loads_in_game(tmp_path):
    from skill import SKILL
    ed = tmp_path / "ed.dsv"
    subprocess.check_call([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/save.py"), "edit", str(FIXTURE),
                           str(ed), "--month", "10", "--week", "3", "--level", "1=7"], stdout=subprocess.DEVNULL)
    out = ROOT / "work/qa/test_save_load"
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(ROM), "--out", str(out),
                    "--sav", str(ed), "--script", str(ROOT / "tools/debug/warp.lua"),
                    "--script", str(ROOT / "tools/debug/loadcheck.lua"), "--var", "SCENE='load'",
                    "--var", "MONTH=10", "--var", "WEEK=3", "--var", "LEVEL={[1]=7}", "--frames", "2600"],
                   check=True, capture_output=True)
    log = (out / "log.txt").read_text(encoding="utf-8")
    assert re.search(r"LOAD_OK f\d+ 10/3 proc=5", log), log
