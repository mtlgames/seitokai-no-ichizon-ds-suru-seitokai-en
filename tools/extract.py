"""extract.py: dump every Japanese string of the ROM into script/*.json (one file per source file).

    python -X utf8 tools/extract.py             # write only the JSON files that don't exist yet (never clobbers English)
    python -X utf8 tools/extract.py --refresh   # rewrite jp/speaker fields of existing files, keep en/notes by id,
                                                # and list every id whose jp changed (re-check its English)
    python -X utf8 tools/extract.py --stats

Layout: script/<NitroFS path without _Data/ and extension>.json, plus script/arm9.json and script/banner.json.
Doc: {"file": source, "entries": [{"id", "jp", "en", ...}]}, indent=1, ensure_ascii=False, LF.
Entry ids are stable: scripts "<path under _Data/Script>[#pack index]:<command index>[.name|.cN]", data files
"<file stem>:<index>", arm9 "arm9:<offset>", banner "banner:title".
Extra fields: speaker (Msg, from CharaName.dat: speaker byte s -> record s-1, 0 = narration), kind (name =
Msg speaker-name override, choice = Choice option, else omitted), ptrs (arm9: offsets of the pointers),
bytes (arm9: original length, the in-place budget).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import datafiles  # noqa: E402
import script as sc  # noqa: E402

SCRIPT_DIR = ROOT / "script"
ROM = ROOT / "rom" / "Seitokai no Ichizon - DS Suru Seitokai (Japan).nds"
CHARANAME = "_Data/AdvTalk/CharaName.dat"


def load_rom():
    import ndspy.rom
    return ndspy.rom.NintendoDSRom.fromFile(ROM)


def nitro_files(rom, prefix):
    """{path: bytes} for NitroFS files under prefix"""
    out = {}

    def walk(folder, pre):
        for f in folder.files:
            out[pre + f] = None
        for name, sub in folder.folders:
            walk(sub, pre + name + "/")
    walk(rom.filenames, "")
    return {p: bytes(rom.getFileByName(p)) for p in sorted(out) if p.startswith(prefix)}


def json_path(source):
    """NitroFS path -> path under script/"""
    p = source[len("_Data/"):] if source.startswith("_Data/") else source
    return SCRIPT_DIR / (p.rsplit(".", 1)[0] + ".json")


def speaker_names(rom):
    return [sc.decode(s) for s in datafiles.charaname_strings(rom.getFileByName(CHARANAME))]


def script_entries(path, data, names):
    """entries of one script file (all scripts of a pack)"""
    base = path[len("_Data/Script/"):].rsplit(".", 1)[0]
    out = []
    for idx, s in sc.parse_file(path, data):
        uid = base if idx is None else f"{base}#{idx}"
        for n, (op, parts) in enumerate(s.cmds):
            strs = [p for p in parts if isinstance(p, sc.Str)]
            if not strs:
                continue
            speaker = None
            if op in (sc.MSG, sc.MSG2):
                spk = parts[0][0]
                speaker = names[spk - 1] if 1 <= spk <= len(names) else ("" if spk == 0 else f"#{spk}")
            k = 0
            for p in strs:
                if p.role == "name":
                    sid = f"{uid}:{n:04d}.name"
                elif p.role == "choice":
                    sid = f"{uid}:{n:04d}.c{k}"
                    k += 1
                else:
                    sid = f"{uid}:{n:04d}"
                e = {"id": sid}
                if speaker is not None and p.role == "text":
                    e["speaker"] = speaker
                if p.role != "text":
                    e["kind"] = p.role
                e["jp"] = sc.decode(p.raw)
                e["en"] = ""
                out.append(e)
    return out


def data_entries(path, data):
    stem = Path(path).stem
    strings = datafiles.FILES[path][0](data)
    w = len(str(len(strings) - 1))
    return [{"id": f"{stem}:{k:0{w}d}", "jp": sc.decode(s), "en": ""} for k, s in enumerate(strings)]


def arm9_entries(arm9):
    return [{"id": f"arm9:{off:06X}", "jp": sc.decode(s, lf=True), "en": "", "bytes": len(s),
             "ptrs": [f"{p:06X}" for p in ptrs]} for off, s, ptrs in datafiles.arm9_strings(arm9)]


def banner_entries(rom):
    titles = datafiles.banner_titles(rom.iconBanner)
    return [{"id": "banner:title", "jp": titles[0].replace("\n", "[n]"), "en": ""}]


def documents(rom=None):
    """[(json path, source, entries)] for every text source, in a fixed order"""
    rom = rom or load_rom()
    names = speaker_names(rom)
    docs = []
    for path, data in nitro_files(rom, "_Data/Script/").items():
        if path.endswith(".dat"):
            ents = script_entries(path, data, names)
            if ents:
                docs.append((json_path(path), path, ents))
    for path in datafiles.FILES:
        docs.append((json_path(path), path, data_entries(path, rom.getFileByName(path))))
    docs.append((SCRIPT_DIR / "arm9.json", "arm9", arm9_entries(rom.loadArm9().save(compress=False))))
    docs.append((SCRIPT_DIR / "banner.json", "banner", banner_entries(rom)))
    return docs


def dump(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true", help="rewrite jp/speaker in existing files, keep English")
    ap.add_argument("--stats", action="store_true")
    args = ap.parse_args()
    docs = documents()
    if args.stats:
        n = sum(len(e) for _, _, e in docs)
        chars = sum(len(x["jp"]) for _, _, e in docs for x in e)
        print(f"{len(docs)} files, {n} strings, {chars} characters")
        return 0
    wrote = kept = 0
    changed = []
    for path, source, ents in docs:
        if path.exists():
            if not args.refresh:
                kept += 1
                continue
            old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))["entries"]}
            for e in ents:
                o = old.get(e["id"])
                if o:
                    for k, v in o.items():
                        if k not in ("jp", "speaker", "kind", "bytes", "ptrs"):
                            e[k] = v
                    if o["jp"] != e["jp"] and o.get("en"):
                        changed.append(e["id"])
        dump(path, {"file": source, "entries": ents})
        wrote += 1
    print(f"wrote {wrote} files, kept {kept} existing (use --refresh to update jp)")
    for i in changed:
        print(f"jp changed, English needs a re-check: {i}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
