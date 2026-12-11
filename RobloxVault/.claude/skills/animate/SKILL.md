---
name: animate
description: Build and verify rigs and animation clips (locomotion, idles, combat, creatures), loops, markers and retiming. Use when a brief needs motion.
argument-hint: ""
---
# animate
Read `Knowledge/Animation/AnimationTrack and Animator - reference.md` and `Knowledge/Workflows/Workflow - Animation playback checks.md`.
- Specify key poses, timing, spacing, contacts, arcs, anticipation, follow-through, loops and markers before posing.
- Run `Tools/anim_check.py check` for slide, seam, support, markers; `fit` repairs root speed; `retime` gives `AdjustSpeed`.
- Real import path is a gap: record what you observe in `Knowledge/Animation/Pipeline - Blender to Roblox animation.md`.
- Capture video or keyframe frames for review when a rig is available.
- R15 pose-to-pose clips: `Tools/anim_pose.py` (`Knowledge/Workflows/Workflow - R15 pose animation.md`). Always read the pose sheet: sign errors and floating feet show there, not in the numbers.
- Knowledge first: open `Knowledge/Hubs/Hub - Animation.md`, or run `python3 Tools/find.py "<words from the brief>" --hub animation`, and read the best matches (their Key facts and Pitfalls) before producing anything.
