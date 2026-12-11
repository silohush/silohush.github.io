---
title: Reference - Spatial queries and collision groups
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/OverlapParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastResult.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/raycasting.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/collisions.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PhysicsService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml]
tags: [raycast, overlap, hitbox, collision-groups, brain/gameplay]
---
# Reference - Spatial queries and collision groups

**Use when:** you need to know what a ray, a swept shape or a volume touches: weapons, ground checks, line of sight, area damage, placement.

## Key facts
All queries are methods of `WorldRoot`, so call them on `workspace`.

| Call | Shape | Returns | Limits |
|---|---|---|---|
| `Raycast(origin, direction, params)` | line | `RaycastResult?` | direction length up to 15,000 studs |
| `Spherecast(position, radius, direction, params)` | swept sphere | `RaycastResult?` | distance up to 1,024 studs |
| `Blockcast(cframe, size, direction, params)` | swept box | `RaycastResult?` | distance up to 1,024 studs, size up to 512 studs |
| `Shapecast(part, direction, params, cframeOverride?, sizeOverride?)` | swept part shape | `RaycastResult?` | distance up to 1,024 studs |
| `GetPartBoundsInBox(cframe, size, overlapParams)` | box against part **bounding boxes** | array of parts | cheap, approximate |
| `GetPartBoundsInRadius(position, radius, overlapParams)` | sphere against bounding boxes | array of parts | cheap, approximate |
| `GetPartsInPart(part, overlapParams)` | exact part geometry | array of parts | slower, exact |

- `direction` carries the length: `direction = unit * distance`. The result is `nil` on a miss.
- `RaycastResult` fields: `Instance`, `Position`, `Normal`, `Distance`, `Material`.
- Swept shapes do not report parts they already intersect at the start. Add an overlap query at the start position if that matters.
- **Filtering:** `RaycastParams` and `OverlapParams` both have `ExcludeInstances` and `IncludeInstances` (arrays; descendants are covered). Exclusions win over inclusions. `IncludeInstances = nil` includes everything; `{}` includes nothing. These supersede `FilterDescendantsInstances` plus `FilterType`; use the new pair for new work.
- Other `RaycastParams` fields: `IgnoreWater`, `CollisionGroup`, `RespectCanCollide`, `Margin` (0 or more; a non-zero margin turns `Raycast` into a sphere cast of that radius), `SizeGradient` (-1 or more; tapers a swept shape), `BruteForceAllSlow` (debug only).
- Other `OverlapParams` fields: `MaxParts` (0 = no limit), `CollisionGroup`, `RespectCanCollide`, `Tolerance` (0 to 0.05), `BruteForceAllSlow`.
- `BasePart.CanQuery` decides whether queries can see a part; it only has an effect when `CanCollide` is false. `CanTouch` controls `Touched` events separately.
- **Collision groups** now live on `WorldRoot`; `PhysicsService` is deprecated. `workspace:RegisterCollisionGroup(name)`, `workspace:CollisionGroupSetCollidable(a, b, bool)`, `workspace:CollisionGroupsAreCollidable(a, b)`, `workspace:IsCollisionGroupRegistered(name)`, `workspace:GetMaxCollisionGroups()` (32, including `Default`). Assign with the string property `BasePart.CollisionGroup`. Register and configure groups on the server.

## How to do it

```lua
-- Ground check under a character, ignoring the character itself
local function groundBelow(character: Model, maxDrop: number): RaycastResult?
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return nil
	end
	local params = RaycastParams.new()
	params.ExcludeInstances = { character }
	params.IgnoreWater = true
	return workspace:Raycast(root.Position, Vector3.new(0, -maxDrop, 0), params)
end

-- Unique living humanoids inside a sphere (area damage); bounding-box test, so confirm distance
local function humanoidsInRadius(center: Vector3, radius: number, ignore: { Instance }): { Humanoid }
	local params = OverlapParams.new()
	params.ExcludeInstances = ignore
	local found, seen = {}, {}
	for _, part in workspace:GetPartBoundsInRadius(center, radius, params) do
		local model = part:FindFirstAncestorOfClass("Model")
		local humanoid = model and model:FindFirstChildOfClass("Humanoid")
		if humanoid and not seen[humanoid] and humanoid.Health > 0 then
			seen[humanoid] = true
			table.insert(found, humanoid)
		end
	end
	return found
end

-- Server, once at startup: players do not collide with each other
workspace:RegisterCollisionGroup("Players")
workspace:CollisionGroupSetCollidable("Players", "Players", false)

local function setGroup(character: Model, group: string)
	for _, item in character:GetDescendants() do
		if item:IsA("BasePart") then
			item.CollisionGroup = group
		end
	end
end
```

## Pitfalls
- Passing a unit vector as `direction` gives a 1-stud ray. Multiply by the distance.
- A ray that starts inside a part does not hit that part's inner faces (recall, unchecked); start outside or exclude it.
- `GetPartBoundsInBox` and `GetPartBoundsInRadius` test bounding boxes, so a rotated or hollow part can match without real contact. Follow with a distance check or `GetPartsInPart` when precision matters.
- A character has many parts: de-duplicate by Humanoid or Model before applying damage.
- Building a new params object per call is fine; mutating a shared one between unrelated callers is a source of wrong filters.
- Using `PhysicsService:CreateCollisionGroup` or `CollisionGroupId` from old tutorials: both are replaced by the `WorldRoot` methods and the `CollisionGroup` string.
- Accessories and tools added after spawn keep the `Default` group; set the group on `DescendantAdded` too.

## Verify in Studio
Not run in Studio. Confirm the 15,000 and 1,024 stud limits by casting just under and over them (the docs say an over-limit shape cast throws), and that an exclusion beats an inclusion for the same instance.

Related: [[Pattern - Melee hitbox server validated]], [[Pattern - Projectile with server authority]], Reference - Network ownership (planned)
