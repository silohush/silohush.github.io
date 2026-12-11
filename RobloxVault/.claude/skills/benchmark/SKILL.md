---
name: benchmark
description: Run comparable briefs in clean sessions with and without the vault, record evidence, and report where the vault helps or hurts. Use to measure transfer or regressions.
argument-hint: "<suite>"
---
# /benchmark <suite>

Suite: $ARGUMENTS (default `core`; definitions in `Benchmarks/Benchmark Suite - core.md`).

1. `python3 Tools/benchmark.py list` and read `Benchmarks/Benchmark Rubric.md`.
2. `python3 Tools/benchmark.py plan <suite>` writes one script per brief and arm under `Benchmarks/results/runs/<suite>/`. Arms: `vault` (a copy of this vault as workspace) and `clean` (empty workspace, no skills, no memory). Same model, same references, same time box. Record any difference in conditions.
3. Run the scripts in fresh sessions. Preserve outputs. Repeat a subset to assess consistency.
4. Score each output with the rubric. Use automated checks where tools can measure, rubrics for taste, and ask the user for personal-taste ratings. Mark anything not measurable as `unmeasured` with the reason.
5. `python3 Tools/benchmark.py record <suite> <brief> --arm vault|clean --scores '{...}' --first-run-accept yes|no --final-accept yes|no --interventions N --notes "..."`.
6. `python3 Tools/benchmark.py report` -> `Benchmarks/results/Benchmark Summary.md`. Keep old data files so regressions stay visible.
7. Name the capability gap the results point to and add it to `Knowledge/Research - Initial cross-discipline pass.md`.

Never fabricate a score. A missing required deliverable or broken integration is an acceptance failure.
