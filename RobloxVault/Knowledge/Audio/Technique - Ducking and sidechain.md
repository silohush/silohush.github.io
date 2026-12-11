---
title: Technique - Ducking and sidechain
type: technique
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/groups.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CompressorSoundEffect.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioCompressor.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Wire.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, ducking, sidechain, compressor, mixing, brain/audio]
---
# Technique - Ducking and sidechain

**Use when:** important audio (dialogue, stingers, the player's weapons) must stay clear over music or ambience without cutting the background off.

## Key facts
Three ways, from automatic to manual:

1. `CompressorSoundEffect` with `SideChain` (classic `Sound`). Put the compressor on the group to be lowered and point `SideChain` at the `Sound` or `SoundGroup` that should win. While the sidechain source is louder than `Threshold`, the group is turned down by `Ratio`.
   - `Threshold` -80 to 0 dB, `Ratio` 1 to 50 (range from the Sound Groups guide), `GainMakeup` -30 to 30 dB.
   - `Attack`: class page says 0.1 to 1 s; the guide says 0.001 to 1 s. `Release`: class page 0 to 5 s; guide 0.001 to 1 s. Dump defaults: Threshold -40, Ratio 40, Attack 0.1, Release 0.1.
2. `AudioCompressor` (Audio API). Pins: `Input`, `Sidechain`, `Output`. Wire the background into `Input`, the priority signal into `Sidechain` (`Wire.TargetName = "Sidechain"`), and `Output` onwards. `Threshold` -60 to 0 dB, `Ratio` 1 to 50, `Attack` 0.0001 to 0.5 s, `Release` 0.01 to 5 s, `MakeupGain` -30 to 30 dB. The sidechain signal is not passed to the output; wire the priority source to the output separately or it is silent.
3. Script-driven: tween a `SoundGroup.Volume` or `AudioFader.Volume` down on an event and back up after. Exact, cheap, and the only way to duck for things that are not audio (a cutscene, a menu).

Starting values:

| Use | Threshold | Ratio | Attack | Release | Result |
|---|---|---|---|---|---|
| Music under dialogue | -30 dB | 4 | 0.1 s | 0.5 s | about 6 to 9 dB down while speech plays |
| Music under stinger or level-up | -30 dB | 8 | 0.1 s | 0.8 s | clear hole, slow return |
| Ambience under weapons | -24 dB | 3 | 0.1 s | 0.3 s | light pump, keeps the fight clean |
| Script duck for dialogue | to 0.4 of volume | n/a | 0.08 to 0.15 s | 0.5 to 0.8 s | fixed 8 dB |

Choose the compressor when the trigger is unpredictable and frequent (gunfire). Choose script ducking when you know the start and length (a voice line, a stinger): it has no detection lag and does not pump.

## Code
Classic sidechain. Script in ServerScriptService or run once in the Command Bar; group names from [[Reference - SoundGroup and classic SoundEffects]].
```lua
local SoundService = game:GetService("SoundService")

local master = SoundService:WaitForChild("Master")
local music = master:WaitForChild("Music")
local voice = master:WaitForChild("Voice")

local duck = Instance.new("CompressorSoundEffect")
duck.Name = "DuckUnderVoice"
duck.SideChain = voice
duck.Threshold = -30
duck.Ratio = 4
duck.Attack = 0.1
duck.Release = 0.5
duck.GainMakeup = 0
duck.Parent = music
```

Audio API sidechain. LocalScript; `musicPlayer` and `voicePlayer` are `AudioPlayer`s that already exist.
```lua
local SoundService = game:GetService("SoundService")

local function wire(source: Instance, target: Instance, pin: string?)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	w.TargetName = pin or "Input"
	w.Parent = target
end

local musicPlayer = SoundService:WaitForChild("MusicPlayer") :: AudioPlayer
local voicePlayer = SoundService:WaitForChild("VoicePlayer") :: AudioPlayer

local output = Instance.new("AudioDeviceOutput")
output.Parent = SoundService

local compressor = Instance.new("AudioCompressor")
compressor.Threshold = -30
compressor.Ratio = 4
compressor.Attack = 0.05
compressor.Release = 0.5
compressor.MakeupGain = 0
compressor.Parent = SoundService

wire(musicPlayer, compressor) -- background into Input
wire(voicePlayer, compressor, "Sidechain") -- detector only, not heard through here
wire(compressor, output)
wire(voicePlayer, output) -- the voice itself
```

Script ducking with nesting, so overlapping requests do not release early. ModuleScript, client.
```lua
local TweenService = game:GetService("TweenService")

local Ducker = {}
Ducker.__index = Ducker

function Ducker.new(target: SoundGroup, depth: number)
	return setmetatable({ target = target, depth = depth, base = target.Volume, holds = 0 }, Ducker)
end

function Ducker:hold()
	self.holds += 1
	if self.holds == 1 then
		TweenService:Create(self.target, TweenInfo.new(0.1), { Volume = self.base * self.depth }):Play()
	end
end

function Ducker:release()
	self.holds = math.max(self.holds - 1, 0)
	if self.holds == 0 then
		TweenService:Create(self.target, TweenInfo.new(0.6, Enum.EasingStyle.Sine), { Volume = self.base }):Play()
	end
end

-- Duck for the length of a one-shot.
function Ducker:around(sound: Sound)
	self:hold()
	sound.Ended:Once(function()
		self:release()
	end)
	sound:Play()
end

return Ducker
```

## Pitfalls
- A fresh compressor has threshold -40 and ratio 40: it crushes whatever it is on. Set all five values.
- Ducking the group the player controls with a volume slider fights the slider. Duck a child group or a separate fader ([[Pattern - Music system]] uses `MusicDuck` under `Music`).
- `Ducker:around` relies on `Ended`, which does not fire for looped sounds or after `Stop()`. Call `release()` yourself in those cases or the music stays down.
- Short release with a busy trigger makes the music pump audibly. Lengthen the release before lowering the ratio.
- Deep ducks sound like a fault. 6 to 9 dB is enough for speech; go deeper only for moments under a second.
- Sidechain detection needs the trigger to be loud enough to cross the threshold. A quiet voice line will not duck anything; script ducking does not have this problem.

## Verify in Studio
Not run in Studio. Static checks only. First run: confirm which `Attack` minimum the engine accepts, that the Audio API sidechain source is silent unless wired to the output, and listen for pumping with rapid triggers.

Related: [[Reference - Modular Audio API]], [[Reference - Loudness targets and mix levels]], [[Pattern - Music system]]
