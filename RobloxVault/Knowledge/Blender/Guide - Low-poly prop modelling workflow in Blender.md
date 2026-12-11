---
title: Guide - Low-poly prop modelling workflow in Blender
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md, https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.ops.mesh.html, https://docs.blender.org/api/current/bpy.types.MirrorModifier.html]
tags: [blender, modelling, low-poly, props, workflow, brain/blender]
---
# Guide - Low-poly prop modelling workflow in Blender

**Use when:** building a game prop (crate, lamp, sign, chest, barrel) by hand or planning the same steps for a script.

## Key facts
- Roblox geometry rules: at most 20,000 triangles per mesh, watertight, no zero-thickness surfaces, quads where possible, one material per mesh object.
- Work in stud numbers (Unit System None). A door is about 4 x 7 studs, a crate 3 to 4 studs, a character 5 to 6 studs tall.
- The object origin becomes the MeshPart pivot when the importer's Use Imported Pivot is on (default).
- Object names become instance names in Explorer.
- Hotkeys below are standard Blender defaults (recall); operator names were checked in the API docs.

## Steps
1. **Scene**: Unit System None, delete the default cube, camera and light. Put a 2 x 5.5 x 1 box in the scene as an avatar-height reference and exclude it from export.
2. **Block out** with primitives at final size: cube, cylinder with 8 to 12 sides, cone, ico sphere with 1 or 2 subdivisions. Judge the silhouette from the game camera distance before adding any detail.
3. **Mirror**: for symmetric props delete half and add a Mirror modifier (axis X, Clipping on, Merge on, threshold 0.001). Keep it live until the end.
4. **Shape** in Edit Mode: loop cut (Ctrl+R) only where the silhouette bends; extrude (E) for handles and legs; inset (I) then extrude inward for panels; bevel (Ctrl+B) with 1 segment on the edges that catch light. One bevel segment doubles the edge count along it; two segments are rarely worth it on mobile.
5. **Remove waste**: delete faces that can never be seen (undersides resting on the ground, faces inside other pieces) only if the result stays closed; otherwise keep the mesh watertight. Dissolve edge loops that do not change the outline.
6. **Separate by material**: one object per material (wood, metal, glow), or one object with a palette texture or vertex colours (see [[Guide - UV unwrapping and palette textures for Roblox]]).
7. **Normals**: Shift+N to recalculate outside; set flat or smooth shading (see [[Guide - Blender shading, normals and faceted looks]]).
8. **Apply transforms**: Ctrl+A > Rotation and Scale on every object. Location can stay.
9. **Origin**: place it where the prop meets the world: bottom centre for ground props, hinge edge for doors and lids, grip for hand-held items, wall contact face for wall props. Move the 3D cursor there, then Object > Set Origin > Origin to 3D Cursor.
10. **Name** objects `Crate_Body`, `Crate_Lid`; mesh data the same; no `.001` suffixes; no spaces.
11. **Triangulate** on export, check the count, export (see [[Reference - Blender FBX export settings for Roblox]]).

The same finishing steps in bpy (unrun; calls checked against the Blender 5.3 API docs):

```python
import bpy

def finish(obj: bpy.types.Object, pivot=(0.0, 0.0, 0.0)) -> None:
    """Apply rotation and scale, then move the origin to a world-space point."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.context.scene.cursor.location = pivot
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')
    obj.data.name = obj.name
```

`origin_set` types: `'GEOMETRY_ORIGIN'`, `'ORIGIN_GEOMETRY'`, `'ORIGIN_CURSOR'`, `'ORIGIN_CENTER_OF_MASS'`, `'ORIGIN_CENTER_OF_VOLUME'`.

## Pitfalls
- Scaling in Object Mode and forgetting to apply gives bevels of uneven width and a wrong import size.
- A Mirror modifier with Merge off leaves a seam of duplicate vertices down the middle: lighting splits there and the mesh is not watertight.
- Interior faces left after joining pieces waste triangles and cause z-fighting flicker.
- Paper-thin planes (flags, leaves) are invisible from behind unless DoubleSided is on; give signs and blades real thickness.
- Cylinders at the default 32 sides: a prop the size of a mug needs 8.
- `scene.cursor` was not opened in the API docs for this note (recall); `origin_set` and `transform_apply` were.

## Verify in Studio
Unrun. After the first import check pivot position (select the part, look at the pivot handle), size in studs, and shading on bevelled edges.

Related: [[Reference - Blender modifiers for game assets]], Checklist - Blender pre-export and Roblox post-import QA (planned), Reference - Triangle and texture budgets by asset class (planned)
