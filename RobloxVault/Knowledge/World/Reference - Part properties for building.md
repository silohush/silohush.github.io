---
title: Reference - Part properties for building
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Part.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PartType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/collisions.md]
tags: [parts, properties, collision, performance, decoration, brain/world]
---
# Reference - Part properties for building

**Use when:** a builder script creates Parts and must decide which switches to set for floors, walls, triggers and decoration.

## Key facts
| Property | Type | Notes |
|---|---|---|
| `Anchored` | bool | Immovable by physics. Two anchored parts never fire `Touched` on each other. An anchored part can still carry a non-zero `AssemblyLinearVelocity` (conveyors). Default false for `Instance.new("Part")` (recall). |
| `CanCollide` | bool | Physical blocking. When false and unanchored, the part falls out of the world. |
| `CanTouch` | bool | Whether `Touched`/`TouchEnded` fire. Both parts need it true. Connecting `Touched` on a part with CanTouch false throws. |
| `CanQuery` | bool | Included in raycasts and overlap queries. Only takes effect when `CanCollide` is false; a colliding part is always queryable. |
| `CastShadow` | bool | Turning it off can leave shadow artifacts; use on small or distant decoration. |
| `Massless` | bool | Ignored if the part is the assembly root. Only matters for unanchored welded assemblies. |
| `Material` | Enum.Material | Sets texture and default physical properties. `MaterialVariant` (string) picks a custom variant. |
| `Shape` | Enum.PartType | On `Part` only: `Ball`, `Block` (default), `Cylinder` (axis along X), `Wedge`, `CornerWedge`. |
| `Size` | Vector3 | 0.001 to 2048 per axis. Below 0.05 the physics size stays 0.05. |
| `Transparency` | 0 to 1 | 1 is not rendered at all. Values between 0 and 1 are expensive and sort unpredictably when overlapping. |
| `Reflectance` | 0 to 1 | Reflects the sky; ignored by some materials. |
| `CollisionGroup` | string | Default `"Default"`, name up to 100 characters. Maximum 32 groups per world. |
| `Color` / `BrickColor` | Color3 / BrickColor | Use `Color`. |
| `AudioCanCollide` | bool | Whether the part occludes and reflects simulated audio. |
| `Locked` | bool | Not selectable in Studio; set on finished ground. |

Collision groups: `PhysicsService:RegisterCollisionGroup` and `CollisionGroupSetCollidable` are superseded by the same methods on `Workspace` (`WorldRoot`).

## Values
| Role | Anchored | CanCollide | CanTouch | CanQuery | CastShadow |
|---|---|---|---|---|---|
| Floor, wall | true | true | false unless a script listens | true | true |
| Decoration out of reach (skyline, far props) | true | false | false | false | false |
| Small ground scatter | true | false | false | false | false |
| Trigger volume, kill brick (invisible) | true | false | true | false | false |
| Invisible wall | true | true | false | true (forced) | false |
| Simple collision under detailed art | true | true | false | true | false, Transparency 1 |

Docs state a small gain when both CanTouch and CanCollide are false (no part-to-part contact work). Collision data for meshes still costs memory unless fidelity is Box or Hull.

## Code
```lua
-- ModuleScript in ServerStorage: one constructor used by every map builder
local Build = {}
function Build.part(props: {[string]: any}, parent: Instance, decor: boolean?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = Enum.Material.SmoothPlastic
	if decor then
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = false
	else
		p.CanTouch = false
	end
	for k, v in props do
		(p :: any)[k] = v
	end
	p.Parent = parent  -- parent last
	return p
end
return Build
```

## Pitfalls
- Setting `CanQuery = false` on a colliding part does nothing; mouse targets and raycasts still hit it.
- `CanTouch = false` on a floor breaks any script that later connects `Touched` to it (error, not silence).
- Unanchored decoration with CanCollide false falls to `Workspace.FallenPartsDestroyHeight` and is deleted.
- Cylinders are oriented along X: rotate 90° about Z for a vertical column.
- Semi-transparent stacks (glass behind glass, water planes) cause overdraw; the docs advise only 0 or 1 where possible.

## Verify in Studio
Not run. Confirm the Instance.new defaults (Anchored false, Size 4 x 1.2 x 2 is recall) and that raycast-based tools ignore decoration built with `decor = true`.

Related: [[Technique - Fast building in code]], [[Reference - Map performance budgets]], Guide - Workspace organisation and naming (planned)
