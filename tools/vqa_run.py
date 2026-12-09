"""vqa_run.py: visual-QA reviews of tour sheets (phase 8) through the review agent (D8), in parallel.

    python -X utf8 tools/vqa_run.py MANIFEST VERDICTS_DIR [-j 4] [--size 20] [--spec claude:claude-opus-5-5:high]

Runs `qa_gate.py todo MANIFEST VERDICTS_DIR --out-dir <VERDICTS_DIR>/../chunks --size N`, then one read-only review
per chunk ($SKILL/scripts/review_agent.py, brief docs/visual-qa-brief.md). The reviewer can't write files, so its
last message is the verdict TSV; this script keeps the lines "id<TAB>ok|issue<TAB>note" whose id is in the chunk
and writes VERDICTS_DIR/<chunk>.tsv only when every id of the chunk has one (else the raw reply stays in
<chunk>.raw.txt and the chunk is reported as failed; re-run to retry). Prints the issues at the end.
Then: python -X utf8 $SKILL/scripts/qa_gate.py check MANIFEST VERDICTS_DIR
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

PROMPT = """Read docs/visual-qa-brief.md (in parts if long) and follow it. Your chunk ({n} sheets, id<TAB>path):

{chunk}
You cannot write files: instead, end with your verdicts as your final message, exactly one line per id above,
"id<TAB>ok|issue<TAB>what and where", with no other text in that final message. Read every sheet before you answer.
"""


def run_chunk(chunk: Path, vdir: Path, spec: str):
    lines = [ln for ln in chunk.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ids = [ln.split("\t")[0] for ln in lines]
    raw = vdir / f"{chunk.stem}.raw.txt"
    prompt = PROMPT.format(n=len(lines), chunk="\n".join(lines))
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "review_agent.py"), spec,
                    "--out", str(raw)], input=prompt, text=True, encoding="utf-8", cwd=ROOT,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    got = {}
    if raw.exists():
        for ln in raw.read_text(encoding="utf-8").splitlines():
            p = ln.strip().strip("`").split("\t")
            if len(p) >= 2 and p[0] in ids and p[1] in ("ok", "issue"):
                got[p[0]] = (p[1], p[2] if len(p) > 2 else "")
    missing = [i for i in ids if i not in got]
    if missing:
        return chunk.stem, f"FAILED: {len(missing)} of {len(ids)} ids without a verdict", []
    with open(vdir / f"{chunk.stem}.tsv", "w", encoding="utf-8", newline="\n") as fh:
        for i in ids:
            fh.write(f"{i}\t{got[i][0]}\t{got[i][1]}\n")
    raw.unlink()
    issues = [(i, got[i][1]) for i in ids if got[i][0] == "issue"]
    return chunk.stem, f"ok {len(ids) - len(issues)}, issue {len(issues)}", issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest")
    ap.add_argument("verdicts")
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--size", type=int, default=20)
    ap.add_argument("--spec", default="claude:claude-opus-5-5:high")
    a = ap.parse_args()
    vdir = Path(a.verdicts)
    vdir.mkdir(parents=True, exist_ok=True)
    cdir = vdir.parent / "chunks"
    cdir.mkdir(exist_ok=True)
    for old in cdir.glob("chunk_*.txt"):
        old.unlink()
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "qa_gate.py"), "todo", a.manifest,
                    str(vdir), "--size", str(a.size), "--out-dir", str(cdir)], check=True, cwd=ROOT,
                   stdout=subprocess.DEVNULL)
    chunks = sorted(cdir.glob("chunk_*.txt"))
    print(f"{len(chunks)} chunks", flush=True)
    issues = []
    with ThreadPoolExecutor(a.j) as ex:
        for name, msg, iss in ex.map(lambda c: run_chunk(c, vdir, a.spec), chunks):
            print(f"{name}: {msg}", flush=True)
            issues += iss
    for i, note in issues:
        print(f"ISSUE\t{i}\t{note}")


if __name__ == "__main__":
    main()
