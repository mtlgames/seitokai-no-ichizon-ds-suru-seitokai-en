"""make_stress.py: stress saves for phase 8 (worst cases for the load/save cards, status and Harem Vision).

    python -X utf8 tools/debug/make_stress.py [--base work/saves/slot1_0402.dsv]

Writes work/saves/stress_slots.dsv: all four slots used (copied from the game-written slot 1 of the base: the slot
table entry at 0x9064 and the slot header + play data at 0x98BC (stride 0xA30)), then each slot's play data edited
(checksum recomputed as save.py does). The 0x31C-byte blocks at 0x917C / 0x95A0 (u16 sum at +0x318) are not
copied: a game-written second save filled 0x95A0, but a 0x424 stride for four slots would run into slot 1's data.
  slot 1  4/1, every heroine level 1
  slot 2 12/4, every heroine level 99
  slot 3  3/4
  slot 4 10/3
Playtime is not mapped: not P+0x479..0x47B (no change on the card), and P+0x508 and both header words before P are
1 = used flags (0 or another value hides the slot). Its digits are fixed width, so its value can't change the layout.
Then boot it: warp.lua SCENE='load' --sav work/saves/stress_slots.dsv (cards), 'menu_save', 'status', 'menu_harem'.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/debug"))
import save  # noqa: E402

TABLE, TABLE_STRIDE = 0x9064, 8
HDR, HDR_STRIDE = 0x98BC, 0xA30
HEROINES = range(0, 10)

CASES = {1: dict(month=4, week=1, level=1),
         2: dict(month=12, week=4, level=99),
         3: dict(month=3, week=4, level=None),
         4: dict(month=10, week=3, level=None)}


def copy_slot(data, src, dst):
    for base, stride, size in ((TABLE, TABLE_STRIDE, TABLE_STRIDE), (HDR, HDR_STRIDE, HDR_STRIDE)):
        a, b = base + stride * (src - 1), base + stride * (dst - 1)
        data[b:b + size] = data[a:a + size]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default=str(ROOT / "work/saves/slot1_0402.dsv"))
    ap.add_argument("--out", default=str(ROOT / "work/saves/stress_slots.dsv"))
    a = ap.parse_args()
    data = save.load(a.base)
    assert save.used(data, 1), "base must have slot 1 used"
    for slot in (2, 3, 4):
        copy_slot(data, 1, slot)
    for slot, c in CASES.items():
        p = save.p_base(slot)
        data[p + save.MONTH], data[p + save.WEEK] = c["month"], c["week"]
        if c["level"] is not None:
            for n in HEROINES:
                data[p + save.LEVEL + n] = c["level"]
        data[p + save.P_SIZE:p + save.P_SIZE + 4] = save.checksum(data, slot).to_bytes(4, "little")
    Path(a.out).write_bytes(bytes(data))
    save.show(data)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
