---
title: Recipe - CFrame and Vector3 cookbook
type: recipe
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/CFrame.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Vector3.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/cframes.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, cframe, vector3, transforms, math, brain/luau]
---
# Recipe - CFrame and Vector3 cookbook

**Use when:** positioning, aiming, orbiting, offsetting or interpolating parts, models and cameras.

## Key facts
- A `CFrame` is a position plus a rotation. Both `CFrame` and `Vector3` are immutable; every operation returns a new value.
- Axes: `RightVector` is +X, `UpVector` is +Y, `LookVector` is **-Z** (forward is negative Z; `ZVector` points backwards).
- Build: `CFrame.new(x, y, z)`, `CFrame.new(vector3)`, `CFrame.lookAt(at, target, up?)` (`up` defaults to `Vector3.yAxis`), `CFrame.lookAlong(at, direction, up?)`, `CFrame.fromMatrix(pos, vX, vY, vZ?)`, `CFrame.fromAxisAngle(unitAxis, radians)`, `CFrame.identity`.
- `CFrame.new(pos, lookAt)` still exists but the docs say it was replaced by `CFrame.lookAt`; it becomes unstable near straight up or down.
- Angles are radians. `CFrame.Angles(rx, ry, rz)` equals `CFrame.fromEulerAnglesXYZ`: the product X * Y * Z. `CFrame.fromOrientation(rx, ry, rz)` equals `fromEulerAnglesYXZ`: Y * X * Z, the order used by `:ToOrientation()`. `CFrame.fromEulerAngles(rx, ry, rz, Enum.RotationOrder.XYZ)` takes the order explicitly.
- `a * b` composes: `b` is applied in `a`'s local space. `cf * Vector3` transforms a local point to world space. `cf + v` and `cf - v` translate in world space. Order matters: `a * b ~= b * a`.
- `cf:ToWorldSpace(local)` is `cf * local`. `cf:ToObjectSpace(world)` is `cf:Inverse() * world`. Points: `PointToWorldSpace`, `PointToObjectSpace`. Directions (rotation only): `VectorToWorldSpace`, `VectorToObjectSpace`.
- `cf:Lerp(goal, alpha)`: position linear, rotation spherical along the shortest arc.
- Read back: `cf.Position`, `cf.Rotation` (same rotation at the origin), `cf:ToOrientation()` (rx, ry, rz in YXZ order), `cf:ToEulerAnglesXYZ()`, `cf:ToAxisAngle()`, `cf:GetComponents()`, `cf:AngleBetween(other)`, `cf:FuzzyEq(other, epsilon?)`, `cf:Orthonormalize()`.
- `Vector3`: `.Magnitude`, `.Unit`, `:Dot`, `:Cross`, `:Lerp(goal, alpha)`, `:Angle(other, axis?)`, `:FuzzyEq`, `:Abs`, `:Floor`, `:Ceil`, `:Sign`, `:Min`, `:Max`; constants `Vector3.zero`, `.one`, `.xAxis`, `.yAxis`, `.zAxis`. `*` and `/` work per component with another vector or with a number.
- Move models with `model:PivotTo(cf)` and read with `model:GetPivot()` (both on `PVInstance`, so parts have them too).

## How to do it
Server Script in `ServerScriptService` (the same maths applies on the client). Assumes anchored parts `Workspace.Turret`, `Workspace.Target`, `Workspace.Moon` and a model `Workspace.Crate`.
```lua
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local turret = Workspace:WaitForChild("Turret") :: BasePart
local target = Workspace:WaitForChild("Target") :: BasePart
local moon = Workspace:WaitForChild("Moon") :: BasePart
local crate = Workspace:WaitForChild("Crate") :: Model

-- 1. Offset in local space: 5 studs in front of and 2 above the turret, same facing
local muzzle = turret.CFrame * CFrame.new(0, 2, -5)

-- 2. Offset in world space: 10 studs straight up regardless of rotation
local above = turret.CFrame + Vector3.new(0, 10, 0)

-- 3. Face a target but stay upright (yaw only): aim at a point on our own height
local function faceUpright(from: Vector3, to: Vector3): CFrame
	local flat = Vector3.new(to.X, from.Y, to.Z)
	if (flat - from).Magnitude < 1e-3 then
		return CFrame.new(from) -- target is directly above or below: keep default facing
	end
	return CFrame.lookAt(from, flat)
end

-- 4. Rotate in place around the part's own Y axis by 90 degrees
local turned = turret.CFrame * CFrame.Angles(0, math.rad(90), 0)

-- 5. Rotate around the world Y axis, keeping position
local worldTurned = CFrame.Angles(0, math.rad(90), 0) * turret.CFrame.Rotation + turret.Position

-- 6. Rotate a CFrame around an arbitrary pivot CFrame
local function rotateAround(cf: CFrame, pivot: CFrame, rotation: CFrame): CFrame
	return pivot * rotation * pivot:ToObjectSpace(cf)
end

-- 7. Remember a relative offset and re-apply it later (manual weld)
local moonOffset = turret.CFrame:ToObjectSpace(moon.CFrame)
local function snapMoonToTurret()
	moon.CFrame = turret.CFrame:ToWorldSpace(moonOffset)
end

-- 8. Orbit: angle advances with time; radius 12, height 4, always looking at the centre
local ORBIT_SPEED = math.rad(45) -- radians per second
local angle = 0
local function orbitStep(dt: number)
	angle = (angle + ORBIT_SPEED * dt) % math.tau
	local centre = target.Position
	local position = centre + Vector3.new(math.cos(angle) * 12, 4, math.sin(angle) * 12)
	moon.CFrame = CFrame.lookAt(position, centre)
end

-- 9. Smooth, frame-rate independent turn toward the target
local TURN_SPEED = 8 -- starting value; higher is snappier
local function aimStep(dt: number)
	local goal = faceUpright(turret.Position, target.Position)
	turret.CFrame = turret.CFrame:Lerp(goal, 1 - math.exp(-TURN_SPEED * dt))
end

-- 10. Is the target inside a 60 degree cone in front of the turret, within 50 studs?
local function canSee(): boolean
	local toTarget = target.Position - turret.Position
	local distance = toTarget.Magnitude
	if distance > 50 or distance < 1e-3 then
		return distance < 1e-3
	end
	return turret.CFrame.LookVector:Dot(toTarget / distance) >= math.cos(math.rad(30))
end

-- 11. Move a whole model so its pivot sits 3 studs above the target, keeping its rotation
crate:PivotTo(crate:GetPivot().Rotation + target.Position + Vector3.new(0, 3, 0))

-- 12. Yaw angle only, in degrees
local _, yaw = turret.CFrame:ToOrientation()
print(math.deg(yaw), muzzle.Position, above.Position, turned.LookVector, worldTurned.Position)
print(rotateAround(moon.CFrame, turret.CFrame, CFrame.Angles(0, math.pi, 0)).Position)

snapMoonToTurret()
RunService.Heartbeat:Connect(function(dt)
	orbitStep(dt)
	aimStep(dt)
	if canSee() then
		turret.Color = Color3.new(1, 0, 0)
	else
		turret.Color = Color3.new(1, 1, 1)
	end
end)
```

## Pitfalls
- `Vector3.zero.Unit` is NaN. Check `Magnitude > 0` before normalising, as `canSee` does.
- `CFrame.lookAt(p, p)` and looking exactly along the up vector produce a degenerate or flipped frame. Guard or pass a different `up`.
- Degrees in `CFrame.Angles` is the classic bug: `CFrame.Angles(0, 90, 0)` is 90 radians.
- `part.Position = v` and `part.CFrame = cf` on an unanchored part teleport it and fight physics every frame. Animate anchored parts, or use constraints/forces for physical ones.
- Setting CFrame on the server every Heartbeat replicates every change. For cosmetic motion (orbiting pickups, spinning coins) do it on each client instead.
- Accumulating `cf = cf * smallRotation` for minutes drifts off orthonormal. Rebuild from an angle (as `orbitStep` does) or call `:Orthonormalize()` occasionally.
- `cf:Lerp` takes the shortest arc; a 190 degree turn goes the other way round. Drive large turns by angle.

## Verify in Studio
Not run in Studio or anywhere else: CFrame and Vector3 do not exist in the standalone Luau CLI, so only syntax was checked. On first use verify recipe 6 (pivot rotation) and recipe 5 visually, and confirm the turret's -Z face is its front.

Related: [[Reference - Luau math Random and vector]], [[TweenService and easing - reference]], [[Checklist - Luau performance idioms]]
