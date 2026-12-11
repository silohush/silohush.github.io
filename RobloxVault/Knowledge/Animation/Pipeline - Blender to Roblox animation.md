---
region: animation
evidence: docs-read
title: Pipeline - Blender to Roblox animation
type: pattern
domain: animation
tags: [blender, fbx, export, rig, pipeline, draft, brain/cerebellum]
difficulty: advanced
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/en-us/art/modeling/export-requirements, https://create.roblox.com/docs/en-us/art/modeling/roblox-blender-plugin, https://create.roblox.com/docs/animation/editor]
related: [[Animation Editor and publishing - reference]], [[Pipeline - Video to animation]]
---

# Pipeline - Blender to Roblox animation

## Status
FBX export settings are from Roblox's export-requirements page. The animation import path from FBX into the Animation Editor is not documented on the pages read; steps marked (open) need Studio testing.

## Reference
Your Blender clips show a block rig with face labels (FRONT, BACK, R, L, U, D), controls MasterControl, RightArm_FX, LeftArm_FX, RightLeg_FX, LeftLeg_FX, Head, a dope sheet with walk phases (Right forward, Left passing, Left forward, Right passing, Loop boundary).

## Official Blender export settings
File > Export > FBX (.fbx):
- Path Mode: Copy; Embed Textures on.
- Transform > Apply Scalings: FBX Unit Scale.
- Armature: Add Leaf Bones off.
- Bake Animation: off unless exporting keyframed animation (then on).

## Official facts that matter
- Roblox animations run at 30 fps; author at 30 fps.
- The Roblox Blender plugin transfers 3D objects to Studio via Open Cloud. The page is about assets, not animation.
- The docs do not state the exact unit scale, the rig naming rules, or a bake frame rate. Verify in Studio.
- Loops: duplicate the first keyframes as the last.

## Steps (draft)
1. Build or import the rig matching the target (R15 or custom Motor6D rig). (open: required bone names)
2. Set the Blender scene to 30 fps.
3. Animate with phase markers (contact, passing, loop boundary) as in your reference.
4. Export FBX with the settings above, Bake Animation on.
5. Import into Studio; if the importer does not create an animation, retarget through the Animation Editor. (open)
6. Publish, copy the asset ID, load with `Animator:LoadAnimation`.

## Pitfalls
- Wrong scale from Apply Scalings; check against a default avatar.
- Leaf bones add extra joints.
- Face-labelled blocks help catch rotated or mirrored limbs.

## Check
Play in Studio beside the Blender preview at the same frame.
