---
title: Pattern - Footsteps by floor material
type: pattern
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/Material.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, footsteps, pattern, humanoid, client, brain/audio]
---
# Pattern - Footsteps by floor material

**Use when:** characters should make surface-specific step sounds, for the local player and for other characters, without server cost.

## Key facts
- `Humanoid.FloorMaterial` is read-only and not replicated: each client computes it. It is `Enum.Material.Air` when the humanoid is not standing on anything, works on parts and terrain, and cannot detect swimming (use `Humanoid:GetState()`).
- For characters the client does not simulate, `FloorMaterial` may stay `Air` (recall), so the code falls back to a short downward raycast and reads `RaycastResult.Material`.
- Two ways to time a step:
  - Distance travelled: accumulate horizontal movement of the root part and step every stride. Works with any animation, including the default ones. Starting value: stride = clamp(speed x 0.3, 2.5, 6) studs, about 3.3 steps per second at 16 studs per second.
  - Animation markers: `AnimationTrack:GetMarkerReachedSignal("Footstep")` on your own walk and run animations. Exact foot contact, but only for animations you authored with markers ([[AnimationTrack and Animator - reference]]).
- Variation rules: 4 to 6 variants per surface, never the same twice in a row, `PlaybackSpeed` 0.92 to 1.08, volume jitter 15 percent, volume scaled by speed, left foot and right foot offset by 2 percent in pitch.
- Surface groups keep the asset count down: 8 surfaces cover the 40-odd materials.

## Code
LocalScript in StarterPlayerScripts. Uses [[Pattern - Sound manager module]] with definitions named `Step_Grass`, `Step_Stone` and so on (category "SFX", `minDistance` 6, `maxDistance` 60, `cooldown` 0.12).
```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local SoundManager = require(ReplicatedStorage:WaitForChild("SoundManager"))

local M = Enum.Material
local SURFACE: { [Enum.Material]: string } = {
	[M.Grass] = "Grass", [M.LeafyGrass] = "Grass",
	[M.Sand] = "Sand", [M.Salt] = "Sand",
	[M.Snow] = "Snow", [M.Glacier] = "Snow", [M.Ice] = "Snow",
	[M.Mud] = "Dirt", [M.Ground] = "Dirt",
	[M.Wood] = "Wood", [M.WoodPlanks] = "Wood",
	[M.Metal] = "Metal", [M.DiamondPlate] = "Metal", [M.CorrodedMetal] = "Metal", [M.Foil] = "Metal",
	[M.Fabric] = "Carpet", [M.Carpet] = "Carpet",
	[M.Water] = "Water",
}
local DEFAULT_SURFACE = "Stone" -- concrete, brick, slate, rock, plastic and the rest
local HEAR_RANGE = 80

type Walker = { root: BasePart, humanoid: Humanoid, lastPos: Vector3, travelled: number, left: boolean }
local walkers: { [Model]: Walker } = {}
local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude

local function floorOf(character: Model, walker: Walker): Enum.Material?
	local material = walker.humanoid.FloorMaterial
	if material ~= M.Air then
		return material
	end
	if character == Players.LocalPlayer.Character then
		return nil -- trust the local simulation: Air means airborne
	end
	rayParams.FilterDescendantsInstances = { character }
	local reach = walker.humanoid.HipHeight + walker.root.Size.Y / 2 + 0.6
	local hit = Workspace:Raycast(walker.root.Position, Vector3.new(0, -reach, 0), rayParams)
	return if hit then hit.Material else nil
end

local function track(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not (humanoid and humanoid:IsA("Humanoid") and root and root:IsA("BasePart")) then
		return
	end
	walkers[character] = { root = root, humanoid = humanoid, lastPos = root.Position, travelled = 0, left = true }
	character.Destroying:Once(function()
		walkers[character] = nil
	end)
end

local function onPlayer(player: Player)
	if player.Character then
		task.spawn(track, player.Character)
	end
	player.CharacterAdded:Connect(track)
	player.CharacterRemoving:Connect(function(character)
		walkers[character] = nil
	end)
end
for _, player in Players:GetPlayers() do
	onPlayer(player)
end
Players.PlayerAdded:Connect(onPlayer)

RunService.Heartbeat:Connect(function()
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local listener = camera.CFrame.Position
	for character, walker in walkers do
		local pos = walker.root.Position
		local move = (pos - walker.lastPos) * Vector3.new(1, 0, 1)
		walker.lastPos = pos
		local distance = move.Magnitude
		if distance > 10 or (pos - listener).Magnitude > HEAR_RANGE then
			walker.travelled = 0 -- teleport, respawn or out of earshot
			continue
		end
		local velocity = walker.root.AssemblyLinearVelocity
		local speed = (velocity * Vector3.new(1, 0, 1)).Magnitude
		if speed < 2 or math.abs(velocity.Y) > 4 then
			continue
		end
		walker.travelled += distance
		local stride = math.clamp(speed * 0.3, 2.5, 6)
		if walker.travelled < stride then
			continue
		end
		walker.travelled -= stride
		local material = floorOf(character, walker)
		if not material then
			continue
		end
		local surface = SURFACE[material] or DEFAULT_SURFACE
		local sound = SoundManager.playAt("Step_" .. surface, pos - Vector3.new(0, 2.5, 0))
		if sound then
			sound.Volume *= math.clamp(speed / 16, 0.5, 1.2)
			sound.PlaybackSpeed *= if walker.left then 0.98 else 1.02
			walker.left = not walker.left
		end
	end
end)
```

Marker-driven variant for authored animations (same script, replaces the distance trigger for that character):
```lua
local function bindMarkers(animator: Animator, onStep: () -> ())
	local seen = setmetatable({}, { __mode = "k" })
	animator.AnimationPlayed:Connect(function(animationTrack: AnimationTrack)
		if seen[animationTrack] then
			return -- AnimationPlayed fires on every replay of the same track
		end
		seen[animationTrack] = true
		animationTrack:GetMarkerReachedSignal("Footstep"):Connect(onStep)
	end)
end
```

## Pitfalls
- The default character already plays a running loop. The built-in script puts a `Sound` named `Running` in `HumanoidRootPart` (recall, unchecked; with `SoundService.CharacterSoundsUseNewApi` enabled the instances differ). Mute or remove it or the two will stack.
- Do not play footsteps from the server: one remote per step per player is wasted traffic and arrives late.
- Blended walk and run animations fire markers from both tracks. Gate marker steps with a minimum interval (0.12 s) or by track weight.
- Stepping on the frame of landing doubles with a landing sound. Reset `travelled` when the humanoid state changes to `Landed`.
- `Material.Air` also appears for a moment on stairs and slopes. The distance accumulator keeps counting, so the next grounded frame still steps.

## Verify in Studio
Not run in Studio. Static checks only. First run: confirm step rate against the default run animation and tune the 0.3 factor, check other players' steps are audible and placed, and check the recalled name of the default running sound.

Related: [[Technique - Sound variation without more assets]], [[Recipe - Numeric synth recipes for ten effects]], [[Sound design checklist]]
