---
title: Workflow - Blender export
type: workflow
region: 3d
status: authored, unverified
verified: 2026-12-11
tags: [workflow, 3d, brain/parietal]
---
# Workflow - Blender export

**Status:** authored, unverified

## Produces
An FBX with the documented Roblox export settings, and a triangle estimate printed at export time.

## Needs
Blender (not installed on the machine that wrote this).

## Run
```
blender --background model.blend --python Tools/blender/export_roblox_fbx.py -- out.fbx [--anim]
```

## Expected inputs
A `.blend` with meshes and optionally one armature.

## Accepted defaults
Path Mode Copy, Embed Textures on, Apply Scalings FBX Units Scale, Add Leaf Bones off, rotation and scale applied before export.

## Editable output
The `.blend` itself.

## Import or install into the target tool
Studio Bulk Import. See [[Pipeline - Blender to Roblox animation]].

## Validation steps (what actually ran, and what did not)
RAN: Python syntax parse only.
DID NOT RUN: any Blender execution. Treat as unverified until the doctor reports Blender and a run is recorded.

## Known-good example
None yet. First task for a machine with Blender: export a cube and a skinned two-bone mesh, import both, record results.

## Recovery
If `export_scene.fbx` rejects an argument, the Blender version changed: read the operator signature in the installed version and update the script. Record the version in [[Tool Compatibility]].

## Related
[[Workflow - Procedural mesh and audit]], [[Capability Index]]
