"""check.py: the repo's one-command check (tests + text lint). The pre-commit hook runs it.

    python -X utf8 tools/check.py            # fast tests (ROM tests skip when rom/ is absent)
    python -X utf8 tools/check.py --slow     # also the slow tests (full rebuilds)

Exit code is pytest's (then the lint's, once tools/lint.py exists)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    args = [sys.executable, "-X", "utf8", "-m", "pytest", "-q", str(ROOT / "tests")]
    if "--slow" not in sys.argv:
        args += ["-m", "not slow"]
    rc = subprocess.call(args, cwd=ROOT)
    if rc:
        return rc
    lint = ROOT / "tools" / "lint.py"
    if lint.exists():
        rc = subprocess.call([sys.executable, "-X", "utf8", str(lint)], cwd=ROOT)
    if rc:
        return rc
    # the width gate: every text group has a measured box with a shot, no self-wrapping box unmarked
    # ($SKILL/scripts/boxes.py over tools/groups.py's work/text.tsv; skipped when the ROM or the skill is absent)
    rom = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from skill import SKILL
        boxes = Path(SKILL) / "scripts" / "boxes.py"
    except Exception:
        boxes = None
    if rom.exists() and boxes and boxes.exists():
        rc = subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "tools" / "groups.py")], cwd=ROOT,
                             stdout=subprocess.DEVNULL)
        rc = rc or subprocess.call([sys.executable, "-X", "utf8", str(boxes), str(ROOT / "work" / "text.tsv"),
                                    str(ROOT / "docs" / "boxes.tsv")], cwd=ROOT)
        if rc:
            return rc
    # merged English: control codes, glossary, honorifics, encodable characters (tools/batches.py)
    return subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "tools" / "batches.py"), "check"], cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main())
