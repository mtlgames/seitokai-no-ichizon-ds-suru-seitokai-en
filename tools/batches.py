"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]   work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...]      a batch's .out.tsv; with no batch, all shipped English (for check.py)
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fit GROUP "line one[n]line two"   px per line against the group's budget

Copied from the skill's assets/batches.py. Fit the ADAPTER section to this game's text format; the rest is shared.
Batch TSV: id, speaker, form, limit, JP. Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
SCRIPT = ROOT / "script"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 150

# ---- ADAPTER: this game's text format ----
# Seitokai no Ichizon DS: script/**.json (tools/extract.py); text groups from work/text.tsv (tools/groups.py);
# pixel budgets from docs/boxes.tsv, widths from the shipped VWF font (tools/lint.py, cached in work/advance.json).
# Line breaks are only the stored [n] (no auto-wrap), so [n] is free but every line must fit the box.
TOKEN = re.compile(r"\[[^\]\n]*\]")  # control codes and placeholders; must survive translation
FREE = {"[n]"}  # layout codes the English may place freely
VARIABLE = r"\[var[^\]]*\]"  # a number the game draws: "1st" comes out as "1th" (none in this game)
PRINTF = re.compile(r"%[0-9]*[ds]")  # arm9 format strings (save-slot dates): counted with the control codes
STUB = 6   # a last line under this many characters reads as an orphan (pipeline.md §Checks)
BLANKS = " 　"
WAIVE_FILE = Path(__file__).resolve().parents[1] / "script" / "lint_waive.txt"   # id<TAB>rule<TAB>reason
_WAIVERS = None


def waivers():
    """{id: {rule}} from script/lint_waive.txt (rules: stub, edge)"""
    global _WAIVERS
    if _WAIVERS is None:
        _WAIVERS = {}
        if WAIVE_FILE.exists():
            for ln in WAIVE_FILE.read_text(encoding="utf-8").splitlines():
                if ln.strip() and not ln.startswith("#"):
                    i, rule = ln.split("\t")[:2]
                    _WAIVERS.setdefault(i, set()).add(rule)
    return _WAIVERS
HONORIFICS = {"先輩": "senpai", "先生": "sensei"}  # glossary ruling D1: honorifics kept
EXTRA_GLYPHS = set("Ω♪☆")  # Ω is drawn as a heart in this game's font; keep it where the JP has it
TEXT_TSV = ROOT / "work/text.tsv"
ADVANCE = ROOT / "work/advance.json"
_cache = {}


def docs():
    """(path, doc, entries) per script file; entries hold id, jp, en, and optionally speaker, box, max, dup."""
    for path in sorted(SCRIPT.rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        yield path, doc, doc["entries"] if isinstance(doc, dict) else doc


def text_groups():
    """{id: group} from work/text.tsv; ids missing there are not text (groups.NOT_TEXT)."""
    if "groups" not in _cache:
        if not TEXT_TSV.exists():
            sys.exit("work/text.tsv missing: run python -X utf8 tools/groups.py")
        rows = [ln.split("\t") for ln in TEXT_TSV.read_text(encoding="utf-8").splitlines()[1:] if ln]
        _cache["groups"] = {r[0]: r[1] for r in rows}
    return _cache["groups"]


def budget(group):
    if "budgets" not in _cache:
        sys.path.insert(0, str(ROOT / "tools"))
        import lint
        _cache["budgets"] = lint.budgets()
    return _cache["budgets"].get(group, {})


def advance(font):
    """(ASCII/katakana byte -> px, full-width px) for font 1212 / 1010, cached from the ROM's tightened font."""
    if "adv" not in _cache:
        sys.path.insert(0, str(ROOT / "tools"))
        import lint
        # the font is built by these: a cache older than any of them holds the old advances (D16 redraw)
        src = max((ROOT / "tools" / f).stat().st_mtime for f in ("font.py", "font_glyphs.py", "lint.py"))
        if (not ADVANCE.exists() or ADVANCE.stat().st_mtime < src
                or set(lint.FONT_FILES) - set(json.loads(ADVANCE.read_text(encoding="utf-8")))):
            import extract   # missing, stale, or written before a font was added to lint.FONT_FILES
            tables = lint.advance_tables(extract.load_rom())
            ADVANCE.parent.mkdir(parents=True, exist_ok=True)
            ADVANCE.write_text(json.dumps({k: [{str(c): w for c, w in a.items()}, f] for k, (a, f) in tables.items()}),
                               encoding="utf-8")
        raw = json.loads(ADVANCE.read_text(encoding="utf-8"))
        _cache["adv"] = {k: ({int(c): w for c, w in a.items()}, f) for k, (a, f) in raw.items()}
    return _cache["adv"][font]


def line_px(line, font="1212"):
    sys.path.insert(0, str(ROOT / "tools"))
    import lint
    return lint.line_px(line, advance(font))


def speaker_en(jp):
    """JP speaker name -> English, from the translated name plates (script/AdvTalk/CharaName.json)."""
    if "speakers" not in _cache:
        names = json.loads((SCRIPT / "AdvTalk/CharaName.json").read_text(encoding="utf-8"))["entries"]
        _cache["speakers"] = {e["jp"]: e["en"] for e in names if e.get("en")}
        _cache["speakers"].update(SPEAKERS)
    return _cache["speakers"].get(jp, jp)


# speakers that are not name plates (Msg speaker overrides); the rest come from CharaName.json
SPEAKERS = {"杉崎鍵": "Ken", "桜野くりむ": "Kurimu", "紅葉知弦": "Chizuru", "椎名深夏": "Minatsu",
            "椎名真冬": "Mafuyu", "真儀瑠紗鳥": "Magiru-sensei", "中目黒善樹": "Zenki", "藤堂リリシア": "Lilicia",
            "宇宙巡": "Meguru", "宇宙守": "Mamoru", "鍵の脳": "Ken's Brain", "鍵の舌": "Ken's Tongue",
            "鍵の手足": "Ken's Limbs", "鍵＆善樹": "Ken & Zenki", "くりむ＆紗鳥": "Kurimu & Magiru"}


def needs_english(entry):
    """Empty JP isn't "untranslated": it would be re-queued forever. Non-text arm9 slots aren't in text.tsv."""
    return bool(entry.get("jp")) and not entry.get("en") and entry["id"] in text_groups()


def group_of(entry):
    """Entries with the same value stay in one batch: fragments of one sentence, split around a drawn number."""
    return entry.get("dup") or entry["id"]


def entry_key(entry):
    """Use id@addr when ids repeat across source records; adapt addr to the extractor's field."""
    return f"{entry['id']}@{entry['addr']}" if "addr" in entry else entry["id"]


def box_of(entry):
    return text_groups().get(entry["id"], "")


def speaker_of(entry):
    return speaker_en(entry["speaker"]) if entry.get("speaker") else ("(choice)" if entry.get("kind") == "choice" else "")


def limit_label(entry):
    b = budget(box_of(entry))
    if "px" in b:
        return f"{b['px']}px" + (f" x{b['lines']} lines" if b.get("lines", "1") != "1" else " 1 line")
    return ""


def width_problems(entry, en):
    """Every [n] line within the group's px budget (VWF widths), at most lines=N lines, bytes=N per line."""
    group = box_of(entry)
    b = budget(group)
    out = []
    if "px" not in b:
        return out
    lines = en.split("[n]")
    if "lines" in b and len(lines) > int(b["lines"]):
        out.append(f"{len(lines)} lines > {b['lines']} for {group} (break with [n]; if it can't fit, report LONG)")
    for ln in lines:
        px = line_px(ln, b.get("font", "1212"))
        if px > int(b["px"]):
            out.append(f"line {px} px > {b['px']} px for {group}: {ln!r} (move a [n] or rephrase)")
        if "bytes" in b and len(ln.encode("cp932", "replace")) > int(b["bytes"]):
            out.append(f"line over {b['bytes']} bytes: {ln!r}")
    return out


def encodable(char):
    """ASCII plus the few JP symbols the font has and English keeps (heart Ω, ♪, ☆)."""
    return " " <= char <= "~" or char in EXTRA_GLYPHS
# ---- end of ADAPTER ----


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング, くも isn't in ぼくも."""
    jp = jp.replace(" / ", "")
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (b == len(jp) or kind(jp[b]) != kind(term[-1])):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from glossary.md's | JP | EN | max | notes | Avoid | tables."""
    rows = []
    if not GLOSSARY.exists():
        return rows
    for line in GLOSSARY.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) >= 2 and cells[0] not in ("JP", "") and not set(cells[0]) <= set("-: "):
            avoid = [x.strip() for x in cells[4].split("/") if x.strip()] if len(cells) > 4 else []
            rows.append(([x.strip() for x in cells[0].split("/")], [x.strip() for x in cells[1].split("/")], avoid))
    return rows


PLATES = {"name", "nameplate"}


def problems(entry, en, terms):
    """Every rule, on one line of English."""
    jp = entry["jp"]
    if not en.strip():
        return ["empty English"]
    out = []
    plain = TOKEN.sub("", en)
    if bad := sorted({c for c in plain if not encodable(c) and c != "\n"}):
        out.append(f"unencodable characters {bad}")
    if re.search(r"\\u[0-9a-fA-F]{4}", en) or "\t" in en:
        out.append("escape sequence or tab in the English")
    want = Counter(t for t in TOKEN.findall(jp) + PRINTF.findall(jp) if t not in FREE)
    have = Counter(t for t in TOKEN.findall(en) + PRINTF.findall(en) if t not in FREE)
    if want != have:
        out.append(f"control codes differ: JP {dict(want)} EN {dict(have)}")
    waived = waivers().get(entry.get("id"), set())
    lines = TOKEN.sub(lambda m: "\n" if m[0] == "[n]" else "", en).split("\n")
    if len(lines) > 1 and len(lines[-1].strip()) < STUB and "stub" not in waived:
        out.append(f"stub last line {lines[-1]!r} (rebalance the lines, or waive in {WAIVE_FILE.name})")
    for side, jc, ec in (("leading", jp[:1], en[:1]), ("trailing", jp[-1:], en[-1:])):
        if (jc in BLANKS) != (ec in BLANKS) and "edge" not in waived:
            out.append(f"{side} blank differs from the JP (waive in {WAIVE_FILE.name} if meant)")
    if re.search(VARIABLE + r"(st|nd|rd|th)\b", en):
        out.append('ordinal suffix after a variable (write "No. [var]")')
    jp_plain = TOKEN.sub("", jp)
    en_terms = " ".join(TOKEN.sub(lambda m: " " if m[0] in FREE else m[0], en).replace("\\n", " ").split()).lower()
    plate = box_of(entry) in PLATES  # D9: plates carry given names only, so a surname in the JP needn't show
    term = "term" not in waived  # waived: the JP term is a common noun here (先生 = the nurse) or a name English drops
    for jps, ens, avoid in terms:
        if term and not plate and any(has_term(jp_plain, j) for j in jps) and not any(" ".join(e.split()).lower() in en_terms for e in ens):
            out.append(f"glossary: {jps[0]} -> {ens[0]}")
        out += [f"glossary Avoid: {a}" for a in avoid if re.search(rf"\b{re.escape(a)}\b", en)]
    for jp_form, en_form in HONORIFICS.items():
        if term and jp_form in jp_plain and en_form.lower() not in en.lower():
            out.append(f"honorific {jp_form} needs {en_form}")
    return out + width_problems(entry, en)


def index():
    result = {}
    for _, _, entries in docs():
        for e in entries:
            key = entry_key(e)
            if key in result:
                raise ValueError(f"duplicate batch key {key!r}: supply a unique addr or adapt entry_key")
            result[key] = e
    return result


def read_tsv(path):
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def split(size):
    """Numbers on from the last batch and leaves out ids already batched, so a repeat run can't duplicate work."""
    index()  # reject ambiguous ids before writing any batches
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    groups = {}
    for _, _, entries in docs():
        for e in entries:
            if needs_english(e) and entry_key(e) not in taken:
                groups.setdefault(group_of(e), []).append(e)
    batches, cur, chars = [], [], 0
    for group in groups.values():
        c = sum(len(TOKEN.sub("", e["jp"])) for e in group)
        if cur and (chars + c > size or len(cur) + len(group) > MAX_ENTRIES):
            batches.append(cur)
            cur, chars = [], 0
        cur += group
        chars += c
    if cur:
        batches.append(cur)
    terms = glossary()
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        path = TL / f"{name}.tsv"
        if path.exists():
            sys.exit(f"{path} already exists")
        rows = [f"{entry_key(e)}\t{speaker_of(e)}\t{box_of(e)}\t{limit_label(e)}\t{e['jp']}" for e in batch]
        path.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        jps = " ".join(TOKEN.sub("", e["jp"]) for e in batch)
        used = [(j, ens[0]) for jpl, ens, _ in terms for j in jpl if has_term(jps, j)]
        (ROOT / f"build/terms_{name}.txt").write_text("".join(f"{j}\t{e}\n" for j, e in used)
                                                      or "(no glossary terms in this batch)\n", encoding="utf-8", newline="\n")
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def check_batch(batch, entries, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = [(r[0], "\t".join(r[1:])) for r in read_tsv(TL / f"{batch}.out.tsv")]
    bad = []
    if [r[0] for r in rows] != want:
        got = [r[0] for r in rows]
        dup = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.append(f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                   f"duplicate {dup[:8]} (order must match too)")
    for eid, en in rows:
        if eid in entries:
            bad += [f"{eid}: {p}: {en!r}" for p in problems(entries[eid], en, terms)]
    return bad, dict(rows)


def merge(new, overwrite):
    """Refuses to replace different English unless told to, before anything is written."""
    if not overwrite:
        for _, _, entries in docs():
            for e in entries:
                if entry_key(e) in new and e.get("en") and e["en"] != new[entry_key(e)]:
                    sys.exit(f"{e['id']} would lose {e['en']!r}: pass --overwrite if that is meant")
    changed = 0
    for path, doc, entries in docs():
        touched = False
        for e in entries:
            if entry_key(e) in new and e.get("en") != new[entry_key(e)]:
                e["en"], e["status"] = new[entry_key(e)], "done"
                touched = True
                changed += 1
        if touched:
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"merged: {changed} entries changed")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "fit":  # dry run: fit GROUP "English[n]second line" -> px per line against the group's budget
        group, en = args[0], args[1]
        b = budget(group)
        for ln in en.split("[n]"):
            print(f"{line_px(ln, b.get('font', '1212')):4d} / {b.get('px', '?')} px  {ln}")
        n = len(en.split("[n]"))
        print(f"{n} lines / {b.get('lines', '?')}")
        return 0
    if cmd == "split":
        return split(int(args[args.index("--size") + 1]) if "--size" in args else 3500)
    overwrite = "--overwrite" in args
    names = [a for a in args if a != "--overwrite"]
    entries, terms = index(), glossary()
    if cmd == "check" and not names:
        bad = [f"{i}: {p}: {e['en']!r}" for i, e in entries.items() if e.get("en") for p in problems(e, e["en"], terms)]
        keep_file = SCRIPT / "keep_jp.txt"   # Japanese kept on purpose: one id and reason per line
        keep = {ln.split("\t")[0] for ln in keep_file.read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.startswith("#")} if keep_file.exists() else set()
        bad += [f"{e['id']}: Japanese with no English and not in script/keep_jp.txt" for e in entries.values()
                if e.get("jp") and not e.get("en") and e["id"] not in keep]
        print(f"{len(entries)} entries, {len(bad)} problems")
        print("\n".join(bad[:200]))
        return 1 if bad else 0
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed = 0
    for batch in names:
        bad, rows = check_batch(batch, entries, terms)
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        for line in bad:
            print("  " + line)
        if cmd == "merge" and not bad:
            merge(rows, overwrite)
    return 1 if failed else 0


def _selftest():
    import tempfile
    global ROOT, TL, SCRIPT, GLOSSARY
    with tempfile.TemporaryDirectory() as d:
        ROOT = Path(d)
        TL, SCRIPT, GLOSSARY = ROOT / "work/tl", ROOT / "script", ROOT / "glossary.md"
        SCRIPT.mkdir()
        GLOSSARY.write_text("| JP | EN | max | notes | Avoid |\n|---|---|---|---|---|\n| ミン | Min | | | Minn |\n", encoding="utf-8")
        script = [{"id": "a", "jp": "ミンが来た[n]", "en": "", "max": 20}, {"id": "b", "jp": "タイミング", "en": ""},
                  {"id": "c", "jp": "", "en": ""}, {"id": "d", "jp": "[var]番", "en": "", "max": 8}]
        (SCRIPT / "s.json").write_text(json.dumps(script), encoding="utf-8")
        assert main(["split"]) is None
        assert [r[0] for r in read_tsv(TL / "b001.tsv")] == ["a", "b", "d"]  # c has no JP
        assert "ミン\tMin" in (ROOT / "build/terms_b001.txt").read_text(encoding="utf-8")
        split(3500)
        assert len(existing()) == 1  # a repeat run makes no duplicate batch
        out = TL / "b001.out.tsv"
        out.write_text("a\tHe came\nb\tTiming\n", encoding="utf-8")
        assert main(["check", "b001"]) == 1  # d missing, a lacks the glossary term
        out.write_text("a\tMin came\nb\tTiming\nd\t[var]th\n", encoding="utf-8")
        assert main(["merge", "b001"]) == 1  # ordinal after a variable: nothing written
        assert index()["a"]["en"] == ""
        out.write_text("a\tMinn and Min came\nb\tTiming\nd\tNo. [var]\n", encoding="utf-8")
        assert main(["check", "b001"]) == 1  # the Avoid spelling
        out.write_text("a\tMin came\nb\tThe timing\nd\tNo. [var]\n", encoding="utf-8")
        assert main(["merge", "b001"]) == 0 and index()["b"]["en"] == "The timing"
        assert main(["check"]) == 0
        out.write_text("a\tMin arrived\nb\tThe timing\nd\tNo. [var]\n", encoding="utf-8")
        try:
            main(["merge", "b001"])
            raise AssertionError("merge replaced English")
        except SystemExit:
            pass
        assert main(["merge", "b001", "--overwrite"]) == 0 and index()["a"]["en"] == "Min arrived"
    print("selftest ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--selftest"]:
        _selftest()
    else:
        sys.exit(main(sys.argv[1:]))
