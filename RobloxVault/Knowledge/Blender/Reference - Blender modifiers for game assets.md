---
title: Reference - Blender modifiers for game assets
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.types.BevelModifier.html, https://docs.blender.org/api/current/bpy.types.MirrorModifier.html, https://docs.blender.org/api/current/bpy.types.SolidifyModifier.html, https://docs.blender.org/api/current/bpy.types.ArrayModifier.html, https://docs.blender.org/api/current/bpy.types.DecimateModifier.html, https://docs.blender.org/api/current/bpy.types.TriangulateModifier.html, https://docs.blender.org/api/current/bpy.types.WeightedNormalModifier.html, https://docs.blender.org/api/current/bpy.types.SubsurfModifier.html, https://docs.blender.org/api/current/bpy.types.BooleanModifier.html, https://docs.blender.org/api/current/bpy.types.RemeshModifier.html, https://docs.blender.org/api/current/bpy.types.ObjectModifiers.html, https://docs.blender.org/manual/en/latest/modeling/modifiers/introduction.html, https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/decimate.html, https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/weighted_normal.html]
tags: [blender, modifiers, bevel, mirror, bpy, brain/blender]
---
# Reference - Blender modifiers for game assets

**Use when:** setting up a non-destructive stack for a prop or creature, or adding modifiers from a script.

## Key facts
Property names and defaults are from the Blender 5.3 API pages. Create with `obj.modifiers.new(name, type)`; new modifiers go to the bottom of the stack and the stack runs top to bottom.

| Modifier (`type`) | Settings for game assets | API defaults worth knowing |
|---|---|---|
| Mirror `'MIRROR'` | `use_axis = (True, False, False)`, `use_clip = True`, `use_mirror_merge = True`, `merge_threshold = 0.001`; `use_mirror_u` to flip mirrored UVs | `use_axis` defaults to all False when created from Python; `use_clip` False |
| Array `'ARRAY'` | `count`, `use_relative_offset` + `relative_offset_displace`, or `use_constant_offset` + `constant_offset_displace` in studs; `use_merge_vertices = True` for chains, fences, teeth | merge off, threshold 0.01 |
| Boolean `'BOOLEAN'` | `operation` `'DIFFERENCE' | 'UNION' | 'INTERSECT'`, `object`, `solver` `'EXACT'` (also `'FLOAT'`, `'MANIFOLD'`) | default DIFFERENCE, EXACT. Always clean the result by hand: booleans leave n-gons. |
| Solidify `'SOLIDIFY'` | `thickness` in studs, `offset = -1` (inward) or `1`, `use_even_offset = True`, `use_rim = True` | thickness 0.01, offset -1, even offset False |
| Bevel `'BEVEL'` | `width` 0.03 to 0.15 studs (starting value), `segments = 1`, `limit_method = 'ANGLE'`, `angle_limit` 0.52 rad (30 degrees), `harden_normals = True` for smooth-shaded hard surface, `use_clamp_overlap = True` | width 0.1, segments 1, limit ANGLE, miter SHARP |
| Subdivision `'SUBSURF'` | avoid on game meshes; if used, `levels = 1` and `subdivision_type = 'SIMPLE'` only to add loops | levels 1, render_levels 2. Each Catmull-Clark level multiplies faces by 4. |
| Remesh `'REMESH'` | `mode = 'BLOCKS'` with `octree_depth` 3 to 5 for a voxel look; `'VOXEL'` + `voxel_size` only as a sculpt base, never final | mode VOXEL, octree depth 4 |
| Decimate `'DECIMATE'` | `decimate_type = 'COLLAPSE'` with `ratio`; `'DISSOLVE'` (Planar) with `angle_limit` about 0.087 rad (5 degrees) for flat-sided models; `'UNSUBDIV'` with even `iterations` for grid topology; `use_collapse_triangulate = True` for exact ratios | ratio 1.0. Destroys UV seams and silhouettes if pushed; use for LODs and AI-generated meshes. |
| Weighted Normal `'WEIGHTED_NORMAL'` | `mode = 'FACE_AREA'`, `weight = 50`, `keep_sharp = True`; the mesh must be smooth shaded | weight 50 = neutral |
| Triangulate `'TRIANGULATE'` | `quad_method = 'SHORTEST_DIAGONAL'` (or `'FIXED'` when custom normals matter), `ngon_method = 'BEAUTY'`, `keep_custom_normals = True`, `min_vertices = 4` | keep_custom_normals False |

## How to do it
Stack order, top to bottom:
1. Mirror
2. Array
3. Boolean
4. Solidify
5. Bevel
6. Subdivision or Remesh (rare)
7. Decimate (only for LOD copies)
8. Weighted Normal
9. Triangulate (last, so the exported diagonals are the ones you inspected)
10. Armature stays in the stack and is never applied; the exporters skip it.

Reasoning: generate geometry first, round edges after all edges exist, fix normals after every topology change, triangulate after normals.

Unrun bpy example (names checked against the 5.3 API):

```python
import bpy

def add_game_stack(obj: bpy.types.Object, bevel_width: float = 0.06) -> None:
    mirror = obj.modifiers.new("Mirror", 'MIRROR')
    mirror.use_axis = (True, False, False)
    mirror.use_clip = True
    mirror.use_mirror_merge = True
    mirror.merge_threshold = 0.001

    bevel = obj.modifiers.new("Bevel", 'BEVEL')
    bevel.width = bevel_width
    bevel.segments = 1
    bevel.limit_method = 'ANGLE'
    bevel.angle_limit = 0.5236          # 30 degrees
    bevel.use_clamp_overlap = True

    tri = obj.modifiers.new("Triangulate", 'TRIANGULATE')
    tri.quad_method = 'SHORTEST_DIAGONAL'
    tri.keep_custom_normals = True

def apply_all(obj: bpy.types.Object) -> None:
    """Apply every modifier except Armature. Object Mode, obj active."""
    bpy.context.view_layer.objects.active = obj
    for mod in list(obj.modifiers):
        if mod.type != 'ARMATURE':
            bpy.ops.object.modifier_apply(modifier=mod.name)
```

## Pitfalls
- Bevel after Mirror with unapplied object scale gives uneven widths. Apply scale first.
- Mirror created in Python does nothing until `use_axis` is set.
- `modifier_apply` fails on a mesh with shape keys and on multi-user mesh data (pass `single_user=True` for the latter).
- Both exporters apply modifiers themselves (`use_mesh_modifiers`, `export_apply`), but the triangle count you report must come from the evaluated mesh, not the base mesh.
- Solidify on a closed mesh creates a hidden inner shell: double the triangles for nothing.
- Roblox's avatar export pages tell you to apply or delete modifiers before export.

## Verify in Studio
Unrun. Compare a bevelled crate with and without Weighted Normal after import to confirm custom normals survive the chosen export format.

Related: [[Guide - Low-poly prop modelling workflow in Blender]], [[Guide - Blender shading, normals and faceted looks]], Reference - Blender Python essentials for automation (planned)
