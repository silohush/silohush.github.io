---
title: Guide - Twelve animation principles in Roblox numbers
type: guide
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PoseEasingStyle.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PoseEasingDirection.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [principles, timing, easing, anticipation, overshoot, brain/animation]
---
# Guide - Twelve animation principles in Roblox numbers

**Use when:** turning "make it feel better" into frame counts and degrees for an R15 or creature clip.

## Key facts
- The Animation Editor timeline is 30 frames per second: 1 frame = 0.033 s, 3 frames = 0.1 s.
- Pose easing styles: Linear, Constant, CubicV2, Elastic, Bounce (Cubic is deprecated). Direction: In, Out, InOut.
- Rigid R15 parts cannot stretch. "Squash and stretch" is done with pose (crouch, extension) and with timing, or by scaling a single-mesh creature in code.
- Every number below is a starting value from judgement, not from Roblox docs. Angles use the vault convention in [[Reference - R15 rig map and joint axes]].

## Values
| # | Principle | Roblox translation (starting values) |
|---|---|---|
| 1 | Squash and stretch | Crouch before a jump: knees -50 to -70, root down 0.3 to 0.5 studs, 2 to 4 frames. Stretch on launch: legs straight, arms up, torso +5. Scaled blobs: squash to 0.8 height, 1.12 width, back in 4 frames |
| 2 | Anticipation | Move 10 to 25 percent of the action's travel the opposite way. Light action 2 to 4 frames, heavy 8 to 15, comedic 20 plus. Player-triggered actions: keep under 0.15 s or it feels like input lag |
| 3 | Staging | One idea per clip. Key pose must read as a silhouette from the gameplay camera (about 15 to 25 studs behind). Keep hands outside the torso outline at the key pose |
| 4 | Straight ahead vs pose to pose | Author pose to pose: contact, extreme, breakdown, settle. Use straight-ahead only for procedural tails, cloth, flames |
| 5 | Follow through and overlap | Children arrive later than parents: offset each link 1 to 3 frames (torso, upper arm +2, lower arm +4, hand +5). Head lags torso turns by 2 frames |
| 6 | Slow in, slow out | CubicV2 InOut for most moves. Strikes: slow out of the wind-up, no ease into the hit (Linear into contact). Mechanical props: Linear or Constant |
| 7 | Arcs | Wrist and foot paths should curve. Add one breakdown key at the midpoint, 5 to 15 degrees off the straight path on a second axis |
| 8 | Secondary action | Add motion that supports the main one: free arm counter-swing 10 to 20 degrees, head tilt 5, tail or cape through code |
| 9 | Timing | Spacing sets weight. Dagger swing 2 frames, sword 3 to 4, hammer 5 to 6. Small creature step 6 frames, giant 20 plus. Angular speed over about 1400 degrees per second smears (this is the limit `Tools/anim_pose.py` checks) |
| 10 | Exaggeration | Push key poses 20 to 40 percent past realistic. Torso twist 35 to 45 in a slash instead of 20. Rein in for realistic styles |
| 11 | Solid drawing | Avoid twins: offset left and right limbs by 5 to 10 degrees or 1 to 2 frames. Tilt hips and shoulders opposite ways (2 to 5 degrees) |
| 12 | Appeal | Hold the best pose: 2 to 4 frames after a light hit, 4 to 8 after a heavy one, with a moving hold (1 to 2 degrees of drift) instead of a frozen pose |

Overshoot and settle: pass the target by 5 to 15 percent (3 to 8 degrees on a 45 degree move), return in 3 to 5 frames, optional second swing a third as large.

## How to do it
1. Block four poses: start, anticipation, extreme, settle. No easing yet (Constant) so timing reads clearly.
2. Play it at game camera distance. Fix timing by moving keys, not by adding keys.
3. Switch to CubicV2 InOut, add breakdown keys for arcs, then offset children for overlap.
4. Add the overshoot key and the moving hold last.
5. For the vault tool, the same blocks are the `keyframes` list in the JSON clip; the checker enforces anticipation before the strike, a marker on impact and a hold of at least 2 frames within 12 degrees.

## Pitfalls
- Anticipation on movement the player controls directly (walk start, jump) delays response. Put the anticipation into the first frames of the motion instead.
- Elastic and Bounce easing overshoot automatically; adding a manual overshoot key on top doubles it.
- Easing In versus Out is documented inconsistently for poses (see the KeyframeSequence note). Check each strike in the editor.
- Long holds on looping clips show the loop; keep a 1 to 2 degree drift.
- Overlap offsets break loop seams unless the offset keys wrap around the loop.

## Verify in Studio
Not run. Build one slash with and without anticipation, hold and overshoot and compare at 20 studs camera distance; adjust the table for the project's style and record the chosen values in the project notes.

Related: Checklist - Animation quality review (planned), [[Recipe - Melee attack timing]], [[Workflow - R15 pose animation]], [[Animation Editor and publishing - reference]]
