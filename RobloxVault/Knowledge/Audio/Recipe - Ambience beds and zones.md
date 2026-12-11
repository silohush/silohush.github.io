---
title: Recipe - Ambience beds and zones
type: recipe
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/objects.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, ambience, zones, recipe, loops, brain/audio]
---
# Recipe - Ambience beds and zones

**Use when:** a map needs background atmosphere that changes by area, plus point sources such as waterfalls and fires, and wind that grows with height.

## Key facts
An ambience has three parts:
1. Bed: a 2D seamless loop per zone, 20 to 60 s long, no recognisable events in it, volume 0.3 to 0.5. Only one bed is audible at a time, crossfaded over 2 to 3 s.
2. One-shots: short 3D events (bird, drip, creak) fired every 4 to 12 s at a random point 25 to 60 studs from the listener. They hide the loop length and give direction.
3. Emitters: looping 3D `Sound`s on the things that make noise. A `Sound` in a block, ball or cylinder part emits from the whole part when `SoundService.VolumetricAudio` is Enabled (good for a river or a long waterfall); in an `Attachment` it is a point (good for a campfire).

API facts used: `Sound.Looped`, `TimePosition` (seek before `Play()` to start mid-file), `RollOffMode`, `RollOffMinDistance`, `RollOffMaxDistance`, `Loaded` and `IsLoaded`. Zones are plain parts tested with box maths, no physics queries.

Starting values:

| Emitter | Roll-off | Min | Max | Volume |
|---|---|---|---|---|
| Campfire, torch | InverseTapered | 6 | 50 | 0.5 |
| Waterfall | InverseTapered | 20 | 180 | 0.7 |
| River segment (volumetric part) | Linear | 10 | 90 | 0.4 |
| Machine hum | InverseTapered | 8 | 70 | 0.4 |

Wind by height: volume = 0.1 + 0.5 x t and `PlaybackSpeed` = 0.9 + 0.3 x t, with t = clamp((y - 50) / 250, 0, 1), so wind is faint on the ground and full 300 studs up.

## Code
LocalScript in StarterPlayerScripts. Zone parts are tagged `AmbienceZone`, are non-colliding and invisible, and carry a string attribute `Bed`. Looping emitter sounds placed in Studio are tagged `LoopEmitter`. One-shot names are [[Pattern - Sound manager module]] definitions.
```lua
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local SoundManager = require(ReplicatedStorage:WaitForChild("SoundManager"))

local BEDS = {
	Default = { id = "rbxassetid://0", volume = 0.35, oneShots = { "Bird", "Branch" } },
	Cave = { id = "rbxassetid://0", volume = 0.4, oneShots = { "Drip", "RockFall" } },
	Village = { id = "rbxassetid://0", volume = 0.3, oneShots = { "DogBark", "Hammer" } },
}
local WIND_ID = "rbxassetid://0"
local FADE = 2.5
local SWITCH_DELAY = 0.5 -- seconds inside a new zone before the bed changes

local rng = Random.new()
local group = SoundService:FindFirstChild("Ambience", true)

local function loop(id: string): Sound
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Looped = true
	sound.Volume = 0
	sound.SoundGroup = if group and group:IsA("SoundGroup") then group else nil
	sound.Parent = SoundService
	return sound
end

local beds: { [string]: Sound } = {}
for name, bed in BEDS do
	beds[name] = loop(bed.id)
end
local wind = loop(WIND_ID)
wind:Play()

local function fadeTo(sound: Sound, volume: number)
	TweenService:Create(sound, TweenInfo.new(FADE, Enum.EasingStyle.Sine), { Volume = volume }):Play()
end

local function zoneAt(point: Vector3): string
	local best, bestVolume = "Default", math.huge
	for _, part in CollectionService:GetTagged("AmbienceZone") do
		if not part:IsA("BasePart") then
			continue
		end
		local p = part.CFrame:PointToObjectSpace(point)
		local half = part.Size / 2
		if math.abs(p.X) <= half.X and math.abs(p.Y) <= half.Y and math.abs(p.Z) <= half.Z then
			local volume = part.Size.X * part.Size.Y * part.Size.Z
			local bed = part:GetAttribute("Bed")
			if volume < bestVolume and type(bed) == "string" and BEDS[bed] then
				best, bestVolume = bed, volume -- the smallest containing zone wins
			end
		end
	end
	return best
end

local current: string? = nil
local candidate: string? = nil
local candidateSince = 0

local function setBed(name: string)
	if current then
		fadeTo(beds[current], 0)
	end
	current = name
	local sound = beds[name]
	if not sound.IsPlaying then
		sound:Play()
	end
	fadeTo(sound, BEDS[name].volume)
end

-- Start placed emitters at a random offset so identical loops do not phase.
local function startEmitter(item: Instance)
	if not item:IsA("Sound") then
		return
	end
	local sound: Sound = item
	task.spawn(function()
		if not sound.IsLoaded then
			sound.Loaded:Wait()
		end
		sound.Looped = true
		sound.TimePosition = rng:NextNumber(0, sound.TimeLength)
		sound:Play()
	end)
end
for _, item in CollectionService:GetTagged("LoopEmitter") do
	startEmitter(item)
end
CollectionService:GetInstanceAddedSignal("LoopEmitter"):Connect(startEmitter)

-- Zone and wind update, four times a second.
task.spawn(function()
	while true do
		local camera = Workspace.CurrentCamera
		if camera then
			local point = camera.CFrame.Position
			local zone = zoneAt(point)
			if zone ~= candidate then
				candidate, candidateSince = zone, os.clock()
			elseif zone ~= current and os.clock() - candidateSince >= SWITCH_DELAY then
				setBed(zone)
			end
			local t = math.clamp((point.Y - 50) / 250, 0, 1)
			wind.Volume = 0.1 + 0.5 * t
			wind.PlaybackSpeed = 0.9 + 0.3 * t
		end
		task.wait(0.25)
	end
end)

-- Random one-shots around the listener.
task.spawn(function()
	while true do
		task.wait(rng:NextNumber(4, 12))
		local camera = Workspace.CurrentCamera
		local bed = current and BEDS[current]
		if camera and bed and #bed.oneShots > 0 then
			local angle = rng:NextNumber(0, math.pi * 2)
			local radius = rng:NextNumber(25, 60)
			local offset = Vector3.new(math.cos(angle) * radius, rng:NextNumber(-5, 15), math.sin(angle) * radius)
			SoundManager.playAt(bed.oneShots[rng:NextInteger(1, #bed.oneShots)], camera.CFrame.Position + offset)
		end
	end
end)
```

## Pitfalls
- With StreamingEnabled, zone parts and emitters far away are not present on the client. Keep zone parts in a small non-streamed model (model streaming mode Persistent) and let `GetInstanceAddedSignal` start emitters as they stream in.
- A bed that never stops still costs a voice at volume 0. Three or four beds is fine; for a dozen, stop a bed 3 s after its fade-out ends.
- Stopped beds restart from 0. Seek to a random `TimePosition` on restart so the player does not learn the loop.
- One-shots must match the place: no birds indoors. Tie the list to the zone, as above.
- Wind changes by camera height here. Use the character's height when the camera can fly far from it.
- The synth tool has a `wind_loop` recipe; see [[Guide - Authoring seamless loops]] for the loop method and [[Recipe - Waterfall]] for the matching VFX.

## Verify in Studio
Not run in Studio. Static checks only. First run: walk a zone border back and forth to confirm no flapping, check `VolumetricAudio` behaviour on a long river part, and confirm the bed count in memory.

Related: [[Technique - 3D audio roll-off and occlusion]], [[Reference - Loudness targets and mix levels]], [[Sound design checklist]]
