---
name: make
description: Run a Roblox production job from one brief: research gaps, build editable source and exports, inspect the real result, repair, deliver, capture lessons. Use for any request to create, extend or repair a Roblox asset, effect, UI, sound, map, system or experience.
argument-hint: "<brief>"
---
# /make <brief>

Brief: $ARGUMENTS

Follow the eight steps in `Knowledge/Process/Process - Make loop.md`. Do not skip step 2 or step 5.

1. **Create the job.** `python3 Tools/new_project.py "<brief>"` creates `Projects/<date>-<slug>/`. Fill `brief.md`. Record material defaults you choose. Ask the user only if a missing decision changes the deliverable.
2. **Acceptance first.** Write `acceptance.md` before building: visual or auditory criteria, technical criteria, and for a complete experience the playable loop, success and failure states, and what a new player can do unaided.
3. **Check the machine.** `python3 Tools/doctor.py` (or read `Knowledge/Tool Compatibility.md`). Unavailable tools mean the output is unverified there: say so, keep producing useful work.
4. **Choose workflows.** Read `Knowledge/Capability Index.md`, then the matching `Knowledge/Workflows/Workflow - *.md` and discipline skill (`model-3d`, `animate`, `ui-build`, `audio-build`, `vfx-build`, `world-build`, `gameplay-build`). If the brief needs a technique the index marks as a gap or you have not verified, run the `research` skill inside this job. For an unfamiliar style, run `style-research` first.
5. **Build editable source and exports** under the job folder (`source/`, `exports/`, `previews/`, `evidence/`). Record seeds and parameters. Reuse `Tools/` generators and `Examples/` before writing new code. Make reruns safe.
6. **Inspect the real result.** Run the workflow's checks, render or capture what a person would see, and play or listen where tools allow. In `verification.md` list each check separately as ran, not run or unavailable: file inspection, static check, import, playback or playtest, quality grade. Never report an import or playtest that did not happen.
7. **Repair and retest.** Fix concrete defects, rerun affected checks, confirm the fix kept working behavior. If blocked, save usable output and name the exact failed or unavailable step.
8. **Deliver and learn.** Write `run-report.md`: what was built, paths to editable source and ready exports, how to open or integrate, what was tested with measured values, manual steps left. Then `python3 Tools/learn.py add ...` for each generalizable lesson. Run `python3 Tools/vault_check.py` before finishing.

Rules: originals only; references are inputs to this job. Uploads, publishing and credentials need the owner's explicit instruction. Keep everything local unless told otherwise.

## Knowledge lookup (do this in step 1)
Run `python3 Tools/find.py "<key words of the brief>"` and read the top matches. Hubs per discipline are in `Knowledge/Hubs/`. For full experiences also read `Knowledge/Hubs/Hub - Design.md` (genre templates, economy maths) and `Knowledge/Hubs/Hub - Studio.md` (Studio MCP, testing, publishing).
