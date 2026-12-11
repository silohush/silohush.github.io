---
title: Recipe - Faceted shard creature in Blender
type: recipe
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.types.Mesh.html, https://docs.blender.org/api/current/mathutils.html, https://docs.blender.org/api/current/bpy.types.BlendDataObjects.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/surface-appearance.md]
tags: [blender, creature, shard, low-poly, recipe, brain/blender]
---
# Recipe - Faceted shard creature in Blender

**Use when:** building a pet, mount or boss in the layered crystal-plate look described in [[Style - Faceted shard creatures]].

## Key facts
- Roblox limits that shape the build: 20,000 triangles per mesh, one material per mesh object, watertight geometry.
- The look is flat shaded, so rendered vertices are about 3 x triangles (see [[Guide - Blender shading, normals and faceted looks]]).
- A closed four-sided shard (square base, one tip) is 5 vertices and 6 triangles. A three-sided one is 4 triangles. Open-bottom shards save 2 triangles but break the watertight rule and show holes from below.
- Three colour families: neutral body, accent, glow. That means three mesh objects: `Body`, `Accent`, `Glow`.
- Glow in Roblox: either the `Glow` MeshPart uses the Neon material, or a SurfaceAppearance with an emissive mask. Bloom strength decides how hot it reads ([[Glow tools - Bloom Highlight and friends]]).
- The numbers below are starting values, not measured.

## Steps
1. **Silhouette core** (Body object). Torso: an ico sphere with 1 subdivision (80 triangles) scaled to about 4 x 2.4 x 2.6 studs for a pet. Head: a second ico sphere at 45 to 60 percent of the torso length, pushed forward and up. Legs: four tapered boxes (12 triangles each), short and thick. Tail: three tapered boxes or one bent cone with 5 sides. Model half and mirror on X.
2. **Anchor feature** (antlers, horns, crest, wings). Separate pieces from stretched cones with 4 to 5 sides or sheared cubes. Make it 30 to 50 percent larger than feels natural. Check the front, side and three-quarter views before continuing.
3. **Shard plates.** One shard = a cube or cone scaled long, thin and sheared so the tip leans back. Lay them like roof tiles from tail to head so each row covers the base of the next; rotate each 20 to 35 degrees up from the surface; sink the base 10 to 20 percent into the body. Sizes: back and shoulders 0.9 to 1.4 studs long, flanks 0.6 to 0.9, face and paws 0.25 to 0.5. Vary length by plus or minus 20 percent and yaw by plus or minus 12 degrees so rows do not look machined.
4. **Accent**: every third to fifth shard, plus claws and horn tips, goes to the Accent object.
5. **Glow**: eyes (two small octahedra), 3 to 8 crystal tips or cracks. Keep glow under 5 percent of visible surface.
6. **Shade flat**, apply transforms, origin at the ground between the feet, creature facing -Y.
7. **Budget check**, then export. Rig after the shape is approved ([[Guide - Rigging in Blender for Roblox skinned meshes]]): shards follow the nearest single bone with weight 1 so plates never bend.

Triangle split for a 3,000 triangle pet (scale the same shares up to about 8,000 for a boss):

| Part | Share | Triangles | Notes |
|---|---|---|---|
| Torso, head, legs, tail | 15% | 450 | hidden under plates, keep crude |
| Anchor feature | 15% | 450 | this is the silhouette |
| Body shards | 45% | 1,350 | about 225 closed shards |
| Accent shards, claws | 15% | 450 | |
| Glow parts | 5% | 150 | |
| Reserve | 5% | 150 | fixes after review |

Unrun bpy helper that builds any number of closed shards into one mesh (every call checked against the Blender 5.3 API docs):

```python
import bpy
from mathutils import Matrix, Vector

def shard_geometry(width: float, depth: float, length: float, lean: float):
    """Closed 4-sided shard, base centred on the origin in XY, tip along +Z."""
    w, d = width / 2, depth / 2
    verts = [(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (lean, 0, length)]
    faces = [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
    return verts, faces

def build_shards(name: str, placements) -> bpy.types.Object:
    """placements: iterable of (position, direction, width, depth, length, lean)."""
    all_verts, all_faces = [], []
    for position, direction, width, depth, length, lean in placements:
        verts, faces = shard_geometry(width, depth, length, lean)
        rot = Vector(direction).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        mat = Matrix.Translation(Vector(position)) @ rot
        offset = len(all_verts)
        all_verts.extend((mat @ Vector(v))[:] for v in verts)
        all_faces.extend(tuple(i + offset for i in f) for f in faces)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(all_verts, [], all_faces, shade_flat=True)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
```

## Pitfalls
- Shard counts grow fast: 500 shards is already 3,000 triangles. Merge the smallest row into the body texture or delete it.
- Intersecting closed shards are watertight piece by piece, which the importer accepts, but hidden interior faces still cost triangles and overdraw.
- One mesh object with three material slots exports as three parts from glTF and is not allowed by the one-material rule; split objects deliberately so names stay stable.
- Thin shard tips flicker at distance. Minimum tip width 0.05 studs; let the far LOD drop the small rows.
- If the creature is skinned, a shard weighted to two bones stretches like rubber.

## Verify in Studio
Unrun. Import, apply Neon to `Glow`, and compare front, side and three-quarter screenshots against the reference at thumbnail size (Recipe - Headless three-view turnaround render (planned)). Record real triangle counts here.

Related: [[Style - Faceted shard creatures]], [[Example - Shard creatures]], Reference - Triangle and texture budgets by asset class (planned)
