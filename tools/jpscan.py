"""jpscan.py: exit 1 when a built ROM still holds Japanese in any string the game shows (release.py's jp_left step).

    python -X utf8 tools/jpscan.py [build/seitokai_en.nds]

Reads the text back out of the built ROM with the game's own formats, not from script/: every string of every
_Data/Script/**.dat (tools/script.py: msg, choice and pack strings), the data files (tools/datafiles.py: name
plates, Book gallery, proposals), the six banner title slots, and every arm9 string a pointer still reaches
(datafiles.arm9_strings). A whole-ROM jp_left.py --sjis run is noise here: graphics, fonts and compressed data decode
to false kana runs. Graphics text is checked by visual QA, not here.
"""
import re
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import datafiles  # noqa: E402
import script  # noqa: E402

JP = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")   # kana, kanji, half-width katakana


def names(folder, prefix=""):
    for n in folder.files:
        yield prefix + n
    for fn, f in folder.folders:
        yield from names(f, prefix + fn + "/")


def strs(x):
    if isinstance(x, script.Str):
        yield x
    elif isinstance(x, (list, tuple)):
        for y in x:
            yield from strs(y)


def text(s):
    return s if isinstance(s, str) else bytes(s).decode("cp932", "replace")


def scan(rom):
    """-> (strings read, [(where, text)] holding Japanese)"""
    seen, bad = 0, []
    for n in names(rom.filenames):
        if n.startswith("_Data/Script/") and n.endswith(".dat"):
            for idx, sc in script.parse_file(n, rom.getFileByName(n)):
                for s in strs(sc.cmds):
                    seen += 1
                    if JP.search(t := script.decode(s.raw)):
                        bad.append((n + (f"#{idx}" if idx is not None else ""), t))
    for path, (get, _) in datafiles.FILES.items():
        for s in get(rom.getFileByName(path)):
            seen += 1
            if JP.search(t := text(s)):
                bad.append((path, t))
    for t in datafiles.banner_titles(bytes(rom.iconBanner)):
        seen += 1
        if JP.search(t):
            bad.append(("banner", t))
    arm9 = bytes(rom.loadArm9().sections[0].data)
    for off, raw, ptrs in datafiles.arm9_strings(arm9):
        seen += 1
        if ptrs and JP.search(t := text(raw)):
            bad.append((f"arm9 {off:06X}", t))
    return seen, bad


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else ROOT / "build/seitokai_en.nds"
    seen, bad = scan(ndspy.rom.NintendoDSRom.fromFile(path))
    for where, t in bad:
        print(f"JAPANESE {where}: {t[:80]!r}")
    print(f"{path.name}: {seen} strings read, {len(bad)} with Japanese")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
