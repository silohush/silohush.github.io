---
title: Process - Make loop
type: process
region: process
status: implemented
verified: 2026-12-11
tags: [make, loop, brain/frontal]
---
# Process - Make loop

The eight steps `/make` follows. The skill file is `.claude/skills/make/SKILL.md`; this note explains why.

1. **Read the brief, inspect the project.** Choose reversible defaults and record the ones that matter. Ask only when a missing decision changes the deliverable.
2. **Acceptance first.** A checklist written before building, with visual and technical criteria. For a full experience: the loop, win and fail states, what a new player can do unaided.
3. **Choose workflows.** Search [[Capability Index]]. Research gaps with the `research` skill.
4. **Build editable source and exports.** Separate folder per job, recorded seeds and parameters, safe reruns.
5. **Inspect the real result.** Render, capture, listen, playtest, and say which of these actually happened.
6. **Repair and retest.** Fix concrete defects, rerun affected checks. If blocked, save usable output and name the missing step.
7. **Deliver.** Paths, how to open, what was tested, manual steps left.
8. **Capture learning.** `python3 Tools/learn.py add ...`. Promote a lesson only if it generalizes, then confirm it on a different task.

Four separate checks, never merged in a report: file inspection, syntax or static check, import into the target tool, playback or playtest, and quality grading.
