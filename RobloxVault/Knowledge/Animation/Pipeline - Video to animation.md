---
region: animation
evidence: docs-read
title: Pipeline - Video to animation
type: pattern
domain: animation
tags: [animation-capture, video, mocap, comparison, draft, brain/cerebellum]
difficulty: advanced
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/en-us/animation/capture]
related: [[Pipeline - Blender to Roblox animation]]
---

# Pipeline - Video to animation

## Status
Capture facts are official. The comparison loop is taken from your clips.

## Official facts (Animation Capture)
- Body capture from .mp4 or .mov: one person, well lit, one continuous shot under 15 seconds, stable camera, R15 rigs. Beta toggle: File > Beta Features > Live Animation Creator. Import: ... > Import > Live Animation Creator > Choose Video. Processing takes about a minute. Output is editable keyframes.
- Face capture: webcam, up to 60 s, dynamic heads, beta toggle Face Capture.
- Resolution limits, cost and Studio version are not stated.

## Reference loop (your clips)
Several clips are side by side: REFERENCE VIDEO vs MY ANIMATION with frame numbers (075, 043, 071, 106, 128, 156); "your video" vs "in Roblox Studio"; REFERENCE vs BLENDERCOPY.

## Method
1. Capture or hand-copy the reference.
2. Render the result at the same frame indices as the reference.
3. Stack frames in pairs; fix the pose where they differ most.
4. Repeat for key frames: first contact, peak, landing, recovery.

## Pitfalls
- Capture is limited to 15 s; split longer moves.
- Captured keyframes need cleanup: feet sliding, noisy arms.

## Check
Pose difference at the three most important frames is small enough to read as the same move.
