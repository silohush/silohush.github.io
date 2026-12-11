---
title: Guide - Studio building toolkit and solid modelling
type: guide
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/solid-modeling.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/models.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/meshes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/pivot-tools.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/align-tool.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/explorer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GeometryService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/CollisionFidelity.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RenderFidelity.yaml]
tags: [studio, solid-modelling, pivot, collision, meshes, brain/world]
---
# Guide - Studio building toolkit and solid modelling

**Use when:** building by hand in Studio or in code and choosing between plain Parts, unions, meshes, Models and Folders.

## Key facts
- Studio solid modelling tools and shortcuts (Windows; Mac uses Cmd for Ctrl): Union `Shift+Ctrl+G`, Intersect `Shift+Ctrl+I`, Negate `Shift+Ctrl+N`, Separate `Shift+Ctrl+U`. To cut a hole: negate the cutter, then union it with the target.
- Grouping: Model `Ctrl+G`, Folder `Alt+Ctrl+G`, ungroup `Ctrl+U`. Move `2`, Scale `3`, Rotate `4`, world/local axes `Ctrl+L`, lock `Alt+L`.
- In code use `GeometryService:UnionAsync`, `SubtractAsync`, `IntersectAsync` `(mainPart, otherParts, options?)`. They yield, return an array, leave the inputs intact and return unparented results in the main part's coordinate space. They replace the older `BasePart:UnionAsync` family.
- Options keys: `CollisionFidelity`, `RenderFidelity`, `FluidFidelity`, `SplitApart` (default true: each separate body becomes its own part).
- Results copy the main part's Color, Material, MaterialVariant, Reflectance, Transparency, CanCollide, Anchored and physical properties.
- A result above 20,000 triangles is simplified to 20,000, or the call errors.
- There is no negate method on the legacy path; the docs give the `rbxNegate` tag for it. The API dump also lists `GeometryService:NegateAsync` and `SeparateAsync` (existence checked, behaviour not read).
- `PartOperation.UsePartColor` (default false) makes a union one colour. `SmoothingAngle` is adjustable in Studio only.
- `Enum.CollisionFidelity`: `Default`, `Hull`, `Box`, `PreciseConvexDecomposition`, `Tunable`. View it with Visualization Options, Collision fidelity.
- Pivot: `PVInstance:GetPivot()` and `PivotTo()`. A Model with a `PrimaryPart` uses that part's pivot; without one it uses `WorldPivot`. Studio Pivot tools: Edit Pivot, Snap, Reset (to bounding box centre).
- Align Tool settings: Mode (min, centre, max), Align In (axes), Relative To (Selection Bounds or Active Object).

## How to do it
1. Model or Folder: use a Model for anything that moves, clones, streams or has a pivot as one unit (a house, a tree, a kit piece). Use a Folder for pure sorting (all trees of a zone). Folders have no pivot and no bounding box.
2. Put each prop's pivot at the bottom centre so `PivotTo` on a ground hit point stands it on the ground.
3. Choose the primitive first. Block, Wedge, CornerWedge, Cylinder and Ball cover most blocky maps and cost nothing to store.
4. Union only when the shape cannot be made from primitives (arches, window holes). Keep unions under 10 source parts (starting value) and set collision to `Box` or `Hull` unless players walk inside the hole.
5. Use a MeshPart when the silhouette is curved or organic, when the same shape repeats more than 20 times (starting value), or when a union would pass 2,000 triangles (starting value). Mesh limits are in [[Roblox mesh, rig and texture limits - reference]].
6. Decorative meshes and unions: `CanCollide = false`, or `CollisionFidelity = Box`, and one invisible block as the collider.

## Code
```lua
-- Server Script or ModuleScript required by the server: cut a doorway in an anchored wall
local GeometryService = game:GetService("GeometryService")

local function cutDoorway(wall: BasePart, width: number, height: number): { Instance }?
	local cutter = Instance.new("Part")
	cutter.Anchored = true
	cutter.Size = Vector3.new(width, height, wall.Size.Z + 1)
	cutter.CFrame = wall.CFrame * CFrame.new(0, (height - wall.Size.Y) / 2, 0)

	local ok, result = pcall(function()
		return GeometryService:SubtractAsync(wall, { cutter }, {
			CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition,
			SplitApart = false,
		})
	end)
	cutter:Destroy()
	if not ok then
		warn("cutDoorway failed:", result)
		return nil
	end
	for _, piece in result do
		piece.Name = wall.Name
		piece.Parent = wall.Parent
	end
	wall:Destroy()
	return result
end

return cutDoorway
```
The doorway assumes the wall's local Z axis is its thickness and local Y is up. Width 6 and height 8 studs (starting values) fit the default avatar; see [[Reference - Scale and metrics in studs]].

## Pitfalls
- Unions with `Default` or precise collision on hundreds of props raise physics cost. Check the collision view before shipping.
- A doorway needs precise collision or `Hull` will seal the hole. That is why the code above asks for `PreciseConvexDecomposition`.
- Union faces are box-mapped, so textures can stretch on slanted faces.
- Solid modelling needs watertight inputs. Zero-thickness or self-intersecting meshes fail.
- Client-side calls work only on client-created parts and never replicate to the server.
- Unioning a whole building into one part breaks streaming and occlusion. Keep pieces at kit size, see [[Guide - Modular building kits with Parts]].

## Verify in Studio
Nothing here has been run in Studio. Not yet run: the `cutDoorway` function. To check: place a 20 x 12 x 1 anchored wall, call the function, walk through the hole, and open Visualization Options, Collision fidelity to confirm the hole is open in the collision shape.

Related: [[Reference - Part properties for building]], [[Guide - Modular building kits with Parts]], [[Technique - Fast building in code]], [[World building basics]]
