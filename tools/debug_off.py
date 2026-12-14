"""debug_off.py: exit 1 unless a built ROM is exactly the plain English build (release.py's debug_off step).

    python -X utf8 tools/debug_off.py [build/seitokai_en.nds]

The debug tool never enters the ROM: tools/debug/warp.lua and its helpers drive the game through RAM pokes in the
emulator (docs/re/state.md). What can reach a ROM is a QA build's text, `build.py --qa`, `--marker` or `--ruler`
written over the release path with --out. So this rebuilds from the clean dump and script/ in memory and compares
byte for byte; that also proves the build is reproducible.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import check_rom  # noqa: E402


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else build.OUT
    check_rom.check()
    fresh = build.build(build.ROM.read_bytes())
    have = path.read_bytes()
    if have != fresh:
        print(f"{path.name}: differs from a plain build at {build.first_diff(have, fresh):#x} "
              f"(sha1 {hashlib.sha1(have).hexdigest()[:8]} vs {hashlib.sha1(fresh).hexdigest()[:8]}): "
              f"a --qa/--marker/--ruler build, or script/ changed since it was built")
        return 1
    print(f"{path.name}: the plain English build (sha1 {hashlib.sha1(have).hexdigest()[:8]}), no QA text")
    return 0


if __name__ == "__main__":
    sys.exit(main())
