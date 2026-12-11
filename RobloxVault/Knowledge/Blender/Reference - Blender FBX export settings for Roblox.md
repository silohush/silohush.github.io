---
title: Reference - Blender FBX export settings for Roblox
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.ops.export_scene.html, https://docs.blender.org/manual/en/latest/files/import_export/fbx_legacy.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/export-requirements.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/export.md]
tags: [blender, fbx, export, bpy, brain/blender]
---
# Reference - Blender FBX export settings for Roblox

**Use when:** writing or reviewing an FBX export, by hand or with `bpy.ops.export_scene.fbx`.

## Key facts
Operator signature read from the Blender 5.3 Python API docs (the "current" docs on 2026-12-11). UI label, bpy argument, operator default, value for Roblox:

| UI option | Argument | Default | Use | Why |
|---|---|---|---|---|
| Path Mode | `path_mode` | `'AUTO'` | `'COPY'` | Roblox export page; needed for embedding |
| Embed Textures | `embed_textures` | False | True | textures travel inside the .fbx (only works with Copy) |
| Selected Objects | `use_selection` | False | True | keep cameras, lights, helpers out |
| Object Types | `object_types` | all six | `{'MESH','ARMATURE'}` (add `'EMPTY'` for `_Att` empties or cage parents) | |
| Custom Properties | `use_custom_props` | False | True only for avatar bodies | character export page |
| Scale | `global_scale` | 1.0 | 1.0 | |
| Apply Scalings | `apply_scale_options` | `'FBX_SCALE_NONE'` | `'FBX_SCALE_UNITS'` | Roblox recommended scale fix |
| Forward / Up | `axis_forward`, `axis_up` | `'-Z'`, `'Y'` | keep, see [[Reference - Blender to Roblox units, scale and axes]] | |
| Apply Unit | `apply_unit_scale` | True | True | |
| Apply Transform | `bake_space_transform` | False | False | docs: experimental, broken with armatures |
| Apply Modifiers | `use_mesh_modifiers` | True | True | Armature modifier is excluded automatically; prevents shape key export |
| Smoothing | `mesh_smooth_type` | `'OFF'` (Normals Only) | `'OFF'` | writes split normals; Blender docs prefer it when the importer reads custom normals |
| Vertex Colors | `colors_type` | `'SRGB'` | `'SRGB'`, or `'NONE'` to drop them | |
| Triangulate Faces | `use_triangles` | False | True for final export | you control the diagonals, not the importer |
| Tangent Space | `use_tspace` | False | True only with a normal map; needs tris or quads only | |
| Add Leaf Bones | `add_leaf_bones` | True | False | Roblox export page; avoids extra `_end` bones |
| Only Deform Bones | `use_armature_deform_only` | False | True when the rig has control or IK bones | |
| Primary / Secondary Bone Axis | `primary_bone_axis`, `secondary_bone_axis` | `'Y'`, `'X'` | keep | |
| Bake Animation | `bake_anim` | True | False unless the file carries keyframes | Roblox export page |
| NLA Strips / All Actions | `bake_anim_use_nla_strips`, `bake_anim_use_all_actions` | True, True | False, False | one animation track per file |
| Force Start/End Keying | `bake_anim_force_startend_keying` | True | False for avatar bodies | character export page |
| Sampling Rate | `bake_anim_step` | 1.0 | 1.0 | |
| Simplify | `bake_anim_simplify_factor` | 1.0 | 0.0 | character export page; keeps every baked key |

## Code
Unrun. Blender is not installed on the machine that wrote this; every argument name and enum value was checked against the 5.3 API page.

```python
import bpy

def export_fbx(path: str, with_anim: bool = False) -> None:
    """Export the selected meshes and armature with the Roblox settings."""
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={'MESH', 'ARMATURE'},
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        bake_space_transform=False,
        use_mesh_modifiers=True,
        mesh_smooth_type='OFF',
        colors_type='SRGB',
        use_triangles=True,
        use_tspace=False,
        add_leaf_bones=False,
        use_armature_deform_only=True,
        bake_anim=with_anim,
        bake_anim_use_nla_strips=False,
        bake_anim_use_all_actions=False,
        bake_anim_force_startend_keying=False,
        bake_anim_step=1.0,
        bake_anim_simplify_factor=0.0,
        path_mode='COPY',
        embed_textures=True,
    )
```

## Pitfalls
- `mesh_smooth_type='FACE'` (used by `Tools/blender/export_roblox_fbx.py`) writes per-face smoothing flags, not custom normals. It is fine for all-flat models; it loses weighted or custom normals. Prefer `'OFF'`.
- With `use_mesh_modifiers=True` shape keys are not exported. Avatar heads with shape-key based faces need modifiers applied by hand first.
- `use_triangles=True` makes linked duplicates into independent meshes in the file (Blender manual), so each copy becomes its own Roblox mesh asset. Export one copy and duplicate in Studio.
- The exporter lists "Material textures" under Missing in the Blender manual, while Roblox's page tells you to embed textures. Expect to check every texture after import.
- Blender 5.x has a separate native FBX **importer** (`bpy.ops.wm.fbx_import`); export is still this add-on operator.

## Verify in Studio
Unrun. On first use: export a bevelled cube plus a two-bone skinned cylinder, import, and confirm scale, facing, flat or smooth shading, bone count (no `_end` bones) and that the texture arrives.

Related: [[Reference - Blender glTF and GLB export for Roblox]], [[Reference - Studio 3D Importer settings]], [[Workflow - Blender export]]
