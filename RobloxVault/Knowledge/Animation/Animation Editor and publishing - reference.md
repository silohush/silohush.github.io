---
region: animation
evidence: docs-read
title: Animation Editor and publishing - reference
type: reference
domain: animation
tags: [animation-editor, publishing, keyframes, looping, roblox-docs, brain/cerebellum]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/animation/editor, https://create.roblox.com/docs/animation/using]
related: [[AnimationTrack and Animator - reference]], [[Pipeline - Blender to Roblox animation]]
---

# Animation Editor and publishing - reference

## Facts from the docs
- Opens from the Avatar tab or Window > Avatar. Works on rigs only: a generated rig (Rig Generator) or a custom rig with Motor6D joints. For custom rigs, AssemblyRootPart must be the part that stays still (PrimaryPart does not set it).
- Animations run at **30 frames per second**. Timeline shows seconds:frames. Default length 1 second.
- Keyframes are created automatically when you move or rotate (R toggles Move/Rotate).
- Easing per keyframe: Linear, Constant, CubicV2, Elastic, Bounce; direction In, Out, InOut.
- Keyframe optimisation: automatic (3 or more identical consecutive keyframes collapse) plus an on-demand slider.
- Looping: the loop seam is not interpolated. Duplicate the first keyframes as the final keyframes.
- Saved as a KeyframeSequence in ServerStorage with an ObjectValue in the rig's AnimSaves folder. Clients cannot see it; move to ReplicatedStorage if needed.
- Replacing default animations (run, jump): rename the final keyframe to `End` (case-sensitive).
- Publish: menu "Publish to Roblox", title, optional description, pick the group for group games, Submit, then copy the asset ID.

## Using an animation
Humanoid rigs: `Animator:LoadAnimation` on an Animation whose AnimationId is `rbxassetid://ID`, then `Play()`. Default animations are replaced through the Animate script (for example `animateScript.run.RunAnim.AnimationId`); idle has two weighted variations.

## Pitfalls
- Forgetting the End keyframe rename for run or jump replacements.
- Looping clips with a visible seam.

## Check
Play the loop 5 times in Test mode and watch the seam.
