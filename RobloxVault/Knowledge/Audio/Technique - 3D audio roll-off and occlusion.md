---
title: Technique - 3D audio roll-off and occlusion
type: technique
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RollOffMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/DistanceAttenuationMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, spatial, rolloff, occlusion, doppler, brain/audio]
---
# Technique - 3D audio roll-off and occlusion

**Use when:** you set how far each kind of sound carries, how it fades, whether walls muffle it, and whether moving sources shift in pitch.

## Key facts
Roll-off (classic `Sound`, `Enum.RollOffMode`):
- `Inverse` (default): volume = min / distance beyond the min distance. Natural, but it is still audible at the max distance and cuts off there.
- `Linear`: straight line from full at min to silent at max. Predictable; good when gameplay depends on hearing range.
- `LinearSquare`: the linear curve squared; steeper near the source.
- `InverseTapered`: the lesser of `Inverse` and `LinearSquare`. Natural up close and silent at max. The best default.
- Defaults: min 10, max 10000 studs. `SoundService.RolloffScale` (default 1) steepens or flattens all curves.

Roll-off (Audio API): `AudioEmitter.DistanceAttenuationMode` has the same four presets (`Inverse`, `Linear`, `LinearSquared`, `InverseTapered`) using `DistanceAttenuationBounds` (default 4 to 10000), or `Custom` (the default) with `SetDistanceAttenuation({[distance] = volume})`, up to 400 points. `AudioListener` has its own curve; the two multiply. `SetAngleAttenuation({[0..180 degrees] = volume})` makes a source directional along its LookVector.

Occlusion options:
1. Audio API acoustic simulation: `SoundService.AcousticSimulationEnabled` (default false) plus `AcousticSimulationEnabled` on the emitter and the listener (default true). It adds occlusion through walls, diffraction round corners and reverberation. `BasePart.AudioCanCollide` decides whether a part takes part, in the way `CastShadow` does for light. The API dump also lists `OcclusionEnabled`, `DiffractionEnabled` and `ReverbEnabled` on the service (bool) and on emitters and listeners (`Enum.SimulationMode`: Default, Enabled, Disabled), and `Sound.AcousticSimulationEnabled`; these are not on the docs pages I read.
2. Raycast muffling for classic `Sound`: cast from the listener to the source; when blocked, cut highs with an `EqualizerSoundEffect` and lower the volume. Code below.
3. `AudioInteractionGroup`: an emitter is heard only by listeners with the same group string. This is routing (team radio, separate worlds), not physical occlusion.

Doppler: classic 3D `Sound`s only. `SoundService.DopplerScale` (default 1; 0 disables) and `DistanceFactor` (3.33 studs per metre). The docs state these do not affect the Audio API.

## Values
Starting values in studs, for a third-person camera 10 to 20 studs behind the character. First-person games can use about two thirds of the max.

| Sound class | Min | Max | Mode |
|---|---|---|---|
| Footsteps, cloth | 6 | 60 | InverseTapered |
| Pickups, small interactions | 5 | 40 | InverseTapered |
| Melee hits | 8 | 120 | InverseTapered |
| Speech barks, creature idles | 10 | 100 | InverseTapered |
| Creature roar, alarm | 20 | 300 | InverseTapered |
| Gunshots | 20 | 500 | Inverse, max as the cut |
| Explosions | 30 | 800 | Inverse |
| Campfire, torch | 6 | 50 | InverseTapered |
| Waterfall, large machine | 20 | 180 | InverseTapered |
| Gameplay beacon (must be exact) | 5 | set by design | Linear |

Rule: min distance is the size of the thing (a sound cannot get louder once you are inside it); max distance is how far it matters to gameplay, not how far it would really carry.

## Code
LocalScript in StarterPlayerScripts. Muffles classic 3D sounds tagged `Occludable` when geometry blocks the line to the camera.
```lua
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local CHECK_INTERVAL = 0.2
local MAX_RANGE = 150
local FADE = TweenInfo.new(0.25, Enum.EasingStyle.Sine)

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local state: { [Sound]: { eq: EqualizerSoundEffect, baseVolume: number, blocked: boolean } } = {}

local function sourcePosition(sound: Sound): Vector3?
	local parent = sound.Parent
	if parent and parent:IsA("Attachment") then
		return parent.WorldPosition
	elseif parent and parent:IsA("BasePart") then
		return parent.Position
	end
	return nil
end

local function setup(sound: Sound)
	local eq = Instance.new("EqualizerSoundEffect")
	eq.LowGain = 0
	eq.MidGain = 0
	eq.HighGain = 0
	eq.Parent = sound
	state[sound] = { eq = eq, baseVolume = sound.Volume, blocked = false }
end

task.spawn(function()
	while true do
		task.wait(CHECK_INTERVAL)
		local camera = Workspace.CurrentCamera
		if not camera then
			continue
		end
		local origin = camera.CFrame.Position
		local character = Players.LocalPlayer.Character
		params.FilterDescendantsInstances = if character then { character } else {}
		for _, item in CollectionService:GetTagged("Occludable") do
			if not item:IsA("Sound") then
				continue
			end
			local sound: Sound = item
			local position = sourcePosition(sound)
			if not position or not sound.IsPlaying or (position - origin).Magnitude > MAX_RANGE then
				continue
			end
			if not state[sound] then
				setup(sound)
			end
			local entry = state[sound]
			local toSource = position - origin
			local hit = Workspace:Raycast(origin, toSource * 0.98, params)
			local blocked = hit ~= nil and not sound:IsDescendantOf(hit.Instance)
			if blocked ~= entry.blocked then
				entry.blocked = blocked
				TweenService:Create(entry.eq, FADE, { HighGain = if blocked then -24 else 0, MidGain = if blocked then -6 else 0 }):Play()
				TweenService:Create(sound, FADE, { Volume = entry.baseVolume * (if blocked then 0.6 else 1) }):Play()
			end
		end
	end
end)

CollectionService:GetInstanceRemovedSignal("Occludable"):Connect(function(item)
	state[item :: Sound] = nil
end)
```

## Pitfalls
- A single ray flips abruptly at corners. The 0.25 s tween hides it; for important sounds cast three rays (centre and two offsets) and use the blocked fraction.
- Transparent or non-colliding parts still block rays. Put glass, foliage and triggers in the exclude list or a collision group.
- An effect per sound costs CPU. Tag only sounds that matter (enemies, objectives), not every torch.
- The muffle stores the base volume once. If other code changes `Volume` later, update `baseVolume` too.
- `Inverse` with the default max of 10000 means every looping emitter on the map is technically audible and costs a voice. Always set a max.
- Volumetric emission (a `Sound` in a block part with `VolumetricAudio` enabled) measures distance from the part's surface, so the same numbers reach further than on an attachment.

## Verify in Studio
Not run in Studio. Static checks only. First run: walk each sound class to its max distance and confirm it fades instead of cutting, and compare the raycast muffle with the engine's acoustic simulation on the same wall.

Related: [[Reference - Sound instance]], [[Reference - Modular Audio API]], [[Reference - SoundService]], [[Recipe - Ambience beds and zones]]
