---
title: Benchmark Rubric
type: rubric
region: benchmarks
status: implemented
verified: 2026-12-11
tags: [benchmark, rubric, brain/process]
---
# Benchmark Rubric

Score each metric 0 to 10, or write `unmeasured`. Write the reason beside each score in the run record.

| Metric | Measured by | Notes |
|---|---|---|
| Requirement coverage | checklist from the brief's acceptance list | automated where possible |
| Runtime correctness | Studio playtest or test run | `unmeasured` if Studio is unavailable |
| Aesthetic quality | visual or audio rubric, plus the user's rating | personal taste: ask the user |
| Integration and editability | open the source, change a parameter, rebuild | |
| Target-device performance | MicroProfiler or budget measurement | |
| User interventions | count of times the user had to steer | |
| Manual cleanup | minutes to reach acceptable | |

Acceptance: **first-run** (before the agent repairs) and **final** (after). A missing required deliverable or broken integration is an acceptance failure regardless of other scores.

Conditions that must match between arms: model, starting project, references, tool access, time or budget. Record differences. Repeat a subset to estimate consistency.

Run flow: [[Benchmark Suite - core]], `python3 Tools/benchmark.py plan core`, then `record`, then `report` -> [[Benchmark Summary]].
