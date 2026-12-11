---
title: Guide - Importing animation from Blender and FBX
type: guide
region: animation
status: recall
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/export-requirements.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/characters/adaptive-animation.md]
tags: [blender, fbx, import, pipeline, brain/animation]
---
# Guide - Importing animation from Blender and FBX

**Use when:** a clip is keyed in Blender (or Maya) and must end up as a published Roblox animation asset.

## Key facts
Checked in the docs:
- The Studio Importer accepts `.fbx`, `.obj` and `.gltf`. FBX and glTF carry hierarchies, rigs, skinning and animation data.
- Importer rig settings: **Rig Type** R15, Custom or No Rig (auto-detected); **Rig Scale** Default, Rthro, Rthro Narrow (R15 only); **Scale Unit** defaults to Studs.
- Blender FBX export: Transform > Apply Scalings = **FBX Unit Scale**; Armature > **Add Leaf Bones** off; **Bake Animation** on only when the file carries keyframes.
- Blender scene: Unit System **None** keeps 1 Blender unit = 1 stud.
- The Animation Editor timeline runs at 30 frames per second; saving stores a `KeyframeSequence` in ServerStorage with a reference in the rig's `AnimSaves`; exporting publishes the asset and gives the id.
- Face animation cannot be imported from a file (see Reference - Facial animation and FaceControls (planned)).
- A custom humanoid skeleton can play R15 clips after an Adaptive Animation remap.

From memory, not found on the pages read (recall, unchecked):
- The Animation Editor's "..." menu has an import entry for FBX animation that reads the clip from an FBX file onto the currently selected rig.
- Bone names in the FBX must equal the part or Bone names of the Studio rig; unmatched bones are skipped.
- Imported clips arrive with a key on every baked frame.

## Steps
1. **Match the rig first.** Export the rig from Studio or import your own rig once with the Importer, then animate that same skeleton. Do not rename bones afterwards.
2. Blender scene: 30 fps, Unit System None, armature and meshes with applied scale and rotation.
3. Animate. Put the loop's first pose on the last frame as well. Keep one action per clip.
4. Bake: Object > Animation > Bake Action with Visual Keying and Clear Constraints when the rig uses IK or constraints, so the deform bones carry plain keys.
5. Export FBX: Selected Objects, armature (and mesh if you need to re-import the rig), Apply Scalings FBX Unit Scale, Add Leaf Bones off, Bake Animation on, NLA Strips and All Actions off (starting value: one clip per file), Simplify 0 for exact keys or 0.5 to 1 to thin them (starting value).
6. Studio: select the rig, open the Animation Editor (Avatar tab, Clip Editor), import the FBX animation (recall, unchecked), scrub, and compare with the Blender preview at the same frame numbers.
7. Set Looping and Priority, rename the last keyframe `End` if it replaces a default clip, add markers, then export. For a group game, set Creator to the group.
8. Load with `Animator:LoadAnimation` (see [[AnimationTrack and Animator - reference]]).

Frame to time: `seconds = frame / 30`. A 24-frame walk loop is 0.8 s.

## Pitfalls
- Wrong scale: the character moves 100 times too far or not at all. Fix the unit settings in Blender, not with scale keys.
- Leaf bones add `_end` joints that match nothing.
- Control bones (IK targets, poles) exported without baking: limbs stay in rest pose.
- Root bone keyed with world translation: clips do not move the character in Roblox by themselves (recall, unchecked); keep locomotion in place and let the Humanoid move.
- A baked clip has no eases to edit. Keep the Blender file as the editable source and re-import instead of fixing keys in Studio.
- Dense baked keys cost memory; see Reference - Animation performance and memory (planned).
- The R15 block rig in Blender must use the Roblox part names (LeftUpperArm and so on, see [[Reference - R15 rig map and joint axes]]).

## Verify in Studio
Not run. The import menu path and the bone-matching rule are from memory; confirm them on the first import and update this note. Check: clip length in seconds equals frames / 30, feet do not slide, first and last frame match on loops.

Related: [[Pipeline - Blender to Roblox animation]], [[Guide - Custom rigs, AnimationController and skinned meshes]], [[Animation Editor and publishing - reference]], [[Recipe - Retime a clip to gameplay length]]
