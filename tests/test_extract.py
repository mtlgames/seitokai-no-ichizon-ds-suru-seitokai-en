"""Extraction: script/*.json matches the ROM (every jp re-encodes to the original bytes), the data-file formats
rebuild byte-identically, and the text ranges are fully covered (no Japanese left outside the extracted sources)."""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import datafiles  # noqa: E402
import extract  # noqa: E402
import script as sc  # noqa: E402

pytestmark = pytest.mark.skipif(not extract.ROM.exists(), reason="no ROM")

JP2 = re.compile(rb"(?:[\x82\x83\x88-\x9f\xe0-\xea][\x40-\xfc]|\x81[\x40-\xac]){2}")
# files whose Shift-JIS-looking runs are not text: graphics, palettes, fonts (glyph code maps), audio, portraits
# pointed-to runs that are code, not text: a function whose first instructions decode as Shift-JIS
ARM9_CODE_NOISE = {0x04EF4C}   # 0x0204EF4C: ldr ip,[r0,#0x8c]; str ip,[r1]... ("限仙"), a function-pointer literal
NONTEXT_EXT = {".NCBR", ".NCLR", ".NCGR", ".NSCR", ".NCER", ".NANR", ".NFTR", ".ahx", ".adx", ".sdat", ".spp"}


@pytest.fixture(scope="module")
def rom():
    return extract.load_rom()


@pytest.fixture(scope="module")
def docs(rom):
    return extract.documents(rom)


def test_counts(docs):
    assert len(docs) == 223
    assert sum(len(e) for _, _, e in docs) == 20337


def test_ids_unique(docs):
    ids = [e["id"] for _, _, ents in docs for e in ents]
    assert len(ids) == len(set(ids))


def test_json_matches_rom(docs):
    """the committed script/ files hold every string with the ROM's jp (English is free)"""
    for path, source, ents in docs:
        assert path.exists(), f"{path} missing: run tools/extract.py"
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert doc["file"] == source
        assert [(e["id"], e["jp"]) for e in doc["entries"]] == [(e["id"], e["jp"]) for e in ents], path


def test_no_stray_json(docs):
    known = {p for p, _, _ in docs}
    assert {p for p in extract.SCRIPT_DIR.rglob("*.json")} == known


@pytest.mark.parametrize("path", list(datafiles.FILES))
def test_datafile_roundtrip(rom, path):
    data = bytes(rom.getFileByName(path))
    strings_of, rebuild = datafiles.FILES[path]
    strings = strings_of(data)
    assert rebuild(data, strings) == data
    for s in strings:
        assert sc.encode(sc.decode(s)) == s
    # and with every string changed in length
    longer = [s + b"AB" for s in strings]
    assert strings_of(rebuild(data, longer)) == longer


def test_arm9_strings(rom):
    arm9 = rom.loadArm9().save(compress=False)
    found = datafiles.arm9_strings(arm9)
    assert len(found) == 98
    for off, s, ptrs in found:
        assert sc.encode(sc.decode(s, lf=True), lf=True) == s
        assert len(ptrs) == 1, hex(off)


def test_arm9_coverage(rom):
    """every NUL-terminated Japanese string in arm9's string section is extracted (reached by a pointer, or listed
    as unreferenced data); outside the section no pointer reaches a Japanese string"""
    arm9 = rom.loadArm9().save(compress=False)
    lo, hi = datafiles.ARM9_TEXT
    found = {o for o, _, _ in datafiles.arm9_strings(arm9)}
    for start, s in datafiles._nul_runs(arm9, lo, hi):
        if JP2.search(s):
            assert start in found, f"arm9 {start:06X} not extracted: {sc.decode(s, lf=True)}"
    refs = {int.from_bytes(arm9[o:o + 4], "little") - datafiles.ARM9_BASE for o in range(0, len(arm9) - 3, 4)}
    for start, s in datafiles._nul_runs(arm9, 0, len(arm9) - 2):
        if start in refs and JP2.search(s) and not lo <= start < hi and start not in ARM9_CODE_NOISE:
            pytest.fail(f"pointed-to Japanese outside ARM9_TEXT at {start:06X}: {sc.decode(s, lf=True)}")


def test_overlay_has_no_text(rom):
    for k, ov in rom.loadArm9Overlays().items():
        data = bytes(ov.data)
        for start, s in datafiles._nul_runs(data, 0, len(data) - 2):
            assert not re.search(rb"(?:[\x82\x83][\x40-\xfc]){2}", s), f"overlay {k} {start:x}: kana run"


def test_every_file_with_japanese_is_covered(rom, docs):
    sources = {s for _, s, _ in docs} | set(f for f in extract.nitro_files(rom, "_Data/Script/"))
    for path, data in extract.nitro_files(rom, "").items():
        if path in sources or Path(path).suffix in NONTEXT_EXT:
            continue
        m = re.search(rb"(?:[\x82\x83][\x40-\xfc]){3}", data)   # three kana in a row
        assert not m, f"{path} at {m.start():#x}: {data[m.start():m.start() + 16]}"


def test_banner_slots_identical(rom):
    titles = datafiles.banner_titles(rom.iconBanner)
    assert len(set(titles)) == 1
