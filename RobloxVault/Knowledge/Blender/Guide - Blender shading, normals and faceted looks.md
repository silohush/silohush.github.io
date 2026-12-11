---
title: Guide - Blender shading, normals and faceted looks
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.types.Mesh.html, https://docs.blender.org/api/current/bpy.types.MeshPolygon.html, https://docs.blender.org/api/current/bpy.ops.mesh.html, https://docs.blender.org/manual/en/latest/modeling/modifiers/normals/smooth_by_angle.html, https://docs.blender.org/manual/en/latest/modeling/meshes/editing/mesh/normals.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EditableMesh.yaml]
tags: [blender, normals, shading, flat, faceted, brain/blender]
---
# Guide - Blender shading, normals and faceted looks

**Use when:** a model must look faceted (shard, chunky, voxel styles), or smooth with crisp edges, and when estimating what that costs in vertices.

## Key facts
- A face is flat or smooth (`MeshPolygon.use_smooth`; stored as the `sharp_face` attribute). An edge can be marked Sharp. Final per-corner normals are `Mesh.corner_normals` ("split" normals), built from smooth flags, sharp edges and any custom normals.
- **The old Auto Smooth checkbox is gone.** The Blender 5.3 `Mesh` page has no `use_auto_smooth` or `auto_smooth_angle`. Scripts written for 4.0 and earlier that set them fail. Replacements, all in the 5.3 API:
  - `bpy.ops.object.shade_flat(keep_sharp_edges=True)`, `bpy.ops.object.shade_smooth(keep_sharp_edges=True)`
  - `bpy.ops.object.shade_smooth_by_angle(angle=0.523599, keep_sharp_edges=True)`: smooth shade and mark edges sharper than the angle as Sharp (edits the mesh once).
  - `bpy.ops.object.shade_auto_smooth(use_auto_smooth=True, angle=0.523599)`: adds the **Smooth by Angle** modifier, a geometry-nodes asset from the bundled Essentials library, so the split updates live. Options: Angle, Ignore Sharpness.
  - Data level, no operator or context needed: `mesh.shade_flat()`, `mesh.shade_smooth()`, `mesh.set_sharp_from_angle(angle=...)`.
  - Edit Mode: `bpy.ops.mesh.mark_sharp(clear=False)`, `bpy.ops.mesh.set_sharpness_by_angle(angle=0.523599)`.
- Custom split normals: `mesh.normals_split_custom_set(normals)` (one vector per corner), `mesh.normals_split_custom_set_from_vertices(normals)`, flag `mesh.has_custom_normals`, clear with `bpy.ops.mesh.customdata_custom_splitnormals_clear()`. The Weighted Normal modifier writes custom normals.
- `Mesh.from_pydata(vertices, edges, faces, shade_flat=True)` marks new faces flat by default.

## How to do it
**Faceted style** (shard, chunky, skeleton recipes): shade flat. Nothing else is needed; do not add sharp edges or custom normals on top.

**Smooth with hard edges** (rounded barrels, capsule limbs): shade smooth, then Smooth by Angle at 30 degrees, then mark the few extra edges Sharp by hand. For bevelled hard-surface props add Weighted Normal so large flat faces stay flat.

**Vertex cost.** A GPU vertex is one unique combination of position, normal, UV and colour. Every hard edge splits the vertices along it.
- Fully smooth closed mesh: vertices are about triangles / 2.
- Fully flat, quads: 4 vertices per quad = 2 x triangles.
- Fully flat, triangles (shards, low-poly rocks): 3 x triangles.
- A cube: 8 positions, 12 triangles, 24 rendered vertices when flat.
So a 6,000 triangle faceted creature renders about 18,000 vertices, six times a smooth one. Roblox's documented per-mesh limit is triangles (20,000); the only documented vertex number is `EditableMesh`'s 60,000, which is exactly 3 x 20,000. Flat shading therefore never breaks a limit by itself, but it does raise memory and skinning cost: budget faceted skinned creatures lower.

Unrun bpy (calls checked against the 5.3 API):

```python
import bpy, math

def set_faceted(obj: bpy.types.Object) -> None:
    obj.data.shade_flat()

def set_smooth_with_hard_edges(obj: bpy.types.Object, degrees: float = 30.0) -> None:
    mesh = obj.data
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(degrees))

def split_vertex_estimate(obj: bpy.types.Object) -> int:
    """Upper bound of rendered vertices: one per face corner (fully flat)."""
    return len(obj.data.loops)
```

## Pitfalls
- Flat faces exported with `mesh_smooth_type='OFF'` (Normals Only) carry correct split normals. If an importer recomputes normals, facets turn into soft blobs: re-export with Triangulate on and check again, or use Edge Split as a last resort (it duplicates real vertices and breaks watertightness).
- Smooth shading on a low-poly model without sharp edges gives dark gradient smears across large faces.
- A Mirror or Array seam that is not merged shows as a hard line under smooth shading.
- Inverted faces look fine in Blender's solid view with backface culling off. Turn on Face Orientation overlay (blue outside, red inside) before export.
- Custom normals are lost by most topology edits; add Weighted Normal late in the stack.
- A normal map needs tangents, which need UVs, and tangent export wants triangles or quads only.

## Verify in Studio
Unrun. Import one flat-shaded icosphere and one smooth-by-angle cylinder as FBX and as GLB; confirm facets stay crisp and the cylinder caps stay flat. Compare the triangle count shown in the Importer with Blender's.

Related: [[Reference - Blender modifiers for game assets]], [[Recipe - Faceted shard creature in Blender]], [[Style - Chunky faceted creatures]]
