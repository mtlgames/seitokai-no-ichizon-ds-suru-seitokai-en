"""save.py: read and edit a game-written save (DeSmuME .dsv: 64 KiB EEPROM + DeSmuME footer). Layout: tools/debug/save_layout.md.

    python -X utf8 tools/debug/save.py show SAVE.dsv
    python -X utf8 tools/debug/save.py edit BASE.dsv OUT.dsv [--slot 1] [--month 7 --week 4] [--level CHARA=LV]..
                                       [--set OFF=VAL]..
Always start from a save the game wrote (work/saves/slot1_0402.dsv: slot 1 saved on the 4/2 map; regenerate with
tools/debug/make_saves.py), never from zeros:
the slot table and per-slot header must say the slot is in use. Each slot's play data P (0x50C bytes) is followed by
a u32 checksum = byte sum of P (slot 1 of the fixture: 41; with one level poked to 5: 46); edit recomputes it. A save
with a wrong sum is ignored (the title shows no つづきから).
--set takes play-data offsets (P+OFF, the RAM block at 0x020CA6A8; docs/re/state.md), hex or decimal."""
import argparse
import sys
from pathlib import Path

EEPROM = 0x10000
SLOT_P = 0x98CC        # slot 1's copy of the play data P (RAM 0x020CA6A8); verified by month/week and a level poke
SLOT_STRIDE = 0xA30    # slot 2's P at 0xA2FC
MONTH, WEEK, LEVEL = 0x464, 0x465, 0x12C
P_SIZE = 0x50C         # then u32 checksum (byte sum of P)


def checksum(data, slot):
    b = p_base(slot)
    return sum(data[b:b + P_SIZE]) & 0xFFFFFFFF


def stored_sum(data, slot):
    return int.from_bytes(data[p_base(slot) + P_SIZE:p_base(slot) + P_SIZE + 4], "little")


def p_base(slot):
    if not 1 <= slot <= 4:
        raise SystemExit("slot is 1-4")
    return SLOT_P + (slot - 1) * SLOT_STRIDE


def load(path):
    data = bytearray(Path(path).read_bytes())
    if len(data) < EEPROM:
        raise SystemExit(f"{path}: {len(data)} bytes, expected a 64 KiB save (+ DeSmuME footer)")
    return data


def used(data, slot):
    # slot table at 0x9064 + 8*(slot-1): 1 once the slot holds a save (both observed saves)
    return data[0x9064 + 8 * (slot - 1)] == 1


def show(data):
    for slot in range(1, 5):
        b = p_base(slot)
        lv = {n: data[b + LEVEL + n] for n in range(40) if data[b + LEVEL + n]}
        ok = "sum ok" if stored_sum(data, slot) == checksum(data, slot) else "SUM BAD"
        print(f"slot {slot}: {'used' if used(data, slot) else 'empty'}  {data[b + MONTH]}/{data[b + WEEK]}"
              f"  {ok}  levels {lv}")


def num(s):
    return int(s, 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("save")
    e = sub.add_parser("edit")
    e.add_argument("base")
    e.add_argument("out")
    e.add_argument("--slot", type=int, default=1)
    e.add_argument("--month", type=int)
    e.add_argument("--week", type=int)
    e.add_argument("--level", action="append", default=[], help="CHARA=LV (character 0-99, level byte)")
    e.add_argument("--set", action="append", default=[], help="OFF=VAL, a byte at play-data offset OFF")
    a = ap.parse_args()
    if a.cmd == "show":
        show(load(a.save))
        return
    data = load(a.base)
    if not used(data, a.slot):
        raise SystemExit(f"slot {a.slot} is empty in {a.base}: save into it in game first, then edit")
    b = p_base(a.slot)
    if a.month is not None:
        if not 1 <= a.month <= 12:
            raise SystemExit("month 1-12")
        data[b + MONTH] = a.month
    if a.week is not None:
        if not 1 <= a.week <= 4:
            raise SystemExit("week 1-4")
        data[b + WEEK] = a.week
    for kv in a.level:
        c, v = (num(x) for x in kv.split("="))
        data[b + LEVEL + c] = v
    for kv in a.set:
        off, v = (num(x) for x in kv.split("="))
        if not 0 <= off < P_SIZE:
            raise SystemExit(f"offset {off:#x} outside the slot's play data (0-{P_SIZE - 1:#x})")
        data[b + off] = v & 0xFF
    data[b + P_SIZE:b + P_SIZE + 4] = checksum(data, a.slot).to_bytes(4, "little")
    Path(a.out).write_bytes(bytes(data))
    show(data)


if __name__ == "__main__":
    sys.exit(main())
