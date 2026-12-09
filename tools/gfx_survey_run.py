"""gfx_survey_run.py: send the graphics-survey contact pages to read-only reviewers in chunks (review_agent.py), in parallel.

    python -X utf8 tools/gfx_survey_run.py work/gfx_pages work/qa/gfxsurvey [--chunk 9] [--spec claude:claude-opus-5-5:high]
Each reviewer gets its pages as images plus the number -> path list for them, and returns one TSV row per render that
shows Japanese. Results: OUT/chunk_NN.md; merge with `--merge` into OUT/survey.tsv."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from skill import SKILL  # noqa: E402

BRIEF = """You are a read-only reviewer for a Japanese -> English fan translation of a Nintendo DS visual novel
(Seitokai no Ichizon: DS Suru Seitokai). Attached are contact pages of every graphic file in the game, decoded from
the ROM. Each render has a yellow label "#N" on a black bar above its top-left corner. Magenta is page background;
bright green is the transparent colour. Some renders use a wrong palette; read them anyway.

Task: list EVERY render that contains Japanese text (kana or kanji, any size: words, labels, single characters like
月/週, signs, stamps, handwriting, logos). Ignore renders whose only text is English/romaji/digits, but list renders
that mix both. Faces and art with no lettering: skip them.

Output ONLY TSV lines, no prose, no code fence, one per render with Japanese:
N<TAB>path<TAB>the Japanese text you can read, separated by ' / ' (write ? for unreadable characters)<TAB>kind
where kind is one of: logo, title, menu-label, button, banner, card, sign-in-art, stamp, numerals-units, other.
After the rows, a last line: DONE <number of renders you looked at>.

Renders on these pages (N, path, size):
"""


def main():
    pages_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    opt = lambda n, d: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d  # noqa: E731
    out.mkdir(parents=True, exist_ok=True)
    rows = [line.split("\t") for line in (pages_dir / "pages.tsv").read_text(encoding="utf-8").splitlines()[1:] if line]
    if "--merge" in sys.argv:
        merged = []
        for f in sorted(out.glob("chunk_*.md")):
            merged += [line for line in f.read_text(encoding="utf-8").splitlines() if line.count("\t") >= 2]
        (out / "survey.tsv").write_text("num\tpath\tjapanese\tkind\n" + "\n".join(merged) + "\n", encoding="utf-8")
        print(f"{len(merged)} rows -> {out / 'survey.tsv'}")
        return
    chunk = int(opt("--chunk", "9"))
    spec = opt("--spec", "claude:claude-opus-5-5:high")
    pages = sorted({r[0] for r in rows})
    groups = [pages[i:i + chunk] for i in range(0, len(pages), chunk)]

    def run(i, grp):
        listing = "\n".join(f"{r[1]}\t{r[2]}\t{r[3]}" for r in rows if r[0] in grp)
        cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "review_agent.py"), spec,
               "--out", str(out / f"chunk_{i:02d}.md")]
        for p in grp:
            cmd += ["--image", str(pages_dir / f"page_{p}.png")]
        r = subprocess.run(cmd, input=BRIEF + listing, text=True, encoding="utf-8", capture_output=True)
        return i, r.returncode, (r.stderr or "")[-300:]

    with ThreadPoolExecutor(len(groups)) as ex:
        for i, rc, err in ex.map(lambda a: run(*a), enumerate(groups)):
            print(f"chunk {i:02d} rc={rc} {err.strip()}")


if __name__ == "__main__":
    main()
