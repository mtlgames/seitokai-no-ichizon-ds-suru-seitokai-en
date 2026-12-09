"""The debug tool's scene list matches the ROM, and every scene row is well formed (skips without the ROM)."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
KINDS = {"title", "newgame", "script", "proc", "date", "boot"}


def rows():
    lines = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "name\tkind\tparams\tnote"
    return [ln.split("\t") for ln in lines[1:]]


def test_scene_rows():
    names = set()
    for r in rows():
        assert len(r) == 4, r
        name, kind, params, _ = r
        assert name not in names, name
        names.add(name)
        assert kind in KINDS, r
        p = dict(kv.split("=") for kv in params.split())
        if kind == "script":
            assert p["type"] in {"week", "room", "theme", "chara"} and "id" in p, r
        if kind == "proc":
            assert int(p["id"]) in range(0x17), r


@pytest.mark.skipif(not ROM.exists(), reason="no ROM")
def test_scenes_up_to_date():
    rc = subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/make_scenes.py"), "--check"])
    assert rc == 0, "tools/debug/scenes.tsv is stale: run tools/debug/make_scenes.py"
