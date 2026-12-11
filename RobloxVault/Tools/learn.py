#!/usr/bin/env python3
"""Record a lesson with its cause class and the smallest durable fix. Usage:
  python3 Tools/learn.py add --class <missing_knowledge|manual_step|preventable_defect|preference|project_specific|tool_change> --workflow <name> --note "..." [--run <run id>] [--fix "path or action"]
  python3 Tools/learn.py list [--open]
  python3 Tools/learn.py close <number> --evidence "separate task where the fix was confirmed"
A lesson is `open` until it has transfer evidence from a different task. Open lessons are listed at the top of Knowledge/Lessons.md so fresh sessions see them."""
import os, sys, re, datetime
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(V, "Knowledge", "Lessons.md")
FIX = {"missing_knowledge": "sourced procedure + verified example", "manual_step": "generator, preset or script", "preventable_defect": "executable check in Tools/",
       "preference": "style rule with examples and grading criteria", "project_specific": "keep in the project; do not promote", "tool_change": "compatibility check + updated workflow"}
HEAD = "---\ntitle: Lessons\ntype: ledger\nregion: process\nstatus: living\n---\n# Lessons\n\nEach row: cause class -> smallest durable fix. `open` = not yet confirmed on a different task.\n\n| # | Date | Class | Workflow | Lesson | Fix | Run | Status |\n|---|---|---|---|---|---|---|---|\n"
def rows():
    if not os.path.exists(P): return []
    return [l for l in open(P).read().splitlines() if re.match(r"\| \d+ \|", l)]
def arg(k, d=""): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
def main():
    c = sys.argv[1]
    if c == "add":
        cl = arg("--class"); assert cl in FIX, f"class must be one of {list(FIX)}"
        n = len(rows()) + 1; r = f"| {n} | {datetime.date.today()} | {cl} | [[{arg('--workflow')}]] | {arg('--note')} | {arg('--fix', FIX[cl])} | {arg('--run', '-')} | open |"
        t = open(P).read() if os.path.exists(P) else HEAD; open(P, "w").write(t.rstrip("\n") + "\n" + r + "\n"); print("lesson", n, "recorded as open; fix type:", FIX[cl])
    elif c == "list":
        for l in rows():
            if "--open" not in sys.argv or l.rstrip().endswith("| open |"): print(l)
    elif c == "close":
        n = int(sys.argv[2]); out = []
        for l in open(P).read().splitlines():
            if l.startswith(f"| {n} |"): l = l.rstrip().rsplit("|", 2)[0] + f"| verified: {arg('--evidence')} |"
            out.append(l)
        open(P, "w").write("\n".join(out) + "\n"); print("closed", n)
if __name__ == "__main__": main()
