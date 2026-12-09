"""make_saves.py: regenerate the save fixtures in work/saves/ (saves stay out of git; the pre-commit hook refuses them).

    python -X utf8 tools/debug/make_saves.py [--rom ROM]
blank.dsv       first boot with no save: the game formats the EEPROM (title scene, no --sav)
slot1_0402.dsv  New Game on the 4/2 map, X menu > セーブ > slot 1 > する (from blank.dsv)
Each is checked: blank has no used slot, slot1_0402 has slot 1 used, 4/2, checksum ok."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/debug"))
import save  # noqa: E402
from skill import SKILL  # noqa: E402

ROM = ROOT / "rom/Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
SAVES = ROOT / "work/saves"
SAVE_ROUTE = "200 -;8 x;90 -;8 a;150 -;8 a;90 -;8 left;40 -;8 a;300 -;8 a;200 -"


def emu(rom, out, scene, frames, sav=None, after=None):
    out = ROOT / "work/qa" / out
    shutil.rmtree(out, ignore_errors=True)
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), str(rom), "--out", str(out),
           "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE='{scene}'", "--frames", str(frames)]
    if sav:
        cmd += ["--sav", str(sav)]
    if after:
        cmd += ["--var", f"AFTER='{after}'"]
    subprocess.run(cmd, check=True, capture_output=True)
    return next(out.glob("*.dsv"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default=str(ROM))
    a = ap.parse_args()
    SAVES.mkdir(parents=True, exist_ok=True)
    blank = SAVES / "blank.dsv"
    shutil.copy(emu(a.rom, "mksave_blank", "title", 1000), blank)
    d = save.load(blank)
    assert not any(save.used(d, s) for s in range(1, 5)), "blank save has a used slot"
    s1 = SAVES / "slot1_0402.dsv"
    shutil.copy(emu(a.rom, "mksave_slot1", "map_0402", 2400, sav=blank, after=SAVE_ROUTE), s1)
    d = save.load(s1)
    b = save.p_base(1)
    assert save.used(d, 1) and (d[b + save.MONTH], d[b + save.WEEK]) == (4, 2), "slot 1 not saved on 4/2"
    assert save.stored_sum(d, 1) == save.checksum(d, 1)
    print(f"wrote {blank.relative_to(ROOT)}, {s1.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
