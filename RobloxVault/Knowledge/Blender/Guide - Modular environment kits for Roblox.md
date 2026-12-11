---
title: Guide - Modular environment kits for Roblox
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)", https://docs.blender.org/api/current/bpy.types.Object.html]
tags: [blender, modular, environment, kit, pivot, brain/blender]
---
# Guide - Modular environment kits for Roblox

**Use when:** building walls, floors, roofs, trims and props in Blender that must snap together cleanly in Studio.

## Key facts
- Work in studs: with unit scale handled at export (see [[Reference - Blender to Roblox units, scale and axes]]), one Blender unit is one stud.
- Pick **one module size** and keep every piece a whole multiple of it. Starting values: 4 studs for interior kits (wall 4 or 8 wide, 12 tall), 8 or 16 for exteriors. A default character is roughly 5 studs tall (recall), so a 12-stud wall and an 8 x 5 door opening read correctly.
- The pivot decides how a piece snaps. The importer keeps the Blender origin per mesh when **Use Imported Pivot** is on (default on), and the model pivot is the file origin when **Set Pivot to Scene Origin** is on (default on).
- Reused meshes with identical textures or SurfaceAppearance are instanced by the renderer. A kit is efficient because of reuse; every unique mesh is a new asset and a new batch.
- Trim sheets (one texture holding strips that many pieces UV into) are the texture counterpart of mesh reuse and are recommended in the Roblox performance guide.
- Per mesh limit: 20,000 triangles. Kit pieces should sit far below it (starting values: wall 12 to 60, door frame 80, pillar 60, roof tile section 100).

## How to do it
1. **Write the grid down first**: module (4), wall height (12), wall thickness (1), floor thickness (1). Every dimension in the kit is a multiple of 1 stud; every footprint a multiple of the module.
2. **Pivot convention**, one rule for the whole kit:
   - walls: bottom centre of the wall's footprint, on the grid line;
   - floors and ceilings: a bottom corner (or bottom centre for odd sizes);
   - corners and pillars: the exact grid intersection;
   - props: bottom centre.
3. **Model the minimum set**: wall, wall with door, wall with window, half wall, outer corner, inner corner, floor, ceiling, pillar, trim, stair (rise 1, run 1.5 starting value), roof straight, roof corner, roof end.
4. **Make faces meet, not overlap.** Coplanar overlapping faces z-fight. Either walls own the corner (pillar piece covers the joint) or walls are mitred; decide once.
5. **Close every piece** (thickness on every wall) so it is watertight and looks right from both sides.
6. **UV to a shared trim sheet or palette**; keep texel density equal across pieces (starting value: 512 pixels per 8 studs, in line with the Roblox table that gives a 10 x 10 stud surface a 512 texture).
7. **One .blend, one object per piece**, each at the world origin on export or laid out in a row with origins set correctly. Name `Kit_Wall_4x12_A`, `Kit_Corner_Out_A`.
8. **Export each piece to its own file** or all together; in the importer keep Merge Meshes off so the pieces stay separate MeshParts with their own pivots.
9. **In Studio**: set the move increment to the module size, turn Anchored on at import, put each piece in a `Model` in a kit folder in `ReplicatedStorage` or `ServerStorage`, and build by duplicating.
10. **Collision**: walls and floors Box; door and window walls Hull is wrong (it fills the hole), so use Default or PreciseConvexDecomposition for those, or split the wall into three Box pieces.

Unrun bpy check that a kit piece is on the grid (properties checked against the Blender 5.3 API docs):

```python
import bpy

def off_grid(obj: bpy.types.Object, module: float = 4.0, step: float = 1.0, tol: float = 1e-4) -> list[str]:
    problems = []
    dx, dy, dz = obj.dimensions
    if abs(dx / module - round(dx / module)) > tol and abs(dy / module - round(dy / module)) > tol:
        problems.append(f"footprint {dx:.3f} x {dy:.3f} not a multiple of {module}")
    for axis, value in zip("xyz", obj.location):
        if abs(value / step - round(value / step)) > tol:
            problems.append(f"origin {axis}={value:.4f} off the {step} grid")
    if any(abs(s - 1.0) > tol for s in obj.scale):
        problems.append("scale not applied")
    return problems
```

## Pitfalls
- Origins left at the mesh centre: pieces snap half a wall-thickness off and gaps appear at every corner.
- Sizes like 3.98 from an applied bevel or a scaled import. Type exact dimensions; check with the script above.
- Merge Meshes on import turns the whole kit into one part.
- Importing the same piece in ten files creates ten assets and no instancing.
- Mirrored pieces made with negative scale import with inverted faces. Apply scale and recalculate normals, or build left and right variants.
- Hull collision on arches and doorways blocks the opening.
- Light leaks at joints: thin walls with no overlap at corners leak shadows. Pillar pieces that overlap the joint fix it.

## Verify in Studio
Unrun. Build a 3 x 3 room from the kit with snapping at the module size: no gaps, no z-fighting, doors passable, and the draw-call count stays flat when the room is duplicated ten times.

Related: [[Recipe - Low-poly tree, rock and foliage kit]], [[Reference - Studio 3D Importer settings]], [[Workflow - Map blockout]]
