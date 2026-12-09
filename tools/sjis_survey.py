"""sjis_survey.py: count Shift-JIS Japanese text in every NitroFS file and in arm9/overlays.

    python -X utf8 tools/sjis_survey.py [--min 3] [--show PATH]
Per file: number of runs of >= MIN Japanese chars (kana, kanji, JP punctuation as 2-byte SJIS) and total chars.
--show PATH prints the runs of one file (or 'arm9') with offsets."""
import sys
from pathlib import Path

import ndspy.rom

sys.path.insert(0, str(Path(__file__).parent))
from nds_ls import ROM, walk  # noqa: E402


def is_lead(b):
    return 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xEF


def runs(data, minc):
    i, out, n = 0, [], len(data)
    while i < n - 1:
        j, chars = i, 0
        while j < n - 1 and is_lead(data[j]) and 0x40 <= data[j + 1] <= 0xFC and data[j + 1] != 0x7F:
            j += 2
            chars += 1
        if chars >= minc:
            try:
                out.append((i, data[i:j].decode("cp932")))
            except UnicodeDecodeError:
                pass
            i = j
        else:
            i += 1
    return out


def main():
    minc = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 3
    show = sys.argv[sys.argv.index("--show") + 1] if "--show" in sys.argv else None
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    items = [("arm9", rom.loadArm9().save(compress=False))]
    for k, ov in rom.loadArm9Overlays().items():
        ov.data and items.append((f"overlay9_{k}", bytes(ov.data)))
    items += [(p, rom.files[f]) for f, p in walk(rom.filenames)]
    for path, data in items:
        if show and path != show:
            continue
        r = runs(bytes(data), minc)
        if show:
            for off, s in r:
                print(f"{off:06x} {s}")
        elif r:
            print(f"{len(r):5d} {sum(len(s) for _, s in r):7d} {path}")


if __name__ == "__main__":
    main()
