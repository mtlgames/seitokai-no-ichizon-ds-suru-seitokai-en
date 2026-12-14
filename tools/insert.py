"""insert.py: put the text of script/**.json back into an unpacked ROM (called by tools/build.py).

A text function picks what each entry becomes: text_for(entry) -> str (codec of tools/script.py) or None (keep the
original bytes). Modes:
  en       the entry's "en" when it is non-empty, else the original (the normal build)
  marker   every entry becomes "<n>" + filler (the marker build: n = the entry's marker number, see marker_ids())
plus qa overrides {id: text} on top of either (build.py --qa ID=TEXT).

What goes where (docs/re/text-locations.md):
  script files   _Data/Script/**.dat: rebuilt with script.build_file (strings may grow; u8 length = 255 bytes max)
  data files     datafiles.FILES rebuild functions (counts and sizes recomputed)
  arm9 strings   even()-padded, in place up to the entry's "bytes" budget; longer ones move to a new autoload block
                 and every pointer the extractor found is repointed (_relocate); all arm9 writes go through
                 tools/arm9log.py
  banner         the cartridge banner (rom.iconBanner) and its copy _Data/Banner/Student.bnr: the title in all 6
                 language slots, CRC16 recomputed (datafiles.banner_rebuild)
Every source writes all of its entries that have text, or the build fails.
"""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import arm9log  # noqa: E402
import datafiles  # noqa: E402
import script as sc  # noqa: E402

SCRIPT_DIR = ROOT / "script"
BANNER_FILE = "_Data/Banner/Student.bnr"   # a copy of the cartridge banner (docs/re/text-locations.md)


def load_docs():
    """[(source, entries)] for every script/**.json, in a fixed order"""
    out = []
    for p in sorted(SCRIPT_DIR.rglob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out.append((d["file"], d["entries"]))
    return out


def marker_ids(docs=None):
    """{entry id: marker number}: entries numbered 1.. in load_docs() order"""
    docs = docs if docs is not None else load_docs()
    ids, n = {}, 0
    for _, ents in docs:
        for e in ents:
            n += 1
            ids[e["id"]] = n
    return ids


def en_text(e):
    return e["en"] or None


PAD = 0x60   # tools/font.py PAD: blank glyph, zero advance
ARM9_RELOCATED = []   # arm9 English over its in-place budget, moved to a new autoload block (_relocate)


def even(b: bytes) -> bytes:
    """Align encoded text to the engine's 2-byte units (docs/re/fonts.md): a control code (1B xx) or a 2-byte
    Shift-JIS character must start on an even offset and the string must end on one, else the layout loop reads it
    split across two units (a hidden line break, a broken glyph). Pads with the zero-width PAD byte. Even input with
    no single-byte characters (all Japanese text) comes back unchanged."""
    out, i = bytearray(), 0
    while i < len(b):
        c = b[i]
        wide = c == 0x1B or 0x81 <= c <= 0x9F or 0xE0 <= c <= 0xFC
        if wide and len(out) % 2:
            out.append(PAD)
        n = 2 if wide else 1
        out += b[i:i + n]
        i += n
    if len(out) % 2:
        out.append(PAD)
    return bytes(out)


FW = str.maketrans("0123456789", "０１２３４５６７８９")


def marker_text(docs=None):
    """Text function of the marker build: the first characters of each entry become "＃<n>" in full-width
    characters (2 bytes each: the message engine consumes text in 2-byte units, docs/re/fonts.md), the rest of the
    Japanese stays, so every box keeps its original size and shows its marker number (work/marker_ids.tsv maps
    number -> id). arm9 strings whose marker would pass their byte budget keep the original."""
    ids = marker_ids(docs)

    def text_for(e):
        tag = "＃" + str(ids[e["id"]]).translate(FW)
        jp = e["jp"]
        head, sep, rest = jp.partition("[n]")
        # drop as many leading characters as the tag adds, but never split a [..] token
        cut = 0
        while cut < len(head) and len(head[:cut]) < len(tag):
            if head[cut] == "[":
                break
            cut += 1
        t = tag + head[cut:] + sep + rest
        if "bytes" in e and len(sc.encode(t, lf=True)) > e["bytes"]:
            return None
        return t
    return text_for


# Ruler build (build.py --ruler): every string becomes a ruler, to measure where each box clips. Segments are a
# letter A.. then the digits 2-9 (1 is narrower): 6 px per character in Font1212, 5 in Font1010 (A, B.. and 2-9 are
# all the same width in each font; I is narrow, M is 7 px in Font1212's redrawn letters), so the last character still
# drawn reads as a pixel width: "C5" = 2 segments + 5 characters = 21 characters.
RULER = "".join(c + "23456789" for c in "ABCDEFGHJKLNOPQ")
RULER_LINES = {"msg": 4, "trial_msg": 4, "trial_band": 4, "trial_rot": 4, "trial_green": 4, "msgex": 4, "dialog": 4, "motto": 2,
               "proposal_slogan": 2,
               "proposal_aside": 2}
RULER_KEEP = {"date"}   # format strings (%d): keep the original
RULER_LINE_BYTES = 54   # Msg line buffer 0x38 bytes (docs/re/fonts.md)


def ruler_text(group_of):
    """Text function of the ruler build. group_of: {entry id: text group} (tools/groups.py)."""
    def text_for(e):
        g = group_of.get(e["id"])
        if g is None or g in RULER_KEEP:
            return None
        n = RULER_LINES.get(g, 1)
        per = RULER_LINE_BYTES
        if "bytes" in e:   # arm9 in place: lines + separators within the budget, even lengths
            per = min(per, (e["bytes"] - (n - 1)) // n // 2 * 2)
        return "[n]".join(RULER[:per] for _ in range(n))
    return text_for


def write_marker_ids(path, docs=None):
    docs = docs if docs is not None else load_docs()
    ids = marker_ids(docs)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("n\tid\tsource\tjp\n")
        for source, ents in docs:
            for e in ents:
                f.write(f"{ids[e['id']]}\t{e['id']}\t{source}\t{e['jp']}\n")


def _script_strs(path, units):
    """{entry id: Str} for one script file, numbered exactly as extract.script_entries numbers them"""
    base = path[len("_Data/Script/"):].rsplit(".", 1)[0]
    out = {}
    for idx, s in units:
        uid = base if idx is None else f"{base}#{idx}"
        for n, (op, parts) in enumerate(s.cmds):
            k = 0
            for p in parts:
                if not isinstance(p, sc.Str):
                    continue
                if p.role == "name":
                    out[f"{uid}:{n:04d}.name"] = p
                elif p.role == "choice":
                    out[f"{uid}:{n:04d}.c{k}"] = p
                    k += 1
                else:
                    out[f"{uid}:{n:04d}"] = p
    return out


def _relocate(code, moves, rom=None):
    """Put the strings of moves [(entry, bytes)] in a new autoload block at the main arena start (after the VWF block)
    and repoint every pointer the extractor found; raise the arena-lo literal over the block. The old Japanese stays
    in place, unreferenced: any other aligned word in arm9 or an arm9 overlay that still points at or into it fails
    the build (pipeline.md §Checks)."""
    import ndspy.code
    import vwf
    at = arm9log.word(code, vwf.ARENA_LO_LIT)
    if any(s.ramAddress <= at < s.ramAddress + len(s.data) for s in code.sections):
        raise ValueError(f"arm9 relocation: arena start {at:#x} is already used")
    blob, spans = bytearray(), []
    for e, b in moves:
        old, new = datafiles.ARM9_BASE + int(e["id"].split(":")[1], 16), at + len(blob)
        blob += b + b"\0" * (4 - len(b) % 4)   # NUL-terminated, word-aligned
        slots = [datafiles.ARM9_BASE + int(p, 16) for p in e["ptrs"]]
        for slot in slots:
            if arm9log.word(code, slot) != old:
                raise ValueError(f"{e['id']}: pointer slot {slot:#x} does not hold {old:#x}")
            arm9log.put(code, slot, struct.pack("<I", new), f"repoint {e['id']}")
        spans.append((old, old + len(sc.encode(e["jp"], lf=True)) + 1, e["id"]))
        ARM9_RELOCATED.append(f"{e['id']} -> {new:#x}")
    areas = [(s.ramAddress, bytes(s.data)) for s in code.sections]
    if rom is not None:
        areas += [(ov.ramAddress, bytes(ov.data)) for ov in rom.loadArm9Overlays().values()]
    lo_all, hi_all = min(s[0] for s in spans), max(s[1] for s in spans)
    for base, data in areas:
        for k, (w,) in enumerate(struct.iter_unpack("<I", data[:len(data) // 4 * 4])):
            if not lo_all <= w < hi_all:
                continue
            for lo, hi, eid in spans:
                if lo <= w < hi:
                    raise ValueError(f"{eid}: word at {base + 4 * k:#x} still points at or into the old string")
    blob += bytes(-len(blob) % 32)
    code.sections.append(ndspy.code.MainCodeFile.Section(bytes(blob), at, 0, implicit=False))
    arm9log.put(code, vwf.ARENA_LO_LIT, struct.pack("<I", at + len(blob)), "arena-lo")


def apply(rom, text_for=en_text, qa=None, docs=None, log=None):
    """Write the chosen text of every entry into rom (ndspy NintendoDSRom). Returns the number of entries changed."""
    qa = dict(qa or {})
    docs = docs if docs is not None else load_docs()
    changed = 0

    def pick(e):
        if e["id"] in qa:
            return qa.pop(e["id"])
        return text_for(e)

    arm9 = None
    for source, ents in docs:
        picks = [(e, pick(e)) for e in ents]
        want = sum(t is not None for _, t in picks)
        if not want:
            continue
        written = 0
        if source.startswith("_Data/Script/"):
            units = sc.parse_file(source, rom.getFileByName(source))
            strs = _script_strs(source, units)
            for e, t in picks:
                if t is not None:
                    strs[e["id"]].raw = even(sc.encode(t))
                    written += 1
            rom.setFileByName(source, sc.build_file(source, units))
        elif source in datafiles.FILES:
            get, rebuild = datafiles.FILES[source]
            data = rom.getFileByName(source)
            strings = get(data)
            if len(strings) != len(ents):
                raise ValueError(f"{source}: {len(ents)} entries, file has {len(strings)} strings")
            for k, (e, t) in enumerate(picks):
                if t is not None:
                    strings[k] = even(sc.encode(t))
                    written += 1
            rom.setFileByName(source, rebuild(data, strings))
        elif source == "arm9":
            if arm9 is None:
                arm9 = rom.loadArm9()
            moves = []
            for e, t in picks:
                if t is None:
                    continue
                off, budget = int(e["id"].split(":")[1], 16), e["bytes"]
                # even(): a dialog string goes through the Msg layout's 2-byte units; in a whole-string DrawText
                # the pad byte is a zero-width blank in every font (tools/font.py), so it costs nothing there
                b = even(sc.encode(t, lf=True))
                if len(b) > budget:
                    moves.append((e, b))
                else:
                    arm9log.put(arm9, datafiles.ARM9_BASE + off, b + b"\0" * (budget + 1 - len(b)), e["id"])
                written += 1
            if moves:
                _relocate(arm9, moves, rom)
        elif source == "banner":
            (e, t), = picks
            if t is not None:
                rom.iconBanner = datafiles.banner_rebuild(rom.iconBanner, t)
                rom.setFileByName(BANNER_FILE, datafiles.banner_rebuild(rom.getFileByName(BANNER_FILE), t))
                written += 1
        else:
            raise ValueError(f"no inserter for {source}")
        if written != want:   # every table the build writes, writes all its entries (pipeline.md §Checks)
            raise ValueError(f"{source}: wrote {written} of {want} entries with text")
        changed += written
    if arm9 is not None:
        rom.arm9 = arm9.save(compress=True)
    if qa:
        raise ValueError(f"--qa ids not found: {', '.join(qa)}")
    if log:
        log(f"insert: {changed} entries")
    return changed
