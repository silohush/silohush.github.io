---
title: Hub - Animation
type: hub
region: animation
status: generated
verified: 2026-12-11
tags: [hub, animation, brain/animation]
---
# Hub - Animation

Rigs, clips, timing, blending, procedural motion, cutscenes. **32 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `animate`.
- Tool: `python3 Tools/anim_pose.py <clip.json> <outdir>` ([[Workflow - R15 pose animation]]).
- Search: `python3 Tools/find.py "<words>" --hub animation`

## Workflows (tools that run)
- [[Workflow - Animation playback checks]]
- [[Workflow - R15 pose animation]]

## References
- [[Animation Editor and publishing - reference]] `docs-read`
- [[AnimationTrack and Animator - reference]] `docs-read`
- [[Reference - Animation events and track signals]] `docs-read` - code must run on an exact frame of a clip (hit, footstep, VFX) or when a clip ends.
- [[Reference - Animation priority, weight and blending]] `docs-read` - two or more tracks play at once (locomotion blends, upper-body overrides, crossfades).
- [[Reference - Animation replication and asset ownership]] `docs-read` - deciding which side loads and plays a track, or an animation plays in Studio but not in the live game.
- [[Reference - AnimationClipProvider and runtime clips]] `docs-read` - code must read a published clip's keyframes or markers, preview an unpublished clip in Studio, or turn a player's video into a clip.
- [[Reference - CurveAnimation and curve instances]] `docs-read` - a clip needs per-axis curves with tangents, only some joints, or facial channels; or when reading a clip the Curve Editor produced.
- [[Reference - IKControl]] `docs-read` - a hand, foot or head must reach or face a world point without a dedicated clip.
- [[Reference - KeyframeSequence, Keyframe and Pose API]] `docs-read` - building a clip from code (the vault's `Tools/anim_pose.py` output), or reading a downloaded clip.
- [[Reference - R15 rig map and joint axes]] `docs-read` - posing an R15 character by numbers, writing a pose builder, or finding a joint in code.

## Guides
- [[Guide - Custom rigs, AnimationController and skinned meshes]] `docs-read` - a creature, prop, door, turret or non-R15 character needs to play animation clips.
- [[Guide - Default Animate script and replacing default animations]] `docs-read` - changing walk, run, idle, jump, fall, climb or swim on player characters without writing a controller.
- [[Guide - Importing animation from Blender and FBX]] `recall` - a clip is keyed in Blender (or Maya) and must end up as a published Roblox animation asset.
- [[Guide - Twelve animation principles in Roblox numbers]] `docs-read` - turning "make it feel better" into frame counts and degrees for an R15 or creature clip.

## Patterns (code)
- [[Pipeline - Blender to Roblox animation]] `docs-read`
- [[Pipeline - Video to animation]] `docs-read`
- [[Recipe - Paired attacker and victim with hit marker]] `docs-read`

## Recipes
- [[Recipe - Biped walk and run cycles]] `docs-read` - authoring or retiming an R15 walk or run so the feet do not slide at a given `WalkSpeed`.
- [[Recipe - Boss idle and presence loop]] `assumption` - a large creature or boss stands in view (lobby, intro, shop pet) and must feel alive without moving its feet. Decoded from clip 13071 in Intake log
- [[Recipe - Hit reactions, knockback and ragdoll hand-off]] `docs-read` - a character takes a hit, gets pushed, staggers, or dies into physics.
- [[Recipe - Idle variations]] `docs-read` - a character or NPC stands still and must look alive without drawing attention.
- [[Recipe - Jump, fall, land and dash]] `docs-read` - authoring airborne and dash clips and switching them from Humanoid state.
- [[Recipe - Melee attack timing]] `docs-read` - authoring light, heavy or combo attacks and wiring their hit and cancel windows.
- [[Recipe - Quadruped gaits and slither]] `assumption` - animating four-legged creatures or snakes, by hand or procedurally.
- [[Recipe - Retime a clip to gameplay length]] `docs-read`
- [[Recipe - Tool and weapon holds]] `docs-read` - a character must hold a sword, gun, torch or tray while the legs keep walking.

## Techniques
- [[Technique - Procedural joint animation in code]] `docs-read` - adding head look-at, lean, aim offsets or recoil on top of playing animation tracks.
- [[Technique - Secondary motion with delayed sine chains]] `docs-read` - tails, wings, ears, antennae, fins or tentacles should move without hand-keyed clips.

## Examples (with evidence)
- [[Example - R15 clips]]
- [[Example - Walk cycles]]

Back to [[Hubs Index]] and [[Home]].
