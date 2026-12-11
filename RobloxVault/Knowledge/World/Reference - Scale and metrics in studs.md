---
title: Reference - Scale and metrics in studs
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/physics/units.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/characters/pathfinding.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/tutorials/curriculums/environmental-art/greybox-your-environment.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Camera.yaml]
tags: [scale, metrics, jump, character, level-design, brain/world]
---
# Reference - Scale and metrics in studs

**Use when:** sizing doors, corridors, gaps, stairs, ramps and ceilings before any map generator or blockout runs.

## Key facts
Engine defaults (docs):
- 1 stud = 28 cm. `Workspace.Gravity` = 196.2 studs/s².
- `StarterPlayer.CharacterWalkSpeed` = 16 studs/s. Climbing speed = 70% of WalkSpeed (11.2).
- `CharacterUseJumpPower` defaults to true; `CharacterJumpPower` = 50 (range 0 to 1000). `CharacterJumpHeight` = 7.2 studs, used only when UseJumpPower is false.
- `CharacterMaxSlopeAngle` = 89° (range 0 to 89): by default a character walks up almost any slope.
- `Players.RespawnTime` = 5 s. `Camera.FieldOfView` = 70°.
- Pathfinding agent defaults: `AgentRadius` 2, `AgentHeight` 5. Treat the character as a 4 wide by 5 tall box.
- Marketplace bodies may be 1 to 8 studs wide, 4 to 10 tall, 0.5 to 4 deep. Avatar Settings can force a custom height and a single collider for consistency.
- Classic blocky avatar: about 4 wide (with arms), 5 to 5.5 tall, 1 deep; HumanoidRootPart 2 x 2 x 1 (recall).
- `StarterPlayer.CameraMaxZoomDistance` engine default 400 studs, `CameraMinZoomDistance` 0.5 (API dump). Studio templates may set a smaller maximum such as 128 (recall); read the place.
- `StarterPlayer.DevCameraOcclusionMode` default `Zoom`: the camera jumps toward the character when geometry is behind it. `Invisicam` fades the geometry instead.

## Values
Derived jump numbers (ballistic, no air control loss):

| Setting | Take-off v0 | Apex | Air time flat | Flat travel at 16 |
|---|---|---|---|---|
| JumpPower 50 | 50 | 6.37 | 0.51 s | 8.15 studs |
| JumpHeight 7.2 | 53.15 | 7.2 | 0.54 s | 8.67 studs |

Formulas: `apex = v0^2 / (2g)`; `v0 = sqrt(2 * g * JumpHeight)`; landing `dy` studs above (+) or below (-) take-off: `t = (v0 + sqrt(v0^2 - 2*g*dy)) / g`; `travel = WalkSpeed * t`. With JumpPower 50: landing 4 lower gives 9.3 studs, 10 lower 10.6, 4 higher 6.6, 6 higher 5.1.

```lua
-- ModuleScript in ReplicatedStorage: jump envelope from live settings
local Workspace = game:GetService("Workspace")
local StarterPlayer = game:GetService("StarterPlayer")
local Metrics = {}
function Metrics.jump(dy: number?): (number, number)  -- returns travel studs, apex studs
	local g = Workspace.Gravity
	local v0 = if StarterPlayer.CharacterUseJumpPower
		then StarterPlayer.CharacterJumpPower
		else math.sqrt(2 * g * StarterPlayer.CharacterJumpHeight)
	local disc = v0 * v0 - 2 * g * (dy or 0)
	if disc < 0 then return 0, v0 * v0 / (2 * g) end  -- ledge is above the apex
	local t = (v0 + math.sqrt(disc)) / g
	return StarterPlayer.CharacterWalkSpeed * t, v0 * v0 / (2 * g)
end
return Metrics
```

Design sizes (starting value, all of them):
- Door: 6 wide x 8 tall minimum, 8 x 10 comfortable. Corridor: 8 single file, 10 to 12 two-way. The official greybox sample keeps doorways and halls at least 10 wide and walls at least 10 tall.
- Ceiling: 12 indoors, 16 in combat rooms, so the third-person camera does not zoom in.
- Stairs: rise 1, run 2 (26.6°). Ramps: 30° comfortable, 45° steep. Set `CharacterMaxSlopeAngle` to 50 to 60 if cliffs must stop players.
- Unjumpable wall: 10 or more. Jumpable ledge: 4 or less. Low cover 3 to 4; full cover 6.5 or more.
- Lane for a crowd: 4 studs of width per expected side-by-side player, plus 2 each side.

## Pitfalls
- New Studio templates may ship with UseJumpPower false and JumpHeight 7.2 (recall); read the place's StarterPlayer before trusting either row.
- The greybox tutorial calls the default jump "5 studs"; the property reference gives 6.37 (power) or 7.2 (height). Use the reference, keep walls at 10.
- Players can stand with only part of a foot on an edge, so real clearable gaps exceed centre travel by roughly 1 to 2 studs (recall). Never design a required gap above 90% of computed travel without a Studio test.
- Avatars vary in size unless Avatar Settings fix scale; a 10-stud-tall body will not fit an 8-stud door.

## Verify in Studio
Nothing here was run. Measure with a default R15 avatar: flat gap cleared, highest ledge reached, step height walked without jumping, camera behaviour under a 12-stud ceiling.

Related: [[Recipe - Obby design numbers]], [[Guide - Level design principles for Roblox maps]], [[World building basics]], Recipe - Vertical design towers cliffs and hubs (planned)
