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
    assert insert.apply(rom, insert.en_text, docs=docs) == 0
    assert all(bytes(rom.getFileByName(s)) == b for s, b in before.items())


def test_qa_override_hits_its_string_only(docs):
    rom = extract.load_rom()
    orig = sc.parse_file(WEEK0, rom.getFileByName(WEEK0))
    insert.apply(rom, insert.en_text, qa={"Other/Week/000:0059": "Hello there[n]line two"}, docs=docs)
    new = sc.parse_file(WEEK0, rom.getFileByName(WEEK0))
    diffs = [(n, a, b) for n, ((_, a), (_, b)) in enumerate(zip(orig[0][1].cmds, new[0][1].cmds)) if a != b]
    assert len(diffs) == 1 and diffs[0][0] == 59
    assert [p.raw for p in diffs[0][2] if isinstance(p, sc.Str)] == [b"Hello there\x1b\x01line two"]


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
