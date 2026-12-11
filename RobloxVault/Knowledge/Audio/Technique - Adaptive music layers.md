---
title: Technique - Adaptive music layers
type: technique
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, music, adaptive, stems, sync, brain/audio]
---
# Technique - Adaptive music layers

**Use when:** music should react to gameplay intensity (explore, danger, combat) by adding and removing stems of one piece without restarting it.

## Key facts
- Vertical layering: every stem is the same piece, same tempo, same length to the sample, exported from the same session. All stems play all the time; only their volumes change.
- Start: wait until every stem `IsLoaded`, then call `Play()` on all of them in one loop with no yield in between, so they start in the same frame.
- `Sound.TimePosition` is readable and writable in seconds and is the only sync handle on `Sound`. Seeking an audible stem can click, so correct drift on silent stems freely and on audible stems only past a tolerance.
- Sample-accurate start exists only in the Audio API: `AudioPlayer:Play(atTime)` schedules against `SoundService:GetMixerTime()`. Use it when the stems are rhythmic and a few milliseconds of offset would flam.
- `DidLoop` on `Sound` and `Looped` on `AudioPlayer` fire at each wrap; a loop boundary is the cheapest moment to resync.
- Starting values: fade 0.8 s, layer width 0.15 of the intensity range, tolerance 30 ms, drift check every 2 s, intensity smoothed so it cannot change faster than once per bar.

## Code
ModuleScript `ReplicatedStorage/AdaptiveMusic`, client only.
```lua
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

-- `from` is the intensity (0 to 1) at which the stem begins to fade in.
local STEMS = {
	{ name = "Pads", id = "rbxassetid://0", from = 0 },
	{ name = "Drums", id = "rbxassetid://0", from = 0.35 },
	{ name = "Lead", id = "rbxassetid://0", from = 0.7 },
}
local LAYER_VOLUME = 0.5
local WIDTH = 0.15
local FADE = 0.8
local TOLERANCE = 0.03

local layers: { Sound } = {}
local running = false

local function wrappedDrift(a: number, b: number, length: number): number
	local d = a - b
	if d > length / 2 then
		d -= length
	elseif d < -length / 2 then
		d += length
	end
	return d
end

local AdaptiveMusic = {}

function AdaptiveMusic.setIntensity(intensity: number)
	local info = TweenInfo.new(FADE, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for i, stem in STEMS do
		local amount = if stem.from <= 0 then 1 else math.clamp((intensity - stem.from) / WIDTH, 0, 1)
		TweenService:Create(layers[i], info, { Volume = amount * LAYER_VOLUME }):Play()
	end
end

-- Yields until all stems are loaded.
function AdaptiveMusic.start(group: SoundGroup?)
	for i, stem in STEMS do
		local sound = Instance.new("Sound")
		sound.Name = stem.name
		sound.SoundId = stem.id
		sound.Looped = true
		sound.Volume = 0
		sound.SoundGroup = group
		sound.Parent = SoundService
		layers[i] = sound
	end
	for _, sound in layers do
		if not sound.IsLoaded then
			sound.Loaded:Wait()
		end
	end
	local length = layers[1].TimeLength
	for _, sound in layers do
		if math.abs(sound.TimeLength - length) > 0.01 then
			warn("AdaptiveMusic: stem lengths differ", sound.Name, sound.TimeLength, length)
		end
	end
	for _, sound in layers do -- no yields inside this loop
		sound.TimePosition = 0
		sound:Play()
	end
	running = true
	AdaptiveMusic.setIntensity(0)

	task.spawn(function()
		local master = layers[1]
		while running do
			task.wait(2)
			for i = 2, #layers do
				local layer = layers[i]
				local drift = wrappedDrift(layer.TimePosition, master.TimePosition, length)
				local limit = if layer.Volume < 0.01 then 0.005 else TOLERANCE
				if math.abs(drift) > limit then
					layer.TimePosition = master.TimePosition
				end
			end
		end
	end)
end

function AdaptiveMusic.stop()
	running = false
	for _, sound in layers do
		sound:Stop()
		sound:Destroy()
	end
	table.clear(layers)
end

return AdaptiveMusic
```

Audio API variant of the start, sample accurate (LocalScript; `players` are `AudioPlayer`s already wired to an output):
```lua
local SoundService = game:GetService("SoundService")

local function startTogether(players: { AudioPlayer })
	for _, p in players do
		while not p.IsReady do
			task.wait()
		end
		p.Looping = true
		p.TimePosition = 0
	end
	local startAt = SoundService:GetMixerTime() + 0.2
	for _, p in players do
		p:Play(startAt)
	end
end
```

## Pitfalls
- Stems of different lengths drift apart at every loop. Check lengths at start; fix the export, not the code.
- Each stem is a full-length decoded track. Three to four stems is a sensible ceiling on phones; keep stems mono or short (16 to 32 bars).
- Driving intensity straight from a noisy value (enemy count each frame) makes the music pump. Smooth it and add hysteresis: rise fast, fall after 5 to 10 s of calm.
- Compressed files can carry encoder padding, so two stems may be offset even when started together. Export all stems with the same encoder settings and check them with a click track.
- Horizontal changes (moving to a different section) need a bar clock: compute `barLength = 60 / bpm * beatsPerBar` and switch on the next multiple of it.

## Verify in Studio
Not run in Studio. Static checks only. First run: play a click-track stem pair, listen for flam at start and after ten minutes, and log the drift values to see how often correction happens.

Related: [[Pattern - Music system]], [[Guide - Authoring seamless loops]], [[Reference - Modular Audio API]]
