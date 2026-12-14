"""Insertion (tools/insert.py): untranslated entries leave the ROM unchanged, a changed entry lands in exactly its own
string, the marker build tags every entry, and the NFTR reader/writer roundtrips."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import extract  # noqa: E402
import insert  # noqa: E402
import script as sc  # noqa: E402
from nftr import NFTR  # noqa: E402

pytestmark = pytest.mark.skipif(not extract.ROM.exists(), reason="no ROM")

WEEK0 = "_Data/Script/Other/Week/000.dat"


@pytest.fixture(scope="module")
def docs():
    return insert.load_docs()


def test_no_english_changes_nothing(docs):
    rom = extract.load_rom()
    before = {s: bytes(rom.getFileByName(s)) for s, _ in docs if s.startswith("_Data/")}
    blank = [(s, [{**e, "en": ""} for e in es]) for s, es in docs]  # the repo's English, emptied
    assert insert.apply(rom, insert.en_text, docs=blank) == 0
    assert all(bytes(rom.getFileByName(s)) == b for s, b in before.items())


def test_qa_override_hits_its_string_only(docs):
    rom = extract.load_rom()
    orig = sc.parse_file(WEEK0, rom.getFileByName(WEEK0))
    blank = [(s, [{**e, "en": ""} for e in es]) for s, es in docs]  # so the repo's English can't change other strings
    insert.apply(rom, insert.en_text, qa={"Other/Week/000:0059": "Hello there[n]line two"}, docs=blank)
    new = sc.parse_file(WEEK0, rom.getFileByName(WEEK0))
    diffs = [(n, a, b) for n, ((_, a), (_, b)) in enumerate(zip(orig[0][1].cmds, new[0][1].cmds)) if a != b]
    assert len(diffs) == 1 and diffs[0][0] == 59
    assert [p.raw for p in diffs[0][2] if isinstance(p, sc.Str)] == [b"Hello there`\x1b\x01line two"]


def test_even_pads_to_units():
    e = insert.even
    assert e(b"ab") == b"ab"
    assert e(b"abc") == b"abc`"
    assert e(b"a\x1b\x01bc") == b"a`\x1b\x01bc"
    assert e("a会b".encode("cp932")) == b"a`" + "会".encode("cp932") + b"b`"
    jp = "会長[n]です".replace("[n]", "\x1b\x01")
    assert e(jp.encode("cp932")) == jp.encode("cp932")   # all-2-byte text is unchanged


def test_vwf_patch():
    import struct

    import font
    import vwf
    rom = extract.load_rom()
    font.apply(rom)
    vwf.apply(rom)
    arm9 = rom.loadArm9()
    hook = [s for s in arm9.sections if s.ramAddress == vwf.HOOK_AT]
    assert len(hook) == 1 and len(hook[0].data) % 32 == 0
    lit = vwf._word(arm9, vwf.ARENA_LO_LIT)
    assert struct.unpack_from("<I", lit[0].data, lit[1])[0] == vwf.HOOK_AT + len(hook[0].data)
    f = NFTR(rom.getFileByName(vwf.FONT))
    code_len = len(vwf._asm(vwf.HOOK_ASM, vwf.HOOK_AT))
    table = hook[0].data[code_len:code_len + 256]
    assert table[ord("M")] == f.width(f.cmap[ord("M")])[2] and table[ord("`")] == 0 and table[0] == 0
    with pytest.raises(ValueError):
        vwf.apply(rom)   # a second patch finds the patched words and refuses


def test_rotated_font_advances_along_rows():
    """Font1010ROT90 (the sideways #700 units): advance = CWDH left + ink rows, not the cross-axis CWDH width + 1
    (that drew English on a ~8-10 px pitch); left shifts along the reading axis, so i (left 2) needs 3 or it fuses
    into the next letter; M/W/m/w are the 5 px wide shapes; the VWF rotated table follows the font."""
    import font
    import vwf
    rom = extract.load_rom()
    orig = NFTR(rom.getFileByName(vwf.FONT_ROT))
    font.apply(rom)
    f = NFTR(rom.getFileByName(vwf.FONT_ROT))
    w = {c: f.width(f.cmap[ord(c)]) for c in "oiMm "}
    assert w["o"] == (1, 7, 5) and w["i"] == (2, 9, 3) and w["M"][2] == 6 and w["m"][2] == 6 and w[" "][2] == font.SPACE
    up = [orig.bitmap(orig.cmap[ord("o")])[r] for r in range(9)]
    assert f.bitmap(f.cmap[ord("o")]) == up   # untouched glyphs keep their bitmaps
    assert vwf.width_table(f, vwf.CELL_ROT)[ord("m")] == 6


def test_dialogue_letters_redrawn():
    """Font1212 A-Z a-z ' " are tools/font_glyphs.py's shapes (advance = width + 1); digits keep the game's
    glyphs; Font1010 keeps its own letters; the VWF table follows the redrawn advances."""
    import font
    import font_glyphs
    import vwf
    rom = extract.load_rom()
    orig = NFTR(rom.getFileByName(font.LETTERS_FONT))
    small_orig = NFTR(rom.getFileByName("_Data/font/Font1010.NFTR"))
    font.apply(rom)
    f = NFTR(rom.getFileByName(font.LETTERS_FONT))
    shapes = font_glyphs.glyphs(f.cell_w, f.cell_h)
    for ch in "AMWmwgj'":
        cell, w = shapes[ch]
        assert f.bitmap(f.cmap[ord(ch)]) == cell and f.width(f.cmap[ord(ch)]) == (0, w, w + 1)
    assert f.width(f.cmap[ord("M")])[2] == 8 and f.width(f.cmap[ord("o")])[2] == 6
    assert f.bitmap(f.cmap[ord("5")]) == orig.bitmap(orig.cmap[ord("5")])
    small = NFTR(rom.getFileByName("_Data/font/Font1010.NFTR"))
    assert small.bitmap(small.cmap[ord("M")]) == small_orig.bitmap(small_orig.cmap[ord("M")])
    assert vwf.width_table(f, 12)[ord("m")] == 8


def test_qa_unknown_id_fails(docs):
    with pytest.raises(ValueError, match="not found"):
        insert.apply(extract.load_rom(), insert.en_text, qa={"nope:0000": "x"}, docs=docs)


def test_marker_text_tags_every_entry(docs):
    f = insert.marker_text(docs)
    ids = insert.marker_ids(docs)
    skipped = 0
    for _, ents in docs:
        for e in ents:
            t = f(e)
            if t is None:
                skipped += 1
                continue
            assert t.startswith("＃" + str(ids[e["id"]]).translate(insert.FW))
            sc.encode(t)   # encodable
    assert skipped < 30   # arm9 strings too short for their tag keep the original


def test_nftr_roundtrip():
    rom = extract.load_rom()
    data = bytes(rom.getFileByName("_Data/font/Font1212.NFTR"))
    f = NFTR(data)
    assert len(f.cmap) == 7111
    g = f.cmap[ord("A")]
    f.set_bitmap(g, f.bitmap(g))
    f.set_width(g, *f.width(g))
    assert f.save() == data
