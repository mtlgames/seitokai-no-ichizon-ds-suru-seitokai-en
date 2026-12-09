"""Every extracted string has a text group (tools/groups.py), and the pixel lint measures widths as the font draws."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import groups  # noqa: E402
import insert  # noqa: E402
import lint  # noqa: E402


def test_every_string_has_a_group():
    rom = extract.load_rom()
    docs = insert.load_docs()
    rows = groups.rows(rom, docs)
    n = sum(len(ents) for _, ents in docs)
    assert len(rows) == n - (len(groups.NOT_TEXT))
    assert {r[1] for r in rows} >= {"msg", "trial_msg", "msgex", "choice", "name", "nameplate", "motto", "dialog"}


def test_lint_widths():
    rom = extract.load_rom()
    t = lint.advance_tables(rom)
    assert lint.line_px("A2345678", t["1212"]) == 48     # ruler: 6 px per character
    assert lint.line_px("あい", t["1212"]) == 24
    assert lint.line_px("a b[c:14]", t["1212"]) == 6 + 3 + 6
    rows = [("x", "msg", "", "A2345678" * 4),   # 192 px
("y", "msg", "", "a[n]b[n]c[n]d")]
    errs = lint.check(rows, {"msg": {"px": "228", "lines": "3"}}, t)
    assert len(errs) == 1 and errs[0].startswith("y ")
    assert lint.check(rows, {"msg": {"px": "190"}}, t)[0].startswith("x ")
