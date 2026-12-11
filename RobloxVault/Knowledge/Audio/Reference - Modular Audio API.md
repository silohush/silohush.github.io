---
title: Reference - Modular Audio API
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/audio/objects.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/audio/effects.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioListener.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Wire.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, audio-api, wire, reference, brain/audio]
---
# Reference - Modular Audio API

**Use when:** you play sound with `AudioPlayer`, `AudioEmitter`, `AudioListener` and `Wire` instead of `Sound`.

## Key facts
Audio flows along `Wire`s from an Output pin to an Input pin. Nothing is heard until a chain ends at an `AudioDeviceOutput`.
- `Wire`: `SourceInstance`, `TargetInstance`, `SourceName` (default "Output"), `TargetName` (default "Input"; `AudioCompressor` also has "Sidechain"), read-only `Connected`.
- `AudioPlayer` (source): `Asset` (ContentId; `AssetId` is deprecated), `Volume` 0 to 10 (default 1), `PlaybackSpeed` 0 to 20, `Looping`, `TimePosition`, `TimeLength`, `PlaybackRegion`, `LoopRegion`, `AutoLoad` (true), `AutoPlay`, `IsReady`, replicated read-only `IsPlaying`. `Play(atTime?)` continues from `TimePosition` and replicates from server to client; `Stop(atTime?)`; `Cancel(actionId)`. `atTime` is on the `SoundService:GetMixerTime()` clock. Events `Ended` (natural end only), `Looped`. `GetWaveformAsync(timeRange, samples)` yields.
- `AudioEmitter` (virtual speaker; one Input): emits at its parent's position; the parent must be an `Attachment`, `Camera` or `PVInstance` or it is silent. `SetDistanceAttenuation({[studs] = volume})` (up to 400 points, linear between them, volumes 0 to 1; an empty table gives inverse-square). `DistanceAttenuationMode` (default `Custom`; presets `Inverse`, `Linear`, `LinearSquared`, `InverseTapered` use `DistanceAttenuationBounds`, default 4 to 10000). `SetAngleAttenuation({[degrees 0 to 180] = volume})`. `AudioInteractionGroup` (string). `GetAudibilityFor(listener)` returns 0 to 1.
- `AudioListener` (virtual microphone; one Output): same parent rule; has its own attenuation curves and `AudioInteractionGroup`. It hears only emitters in the same group. `SoundService.DefaultListenerLocation` can create one for you; see [[Reference - SoundService]].
- `AudioDeviceOutput` (one Input): `Player` optional; unset means everyone hears it.
- `AudioDeviceInput`: a player's microphone; see [[Reference - Voice chat essentials]].

Processors (one Input, one Output, all have `Bypass`):
| Class | Properties |
|---|---|
| `AudioFader` | `Volume` 0 to 10. The bus and volume-slider object |
| `AudioEqualizer` | `LowGain`, `MidGain`, `HighGain` -80 to 10 dB (default 0); `MidRange` 200 to 20000 Hz (default 400 to 4000) |
| `AudioFilter` | `FilterType` (Peak, LowShelf, HighShelf, Lowpass6dB/12dB/24dB/48dB, Highpass12dB/24dB/48dB, Bandpass, Notch), `Frequency` 20 to 22000, `Q` 0.1 to 10, `Gain` -30 to 30 dB |
| `AudioReverb` | `DecayTime` 0.1 to 20 s, `DryLevel` and `WetLevel` -80 to 20 dB (defaults 0 and -6), `Density`, `Diffusion`, `EarlyDelayTime`, `LateDelayTime`, `HighCutFrequency`, `LowShelfFrequency`, `LowShelfGain`, `DecayRatio`, `ReferenceFrequency` |
| `AudioCompressor` | `Threshold` -60 to 0 dB, `Ratio` 1 to 50, `Attack` 0.0001 to 0.5 s, `Release` 0.01 to 5 s, `MakeupGain` -30 to 30 dB. Dump defaults -40, 40, 0.1, 0.1, 0 |
| `AudioLimiter` | `MaxLevel` -12 to 0 dB, `Release` 0.001 to 1 s |
| `AudioEcho` | `DelayTime` 0.001 to 5 s, `Feedback`, `DryLevel`, `WetLevel`, `RampTime` |
| Others | `AudioChorus`, `AudioFlanger`, `AudioDistortion`, `AudioPitchShifter` (`Pitch` 0.5 to 2, default 1.25), `AudioTremolo`, `AudioGate`, `AudioChannelMixer`, `AudioChannelSplitter` |

Non-audio ends: `AudioAnalyzer` (`PeakLevel`, `RmsLevel`, `GetSpectrum()`; set `SpectrumEnabled` false when you only need level; zero on the server), `AudioTextToSpeech` (`Text` up to 300 characters, `VoiceId`), `AudioSpeechToText`, `AudioRecorder`.

## Code
LocalScript in StarterPlayerScripts. Requires `SoundService.DefaultListenerLocation` set to Camera or Character for the 3D part.
```lua
local SoundService = game:GetService("SoundService")
local Workspace = game:GetService("Workspace")

local function wire(source: Instance, target: Instance, targetPin: string?): Wire
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = target
	if targetPin then
		w.TargetName = targetPin
	end
	w.Parent = target
	return w
end

-- 2D: player -> fader (category bus) -> device output
local output = Instance.new("AudioDeviceOutput")
output.Parent = SoundService
local uiBus = Instance.new("AudioFader")
uiBus.Name = "UIBus"
uiBus.Volume = 0.6
uiBus.Parent = SoundService
wire(uiBus, output)

local click = Instance.new("AudioPlayer")
click.Asset = "rbxassetid://0" -- replace with your asset
click.Parent = SoundService
wire(click, uiBus)
click:Play()

-- 3D: player -> emitter on a part. The default listener and its output carry it to the ears.
local part = Workspace:WaitForChild("Campfire") :: BasePart
local fire = Instance.new("AudioPlayer")
fire.Asset = "rbxassetid://0"
fire.Looping = true
fire.Parent = part
local emitter = Instance.new("AudioEmitter")
emitter:SetDistanceAttenuation({ [0] = 1, [8] = 1, [20] = 0.5, [40] = 0.15, [60] = 0 })
emitter.Parent = part
wire(fire, emitter)
fire:Play()
```

## Pitfalls
- `Play()` does not rewind. Set `TimePosition = 0` before replaying a one-shot.
- An `AudioPlayer` wired to both an emitter and a device output is heard twice.
- A fresh `AudioPitchShifter` shifts by 1.25 and a fresh `AudioCompressor` compresses hard. Set values.
- Audio processing is off on the server: analyzers read zero there.
- `AudioPlayer.AutoPlay` only applies to instances created or loaded locally, not replicated ones.
- The dump also lists `AudioWindSynthesizer` and `AudioStreamReader`/`AudioStreamWriter` (not browsable, no docs page found). Do not build on them.

## Verify in Studio
Not run in Studio. Check: the listener and output created by `DefaultListenerLocation` exist at runtime, the campfire pans and fades, and replaying the click after `TimePosition = 0` restarts it.

Related: [[Guide - Sound versus the Audio API]], [[Technique - 3D audio roll-off and occlusion]], [[Technique - Ducking and sidechain]], [[Reference - Sound instance]]
