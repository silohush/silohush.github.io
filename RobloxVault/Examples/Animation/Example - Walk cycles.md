---
title: Example - Walk cycles
type: example
region: animation
status: checked on synthetic data
verified: 2026-12-11
tags: [brain/cerebellum]
---
# Example - Walk cycles

Produced by [[Workflow - Animation playback checks]].

- `quadruped_walk_sliding.json`: root speed 6.5 against an ideal 5.0. The checker fails it: 0.6 stud of slide per step (`sliding.evidence.json`).
- `quadruped_walk_fitted.json`: after `fit`, passes all checks (`fitted.evidence.json`).
- `biped_walk.json`: a different rig (2 legs, stride 3.2, cycle 0.9), passes (`biped.evidence.json`).
- `python3 Tools/anim_check.py retime 5.17 0.62` prints 8.3387, matching [[Recipe - Retime a clip to gameplay length]].

Synthetic data only. A real Roblox clip has not been run through this.
