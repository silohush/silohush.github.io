---
title: Recipe - Low-poly tree, rock and foliage kit
type: recipe
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bmesh.ops.html, https://docs.blender.org/api/current/bpy.types.Mesh.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md]
tags: [blender, environment, foliage, low-poly, kit, brain/blender]
---
# Recipe - Low-poly tree, rock and foliage kit

**Use when:** a map needs natural dressing (trees, rocks, bushes, grass tufts) that is cheap to render and does not look copy-pasted.

## Key facts
- Roblox batches draws for parts that share the same mesh and the same texture or SurfaceAppearance. A kit of **few unique meshes placed many times** is the performance model; 200 copies of one rock cost far less than 200 different rocks.
- The importer does not merge duplicates: importing the same rock twice creates two mesh assets. Import each kit piece once and duplicate it in Studio.
- Variety comes from rotation, non-uniform scale (0.7 to 1.4) and colour tint in Studio, not from more meshes.
- Kit size (starting value): 3 trees, 4 rocks, 2 bushes, 2 ground tufts, 1 log, 1 stump. Thirteen meshes dress a whole biome.
- Triangle budgets (starting values): tree 150 to 400, rock 20 to 80, bush 40 to 120, tuft 8 to 24.

## Steps
**Rocks**
1. Start from an icosphere at subdivision 1 (80 triangles) or a cube.
2. Scale non-uniformly, then move 4 to 6 vertices by hand so no two faces are parallel. Flatten the bottom and sink it 10 percent below the origin plane so it sits into terrain.
3. Shade flat. Design each rock to look different from four sides; one mesh then gives four looks by rotation.

**Trees**
1. Trunk: 5- or 6-sided cone, base radius 0.6, top radius 0.25, height 5 to 8 (studs, starting values). Lean it 3 to 6 degrees.
2. Canopy: 2 to 4 squashed icospheres or cones, overlapping, largest lowest. Offset them off-centre for an asymmetric outline.
3. Delete faces hidden inside other pieces only if the piece stays closed; otherwise leave them (a few hidden triangles are cheaper than a non-watertight mesh).
4. Export trunk and canopy as **two meshes** when they need different colours or when the canopy should sway or fade separately; one mesh with a palette texture otherwise.

**Bushes and tufts**
1. Bush: one icosphere at subdivision 1, squashed to 60 percent height, three vertices pulled out as spikes.
2. Tuft: 3 to 5 thin wedges (4-sided pyramids), not crossed planes. Solid wedges avoid alpha textures, double-sided faces and transparency sorting.

**All pieces**
1. Origin at ground contact, centred. Apply scale.
2. Name with a kit prefix: `Nat_Rock_A`, `Nat_Tree_Pine_A`.
3. Collision in Studio: rocks Hull, trunks Box or a single invisible cylinder part, canopy and bushes and tufts `CanCollide = false`, `CanQuery = false`, and usually `CastShadow = false` for tufts.

Unrun bmesh helper (calls checked against the Blender 5.3 API docs):

```python
import bpy, bmesh, random
from mathutils import Vector

def make_rock(name: str, radius: float = 1.5, squash=(1.0, 0.8, 0.6), jitter: float = 0.25, seed: int = 1) -> bpy.types.Object:
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius)
    for v in bm.verts:
        v.co += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * (jitter * radius)
        v.co = Vector((v.co.x * squash[0], v.co.y * squash[1], v.co.z * squash[2]))
        v.co.z = max(v.co.z, -0.1 * radius)        # flat-ish underside
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_flat()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
```

Clamping Z can make several bottom vertices coplanar; that is intended. If two vertices land on the same point, run `bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.001)` before `to_mesh`.

## Pitfalls
- Leaf cards with alpha textures: they need `DoubleSided`, sort badly against other transparent things and cost overdraw on mobile. Solid canopies suit the low-poly look and avoid all three.
- Unique meshes per instance (sculpted variations) break draw-call batching and inflate memory.
- Per-instance SurfaceAppearance differences also break batching. Tint with the part colour where the appearance allows it rather than making new texture sets.
- Precise collision on foliage costs physics memory for nothing.
- Canopies above 20 studs wide in one mesh get coarse LOD pop; split big trees into trunk and canopy.

## Verify in Studio
Unrun. Scatter 300 instances, open Render Stats (Shift+F2) and compare draw calls against 300 unique meshes; confirm rocks sit into terrain and trees do not block the camera with invisible collision.

Related: [[Guide - Modular environment kits for Roblox]], Guide - Mesh LOD and render performance in Roblox (planned), [[Guide - Low-poly prop modelling workflow in Blender]]
