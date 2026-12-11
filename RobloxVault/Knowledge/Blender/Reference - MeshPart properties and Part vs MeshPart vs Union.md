---
title: Reference - MeshPart properties and Part vs MeshPart vs Union
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MeshPart.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TriangleMeshPart.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PartOperation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/CollisionFidelity.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/meshes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/solid-modeling.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [meshpart, collision, renderfidelity, union, parts, brain/blender]
---
# Reference - MeshPart properties and Part vs MeshPart vs Union

**Use when:** configuring an imported mesh, or choosing between primitive Parts, an imported MeshPart and a Studio union.

## Key facts
`MeshPart` inherits `TriangleMeshPart` > `BasePart`. `CollisionFidelity`, `FluidFidelity` and `MeshSize` are declared on `TriangleMeshPart` and shared with unions.

| Property | Type, default | Notes |
|---|---|---|
| `MeshId` / `MeshContent` | ContentId / Content | Scripts cannot write either (collision cannot be rebuilt live). Create with `AssetService:CreateMeshPartAsync(content, options)` or swap with `MeshPart:ApplyMesh(otherMeshPart)`. |
| `TextureID` / `TextureContent` | ContentId / Content | Writable at runtime. `""` or `Content.none` removes the texture. Ignored for colour while a `SurfaceAppearance` child exists. |
| `DoubleSided` | bool, false | Draws both faces; for cards (leaves, hair, cloth). Costs more. |
| `RenderFidelity` | `Enum.RenderFidelity`, Automatic | Automatic, Precise, Performance. Not replicated. |
| `CollisionFidelity` | `Enum.CollisionFidelity` | Default, Hull, Box, PreciseConvexDecomposition, Tunable. Not readable or writable by scripts at runtime; set it in Studio or in the `CreateMeshPartAsync` options. |
| `CollisionPrecision` | float 0 to 1 | Only with Tunable; plugin-security write. 0 = cheapest, 1 = closest to the visual mesh. |
| `MeshSize` | Vector3, read-only | Size of the source geometry. `part.Size / part.MeshSize` is the applied scale. |
| `HasSkinnedMesh` | bool, hidden | True when the mesh carries bone data. |

CollisionFidelity meanings: **Box** bounding box; **Hull** convex hull; **Default** voxel-based convex decomposition, fast, loose around holes and doorways; **PreciseConvexDecomposition** closest fit, most memory and compute; **Tunable** a slider between the two.

`CreateMeshPartAsync` options table keys: `CollisionFidelity`, `RenderFidelity`, `FluidFidelity` (defaults Default, Automatic, Automatic).

Automatic render fidelity distances: under 250 studs highest, 250 to 500 medium, 500 and beyond lowest.

## How to do it
Choosing the part type:
- **Part** (Block, Ball, Cylinder, Wedge, CornerWedge): blockouts, floors, walls, invisible colliders, anything resized in game. Cheapest collision. Many Parts in one creature cost more than one mesh (see the frost ram figure in [[Style - Voxel stud creatures]]).
- **MeshPart**: any authored shape: props, creatures, weapons, kit pieces. Identical `MeshId` plus identical texture or SurfaceAppearance batches into one draw call.
- **UnionOperation** (Studio CSG, or `GeometryService` at runtime): quick cut-outs and destructible geometry. No UVs you control, `SmoothingAngle` shading only, results above 20,000 triangles are simplified, and each unique union is its own geometry. Replace finished unions with a Blender mesh.

Collision rule of thumb (from the performance guide):
- small or decorative: Box, and `CanCollide = false` if nothing touches it;
- small to medium solid props: Box or Hull;
- walkable or hollow shapes (arches, bowls): Default, or better, invisible Parts as colliders with the mesh set to Box and non-colliding;
- PreciseConvexDecomposition only where gameplay needs it. Explorer filter `CollisionFidelity=PreciseConvexDecomposition` lists them.

Server Script example (ServerScriptService), creating a mesh by ID:

```lua
local AssetService = game:GetService("AssetService")
local Workspace = game:GetService("Workspace")

local MESH_ID = 0 -- replace with an uploaded mesh asset ID

local ok, result = pcall(function()
	return AssetService:CreateMeshPartAsync(Content.fromAssetId(MESH_ID), {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Automatic,
	})
end)

if ok then
	local part: MeshPart = result
	part.Anchored = true
	part.Parent = Workspace
	print("scale applied:", part.Size / part.MeshSize)
else
	warn("CreateMeshPartAsync failed:", result)
end
```

## Pitfalls
- Setting `MeshPart.MeshId` from a script errors. Clone a template or use the two methods above.
- A non-colliding part still stores its collision geometry in memory; set it to Box as well as turning `CanCollide` off.
- Bones move the rendered surface only. Collision stays at the rest shape.
- `Performance` render fidelity is not accepted on unions (`PartOperation.RenderFidelity` allows Automatic and Precise).
- `CreateMeshPartAsync` yields and throws; always `pcall`.

## Verify in Studio
Unrun. Toggle Collision fidelity in the viewport Visualization Options and compare Box, Hull and Default on one arch-shaped mesh; check the Luau above with a real asset ID.

Related: [[Reference - Studio 3D Importer settings]], Guide - Mesh LOD and render performance in Roblox (planned), [[Reference - SurfaceAppearance PBR maps and texture limits]]
