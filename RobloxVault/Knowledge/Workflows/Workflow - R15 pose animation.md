---
title: Workflow - R15 pose animation
type: workflow
region: animation
status: implemented, Luau unverified
verified: 2026-12-11
tags: [workflow, animation, brain/animation]
---
# Workflow - R15 pose animation

**Status:** implemented, Luau unverified

## Produces
From keyframe poses in JSON: a Luau script that builds a KeyframeSequence on a selected R15 rig and plays it, a front and side stick-figure sheet, and a timing report.

## Run
```
python3 Tools/anim_pose.py Examples/Animation/r15/ground_slam.json <outdir>
```

## Conventions
Angles in degrees per part. Roblox forward is -Z: +X swings a hanging limb forward (elbows bend with +X, knees with -X), a torso leans forward with -X. Root offsets are solved by the tool so feet stay planted.

## Validation
RAN: loop closure, joint limits (rough, assumption), angular speed, anticipation before the strike, marker on impact, hold after impact, feet on ground, feet not sliding. Before the root fit the slam floated 0.6 stud and drifted 0.18.
DID NOT RUN: Studio. Class, property and enum names were checked against the API dump (`Tools/api.py check`); the corrections in [[Reference - KeyframeSequence, Keyframe and Pose API]] are applied (CubicV2, no root Weight, AnimationClipProvider registration, StepAnimations for Edit mode). Whether a clip plays correctly is still unconfirmed.

## Examples
`Examples/Animation/r15/` (GroundSlam with a `Hit` marker at 0.52 s, IdleBreathe loop).

Related: [[AnimationTrack and Animator - reference]], [[Workflow - Animation playback checks]], [[Capability Index]].
