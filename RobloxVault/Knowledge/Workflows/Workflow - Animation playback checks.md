---
title: Workflow - Animation playback checks
type: workflow
region: animation
status: implemented on synthetic data
verified: 2026-12-11
tags: [workflow, animation, brain/cerebellum]
---
# Workflow - Animation playback checks

**Status:** implemented on synthetic data

## Produces
A clip JSON, a pass or fail report on foot slide, loop seam, support, markers, and a repaired clip; plus the retime value for `AdjustSpeed`.

## Needs
Python 3, numpy.

## Run
```
python3 Tools/anim_check.py gen-walk clip.json --legs 4
python3 Tools/anim_check.py check clip.json
python3 Tools/anim_check.py fit clip.json fitted.json
python3 Tools/anim_check.py retime 5.17 0.62
```

## Expected inputs
Clip JSON: fps, length, loop, root_speed, per-foot local forward position and contact flags per frame, markers.

## Accepted defaults
30 fps, 4 legs, stride 2.4 studs, cycle 0.8 s, duty 0.6.

## Editable output
Clip JSON is plain text. A Roblox KeyframeSequence exporter is not written yet (gap).

## Import or install into the target tool
Not importable as-is. Feed numbers from a real rig export, or use the root speed it reports as the `Humanoid.WalkSpeed` or the CFrame speed driving the model.

## Validation steps (what actually ran, and what did not)
RAN on synthetic clips only: planted-foot speed, loop seam, always-supported, markers inside clip. A deliberate 30 percent root-speed error was detected (0.6 stud of slide per step) and repaired by `fit`.
DID NOT RUN: a real Roblox or Blender clip, deformation, Studio playback.

## Known-good example
`Examples/Animation/` (quadruped sliding, fitted, biped).

## Recovery
Slide: run `fit`, or change the speed that moves the model. Seam open: duplicate the first key at the end ([[Animation Editor and publishing - reference]]). Timing off after a retime: marker real time = marker time / speed.

## Related
[[Recipe - Retime a clip to gameplay length]], [[AnimationTrack and Animator - reference]], [[Capability Index]]
