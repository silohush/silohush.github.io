#!/usr/bin/env python3
"""Benchmark runner scaffolding. It prepares clean-session runs and aggregates scored results. It never invents scores.
  python3 Tools/benchmark.py list
  python3 Tools/benchmark.py plan <suite> [--model M] [--out dir]      # writes run_vault.sh + run_clean.sh per brief; you run them
  python3 Tools/benchmark.py record <suite> <brief> --arm vault|clean --scores '{"coverage":8,...}' [--first-run-accept yes|no] [--final-accept yes|no] [--interventions N] [--notes ".."]
  python3 Tools/benchmark.py report
Arms: `vault` = copy of this vault as the workspace. `clean` = empty workspace, no skills, no memory. Same model, same references, same time box.
Metrics: coverage, runtime, aesthetics, editability, performance (0-10 each, or 'unmeasured'), interventions, cleanup_minutes, first-run and final acceptance."""
import os, sys, json, glob, re, datetime
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(V, "Benchmarks")
METRICS = ["coverage", "runtime", "aesthetics", "editability", "performance"]
def briefs(): return sorted(glob.glob(os.path.join(B, "briefs", "*.md")))
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
def meta(p):
    t = open(p).read(); g = lambda k: (re.search(rf"^{k}:\s*(.+)$", t, re.M) or [0, ""])[1].strip(); return {"id": os.path.basename(p)[:-3], "suite": g("suite"), "type": g("brief_type"), "title": g("title_label")}
def main():
    c = sys.argv[1]
    if c == "list":
        for p in briefs(): m = meta(p); print(f"{m['suite']:10} {m['id']:34} {m['type']:14} {m['title']}")
    elif c == "plan":
        suite = sys.argv[2]; model = arg("--model", "claude-opus-5-5"); out = arg("--out", os.path.join(B, "results", "runs", suite)); os.makedirs(out, exist_ok=True)
        for p in briefs():
            m = meta(p)
            if m["suite"] != suite: continue
            for arm in ("vault", "clean"):
                sh = os.path.join(out, f"{m['id']}.{arm}.sh"); ws = f"$RUNS/{m['id']}/{arm}"
                setup = f'mkdir -p "{ws}" && cp -r "{V}/." "{ws}/"' if arm == "vault" else f'mkdir -p "{ws}"'
                open(sh, "w").write(f'#!/usr/bin/env bash\nset -e\nRUNS="${{RUNS:-$PWD/runs}}"\n{setup}\ncd "{ws}"\n# Same model, same brief text, same time box. {arm} arm.\ntimeout 3600 claude -p "$(sed -n \'/^## Brief/,/^## /p\' "{p}" | sed \'1d;$d\')" --model {model} --permission-mode acceptEdits | tee run.log\n'); os.chmod(sh, 0o755)
        print("wrote scripts to", out)
    elif c == "record":
        suite, brief = sys.argv[2], sys.argv[3]; sc = json.loads(arg("--scores", "{}"))
        rec = {"date": str(datetime.date.today()), "suite": suite, "brief": brief, "arm": arg("--arm"), "scores": {m: sc.get(m, "unmeasured") for m in METRICS},
               "first_run_accept": arg("--first-run-accept", "unmeasured"), "final_accept": arg("--final-accept", "unmeasured"), "interventions": arg("--interventions", "unmeasured"), "notes": arg("--notes", "")}
        os.makedirs(os.path.join(B, "results", "data"), exist_ok=True)
        f = os.path.join(B, "results", "data", f"{datetime.date.today()}_{brief}_{rec['arm']}.json"); json.dump(rec, open(f, "w"), indent=1); print("saved", f)
    elif c == "report":
        recs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(B, "results", "data", "*.json")))]
        L = ["---", "title: Benchmark Summary", "type: results", "region: benchmarks", f"generated: {datetime.date.today()}", "---", "# Benchmark Summary", ""]
        if not recs: L += ["No scored runs recorded yet. Every metric is **unmeasured**. Run `python3 Tools/benchmark.py plan <suite>` and score the outputs.", ""]
        else:
            L += ["| Date | Brief | Arm | " + " | ".join(METRICS) + " | first-run | final | interventions |", "|" + "---|" * (6 + len(METRICS))]
            for r in recs: L.append(f"| {r['date']} | {r['brief']} | {r['arm']} | " + " | ".join(str(r['scores'][m]) for m in METRICS) + f" | {r['first_run_accept']} | {r['final_accept']} | {r['interventions']} |")
            L += ["", "Differences between arms are only meaningful when conditions match (model, references, tools, time box). Note any mismatch in the run notes."]
        open(os.path.join(B, "results", "Benchmark Summary.md"), "w").write("\n".join(L) + "\n"); print("wrote Benchmarks/results/Benchmark Summary.md")
if __name__ == "__main__": main()
