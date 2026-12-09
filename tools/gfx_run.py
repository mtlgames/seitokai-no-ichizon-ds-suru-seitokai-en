"""gfx_run.py: run graphics-redraw sessions over the groups of docs/gfx_groups.md (Orca workers can't nest
subagents, so each graphics agent is a headless `claude -p` session given docs/graphics-brief.md, as D10).

    python -X utf8 tools/gfx_run.py GROUP[,GROUP..] [GROUP..] [-j 2] [--model claude-opus-5-5]

Each argument is one session (its groups done in order). Logs: work/gfx_logs/<first group>.log (the agent's report).
A group is done when gfx/<group>.tsv exists and `tools/gfx.py check --group <group>` exits 0; the main thread then
builds, looks in game and commits. Exit 1 if any group isn't done.
"""
import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "work/gfx_logs"
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

SKILL = Path(SKILL).resolve().as_posix()   # Git Bash eats backslashes in the agents' commands
# SKILL goes into permission rules: only a plain path to an existing skill directory
if not re.fullmatch(r"[A-Za-z]:/[A-Za-z0-9_./-]+", SKILL) or not (Path(SKILL) / "SKILL.md").is_file():
    sys.exit(f"gfx_run: refusing skill path for permission rules: {SKILL!r}")


def claude_cmd(prompt, model, groups):
    """Writes only to the group's own files; Bash only for the offline drawing and checking tools."""
    exe = shutil.which("claude")
    if not exe or Path(exe).resolve().is_relative_to(ROOT):
        sys.exit(f"claude not found on PATH outside the repo: {exe}")
    allow = ["Read"]
    for g in groups:
        # Edit covers Write. The session may run its own module and scratch scripts: `gfx.py render` imports the
        # module anyway, and the inputs are game images, not text that could carry instructions.
        allow += [f"Edit(gfx/{g}.tsv)", f"Edit(gfx/out/{g}/**)", f"Edit(tools/gfx_{g}.py)",
                  f"Bash(python -X utf8 tools/gfx_{g}.py:*)"]
    allow += ["Edit(work/gfx_scratch/**)", "Bash(python -X utf8 work/gfx_scratch/*)",
              f"Bash(python -X utf8 {SKILL}/scripts/sheet.py *)", f"Bash(python -X utf8 {SKILL}/scripts/rectcover.py *)",
              "Bash(python -X utf8 tools/gfx.py:*)", "Bash(python -X utf8 tools/nitro_gfx.py:*)",
              "Bash(python -X utf8 tools/skill.py)", "Bash(python -X utf8 -m pytest -q tests/test_gfx.py)",
              f"Bash(python -X utf8 {SKILL}/scripts/sheet.py:*)", f"Bash(python -X utf8 {SKILL}/scripts/rectcover.py:*)"]
    return [exe, "-p", prompt, "--model", model, "--permission-mode", "default", "--setting-sources", "project",
            "--tools", "Read,Write,Edit,Bash,Glob,Grep", "--allowedTools", *allow, "Glob", "Grep",
            "--disallowedTools", "Edit(.claude/**)", "Edit(tools/gfx.py)"]


def done(g):
    if not (ROOT / f"gfx/{g}.tsv").exists():
        return False
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/gfx.py", "check", "--group", g], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sessions", nargs="+")
    ap.add_argument("-j", type=int, default=2)
    ap.add_argument("--model", default="claude-opus-5-5")
    a = ap.parse_args()
    todo = [s.split(",") for s in a.sessions]
    LOGS.mkdir(parents=True, exist_ok=True)
    (ROOT / "work/gfx_scratch").mkdir(parents=True, exist_ok=True)
    running = []
    while todo or running:
        while todo and len(running) < a.j:
            g = todo.pop(0)
            prompt = (f"Read docs/graphics-brief.md and follow it for groups {' '.join(g)}. "
                      "Scratch images and probe scripts go in work/gfx_scratch/. Allowed commands, written exactly "
                      "so (no shell variables, no cd, no pipes): `python -X utf8 tools/gfx.py ...`, "
                      "`python -X utf8 tools/nitro_gfx.py ...`, `python -X utf8 tools/gfx_<your group>.py ...`, "
                      "`python -X utf8 work/gfx_scratch/<script>.py ...`, "
                      "`python -X utf8 -m pytest -q tests/test_gfx.py`, "
                      f"`python -X utf8 {SKILL}/scripts/sheet.py ...`, `python -X utf8 {SKILL}/scripts/rectcover.py ...`.")
            log = open(LOGS / f"{g[0]}.log", "w", encoding="utf-8")
            running.append((g, subprocess.Popen(claude_cmd(prompt, a.model, g), cwd=ROOT, stdout=log,
                                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL), log))
            print(f"started {' '.join(g)}", flush=True)
        time.sleep(20)
        for item in running[:]:
            g, p, log = item
            if p.poll() is not None:
                log.close()
                running.remove(item)
                print(f"finished {' '.join(g)} rc={p.returncode}: " +
                      " ".join(f"{x}={'ok' if done(x) else 'NOT DONE'}" for x in g), flush=True)
    allg = [x for s in a.sessions for x in s.split(",")]
    bad = [x for x in allg if not done(x)]
    print(f"done: {len(allg) - len(bad)}/{len(allg)} groups" + (f"; not done: {' '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
