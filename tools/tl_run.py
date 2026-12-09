"""tl_run.py: run translator sessions over the batches that have no passing output yet (Orca workers can't nest
subagents, so each translator is a headless `claude -p` session given the one-line dispatch of the skill).

    python -X utf8 tools/tl_run.py [--per 4] [-j 6] [--only b001,b002] [--model claude-opus-5-5] [--dry]

A batch is done when work/tl/<b>.out.tsv exists and `tools/batches.py check <b>` passes. Pending batches are dealt
out in order, --per to a session; at most -j sessions run at once. Logs: work/tl/logs/<first batch>.log (the
translator's final report: NEW TERM / UNSURE / LONG lines). Exit 1 if any batch is still failing at the end.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TL = ROOT / "work/tl"
LOGS = TL / "logs"


def claude_cmd(prompt, model):
    """A headless session limited to the file tools plus the batch tool: Bash may run only tools/batches.py
    (game text is data, but nothing in it should be able to run other commands). The binary must live outside
    the repo (Windows' which() also searches the current directory)."""
    exe = shutil.which("claude")
    if not exe or Path(exe).resolve().is_relative_to(ROOT):
        sys.exit(f"claude not found on PATH outside the repo: {exe}")
    # default mode: anything not allowed below is denied in -p; writes only to the batch outputs, so the
    # allowlisted checker (and anything else it could execute) can't be edited by the session
    # project settings only: user-level allow rules (e.g. Bash(*)) must not widen the session
    return [exe, "-p", prompt, "--model", model, "--permission-mode", "default", "--setting-sources", "project",
            "--tools", "Read,Write,Edit,Bash",
            "--allowedTools", "Read", "Write(work/tl/*.out.tsv)", "Edit(work/tl/*.out.tsv)",
            "Bash(python -X utf8 tools/batches.py:*)",
            "--disallowedTools", "Write(tools/**)", "Edit(tools/**)", "Write(.claude/**)", "Edit(.claude/**)"]


def passing(batch):
    if not (TL / f"{batch}.out.tsv").exists():
        return False
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "check", batch], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--per", type=int, default=4)
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("--only", default="")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    names = sorted(p.stem for p in TL.glob("b[0-9][0-9][0-9].tsv"))
    if a.only:
        names = [n for n in names if n in a.only.split(",")]
    pending = [n for n in names if not passing(n)]
    groups = [pending[i:i + a.per] for i in range(0, len(pending), a.per)]
    print(f"{len(pending)} pending batches in {len(groups)} sessions", flush=True)
    if a.dry:
        print("\n".join(" ".join(g) for g in groups))
        return 0
    LOGS.mkdir(parents=True, exist_ok=True)
    running = []
    while groups or running:
        while groups and len(running) < a.j:
            g = groups.pop(0)
            prompt = f"Read docs/translator-brief.md and follow it for batches {' '.join(g)}."
            log = open(LOGS / f"{g[0]}.log", "w", encoding="utf-8")
            running.append((g, subprocess.Popen(claude_cmd(prompt, a.model), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL), log))
            print(f"started {' '.join(g)}", flush=True)
        time.sleep(20)
        for item in running[:]:
            g, p, log = item
            if p.poll() is not None:
                log.close()
                running.remove(item)
                print(f"finished {' '.join(g)} rc={p.returncode}: " +
                      " ".join(f"{b}={'ok' if passing(b) else 'FAIL'}" for b in g), flush=True)
    bad = [n for n in names if not passing(n)]
    print(f"done: {len(names) - len(bad)}/{len(names)} batches pass" + (f"; failing: {' '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
