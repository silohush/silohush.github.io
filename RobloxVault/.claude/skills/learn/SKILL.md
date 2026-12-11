---
name: learn
description: Turn feedback or a run ID into durable improvements: classify the cause, apply the smallest fix to the right skill, tool, example or test, and verify it transfers to a different task. Use after corrections, failures or when the user gives feedback on a result.
argument-hint: "<feedback or run ID>"
---
# /learn <feedback or run ID>

Input: $ARGUMENTS

1. Read the run (`Projects/<run>/run-report.md`, `verification.md`, evidence) or the feedback text.
2. **Classify each correction** and apply the smallest durable fix:
   - missing knowledge -> sourced procedure plus verified example (`Knowledge/`, `Examples/`)
   - repeated manual step -> generator, preset or script (`Tools/`)
   - preventable defect -> executable check (`Tools/`), wired into the workflow's validation step
   - visual or audio preference -> style rule with examples and grading criteria (`Styles/`)
   - project-specific choice -> leave it in the project
   - tool behavior change -> compatibility check plus updated workflow
3. Record it: `python3 Tools/learn.py add --class <class> --workflow "<note title>" --note "<lesson>" --run <id> --fix "<path>"`.
4. **Transfer test.** Apply the fix to a different task or example and run the check. If it passes, `python3 Tools/learn.py close <n> --evidence "<what you ran>"`. Otherwise it stays `open`.
5. Make it discoverable: the lesson lives in the workflow note or skill a fresh session reads, not only in `Knowledge/Lessons.md`. Then run `python3 Tools/vault_check.py`.

Worked pattern: a walk looks fine in stills but slides in playback -> save the clip, add or tighten the planted-foot check in `Tools/anim_check.py`, run it on a different rig, then close the lesson.
