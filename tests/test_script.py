"""Script bytecode: parse/rebuild is byte-identical on every file, the field layouts agree with the game's own parsers
(run in unicorn by tools/script_emu.py), the text codec round-trips, and strings can change length."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import script as sc  # noqa: E402

ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
pytestmark = pytest.mark.skipif(not ROM.exists(), reason="no ROM")

# a 2-byte Shift-JIS kana/kanji/fullwidth punctuation pair, twice in a row
JP2 = re.compile(rb"(?:[\x82\x83\x88-\x9f\xe0-\xea][\x40-\xfc]|\x81[\x40-\xac]){2}")


@pytest.fixture(scope="module")
def files():
    import script_emu
    return script_emu.script_files()


def test_every_script_file(files):
    assert len(files) == 240   # Room 95, Week 32, Extra 23 (stubs), Theme 26, Chara 41, Trial packs 23


def test_roundtrip_every_file(files):
    for name, data in files.items():
        assert sc.build_file(name, sc.parse_file(name, data)) == data, name


def test_codec_roundtrip(files):
    n = 0
    for name, data in files.items():
        for _, s in sc.parse_file(name, data):
            for _, parts in s.cmds:
                for p in parts:
                    if isinstance(p, sc.Str):
                        t = sc.decode(p.raw)
                        assert sc.encode(t) == p.raw, (name, t)
                        assert "[$" not in t, (name, t)   # no byte the codec could not name
                        n += 1
    assert n == 19187


def test_no_japanese_outside_strings(files):
    """coverage inside script files: every byte is parsed, and no Japanese sits in a non-string field"""
    for name, data in files.items():
        for _, s in sc.parse_file(name, data):
            raw = b"".join(p for _, parts in s.cmds for p in parts if not isinstance(p, sc.Str)) + s.tail
            assert not JP2.search(raw), name
            if s.tail:
                assert name.endswith("Chara/10/01_0_000.dat") and s.tail == b"\x9c\x00\x00", name


def test_layouts_match_the_games_parsers(files):
    """every command starts where the game's own parse method (arm9 code in unicorn) says it does"""
    pytest.importorskip("unicorn")
    import faulthandler
    import script_emu
    # unicorn's mem_map raises and handles an SEH exception on Windows; faulthandler would print it as a crash
    was = faulthandler.is_enabled()
    faulthandler.disable()
    try:
        emu = script_emu.Emu()
    finally:
        if was:
            faulthandler.enable()
    checked = 0
    for name, data in files.items():
        for (_, ours), (label, unit) in zip(sc.parse_file(name, data), script_emu.units(name, data), strict=True):
            if unit[:4] == b"\xff\xff\xff\xff" and len(unit) < 32:
                continue
            _, cmds, end = emu.run_file(unit)
            assert [at for at, _, _ in cmds] + [end] == ours.offsets, label
            checked += 1
    assert checked >= 240 - 23


def test_strings_can_change_length(files):
    name = "_Data/Script/Other/Week/000.dat"
    units = sc.parse_file(name, files[name])
    s = units[0][1]
    strs = [p for _, parts in s.cmds for p in parts if isinstance(p, sc.Str)]
    strs[0].raw = sc.encode("A much longer English line than the original[n]with a second line")
    strs[1].raw = b""
    rebuilt = sc.parse(sc.build(s))
    assert [op for op, _ in rebuilt.cmds] == [op for op, _ in s.cmds]
    new = [p for _, parts in rebuilt.cmds for p in parts if isinstance(p, sc.Str)]
    assert sc.decode(new[0].raw).startswith("A much longer") and new[1].raw == b""
    assert [p.raw for p in new[2:]] == [p.raw for p in strs[2:]]


def test_pack_sizes_follow_changes(files):
    name = "_Data/Script/Trial/PackScript00.dat"
    units = sc.parse_file(name, files[name])
    p = next(p for _, parts in units[0][1].cmds for p in parts if isinstance(p, sc.Str))
    p.raw += b"x" * 40
    again = sc.parse_file(name, sc.build_file(name, units))
    assert [i for i, _ in again] == [i for i, _ in units]
    assert next(p for _, parts in again[0][1].cmds for p in parts if isinstance(p, sc.Str)).raw.endswith(b"x" * 40)


def test_codec_tokens():
    assert sc.encode("あ[n]い[c:14][c:08]A[$5B]") == "あ".encode("cp932") + b"\x1b\x01" + "い".encode("cp932") + \
        b"\x1b\x14\x1b\x08A["
    assert sc.decode(b"a\nb", lf=True) == "a[n]b" and sc.encode("a[n]b", lf=True) == b"a\nb"
    # 1B 14 takes the next 1B xx as its argument: 1B 14 1B 01 is speed 01, not a line break (Room/0404_01:0095)
    assert sc.decode(b"\x1b\x14\x1b\x01\x81B\x1b\x01") == "[c:14][c:01]。[n]"
    assert sc.encode("[c:14][c:01]") == b"\x1b\x14\x1b\x01"
    with pytest.raises(ValueError):
        sc.encode("é")
