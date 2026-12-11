---
title: Reference - Sound instance
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/RollOffMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/objects.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, sound, reference, rolloff, brain/audio]
---
# Reference - Sound instance

**Use when:** you create, place or script a classic `Sound` and need the exact property, event and parenting rules.

## Key facts
Parenting decides 2D or 3D:
- Child of a `BasePart` or `Attachment`: 3D. Volume and pan follow the listener distance and direction; Doppler applies.
- Anywhere else (the docs name `SoundService` and `Workspace`): global 2D, same level everywhere.
- Block, ball and cylinder parts emit from their whole volume only when `SoundService.VolumetricAudio` is Enabled. Attachments, `MeshPart`, `WedgePart`, `CornerWedgePart` and `TrussPart` are always point sources. For a clean point source use an `Attachment`.

Properties:
- `SoundId` (ContentId) or `AudioContent` (Content): the asset.
- `Volume`: 0 to 10, default 0.5. Linear multiplier, then multiplied by the `SoundGroup` chain.
- `PlaybackSpeed`: speed and pitch together. 2 is one octave up and half the length, 0.5 is one octave down. Default 1. `Pitch` is the deprecated name.
- `Looped`: repeat at the end. `Ended` never fires while looped.
- `TimePosition`: seconds, read and write, advances by `PlaybackSpeed` per second. A value past the end of a looped track does not wrap; wrap it yourself with `% TimeLength`.
- `TimeLength`: read-only seconds, 0 until loaded.
- `PlaybackRegionsEnabled` (default false): must be true before the next two do anything.
- `PlaybackRegion` (NumberRange, seconds): start and stop inside the file, default 0 to 60000. Min equal to Max means inactive.
- `LoopRegion` (NumberRange): loop start and end inside the playback region, clamped to it. Min equal to Max means the playback region is used.
- `RollOffMode`: `Inverse` (default; min/distance, never reaches silence before the max cut), `Linear`, `LinearSquare`, `InverseTapered` (the lesser of Inverse and LinearSquare, so natural up close and silent at max).
- `RollOffMinDistance`: studs where attenuation begins (default 10). `RollOffMaxDistance`: studs where it is inaudible (default 10000). `EmitterSize`, `MinDistance`, `MaxDistance` are deprecated names.
- `PlayOnRemove`: plays when the sound or an ancestor is parented to nil or destroyed. `Played` does not fire for this.
- `SoundGroup`: the mixer group. Assign the property; parenting under the group does nothing.
- `Playing`: writable; setting false keeps `TimePosition`.
- `AcousticSimulationEnabled` (default true): listed in the API dump, not yet on the docs page; see [[Technique - 3D audio roll-off and occlusion]].
- Read-only: `IsLoaded`, `IsPlaying`, `IsPaused` (true when paused, stopped or never played), `PlaybackLoudness` (0 to 1000, instantaneous amplitude, client only in practice).

Methods: `Play()` starts from the last scripted `TimePosition` or 0. `Stop()` resets `TimePosition` to 0. `Pause()` and `Resume()` keep it.

Events: `Loaded(soundId)`, `Played`, `Paused`, `Resumed`, `Stopped` (only from `Stop()`), `Ended(soundId)` (natural end only; not for looped sounds, not on `Stop()`), `DidLoop(soundId, numOfTimesLooped)` (counter resets after `Stop()`).

## Code
LocalScript, any client container.
```lua
local SoundService = game:GetService("SoundService")

-- 2D one-shot that cleans itself up
local function playOnce(assetId: string, volume: number?)
	local sound = Instance.new("Sound")
	sound.SoundId = assetId
	sound.Volume = volume or 0.5
	sound.Parent = SoundService
	sound.Ended:Once(function()
		sound:Destroy()
	end)
	sound:Play()
	return sound
end

-- 3D looping emitter on an attachment, with an intro that plays once
local function loopAt(attachment: Attachment, assetId: string, loopStart: number, loopEnd: number)
	local sound = Instance.new("Sound")
	sound.SoundId = assetId
	sound.Looped = true
	sound.PlaybackRegionsEnabled = true
	sound.LoopRegion = NumberRange.new(loopStart, loopEnd)
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 8
	sound.RollOffMaxDistance = 80
	sound.Parent = attachment
	if not sound.IsLoaded then
		sound.Loaded:Wait()
	end
	sound:Play()
	return sound
end
```

## Pitfalls
- `Loaded` fires once. Check `IsLoaded` first or the wait never returns.
- `Ended:Wait()` hangs for ever on a looped sound or one you `Stop()`. Use `Stopped` as well, or a timeout.
- The docs tag `PlaybackSpeed`, `TimePosition` and `Playing` as not replicated, while the `Playing` text says it always replicates. Do per-play pitch and seek on the client and never assume a server-side change reaches clients.
- `Inverse` with a low max distance cuts off audibly at the edge. Use `InverseTapered` or `Linear` when the max is under about 200 studs.
- Volume above 2 on an already loud file clips the mix.
- A new Roblox project is steered towards `AudioPlayer`; see [[Guide - Sound versus the Audio API]].

## Verify in Studio
Not run in Studio. Check on first use: whether a `Sound` in `ReplicatedStorage` plays (recall: it does not), and that the intro plus `LoopRegion` loop has no gap.

Related: [[Reference - SoundService]], [[Reference - SoundGroup and classic SoundEffects]], [[Technique - 3D audio roll-off and occlusion]], [[Sound design checklist]]
