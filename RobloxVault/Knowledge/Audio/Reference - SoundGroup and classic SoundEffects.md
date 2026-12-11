---
title: Reference - SoundGroup and classic SoundEffects
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundGroup.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundEffect.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CompressorSoundEffect.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EqualizerSoundEffect.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/groups.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, soundgroup, effects, mixing, reference, brain/audio]
---
# Reference - SoundGroup and classic SoundEffects

**Use when:** you build the mix tree for classic `Sound`s or add reverb, EQ, echo or a compressor to a sound or a whole category.

## Key facts
`SoundGroup`
- `Volume`: 0 to 10, multiplier on every member. Class default 0.5, so a new group halves its members until you set it to 1.
- Membership is the `Sound.SoundGroup` property. Parenting a `Sound` under a group does nothing. One group per sound.
- Groups nest by parenting a group under a group; volumes multiply down the tree. Keep them in `SoundService`.
- Effects parented to a group process every member.

`SoundEffect` base: `Enabled` (true), `Priority` (0 means the effect's built-in order; otherwise higher runs earlier; equal priorities have no defined order). Parent an effect to a `Sound` or a `SoundGroup`.

| Class | Properties: range, default |
|---|---|
| `ReverbSoundEffect` | `DecayTime` 0.1 to 20 s, 1.5. `Density` 0 to 1, 1. `Diffusion` 0 to 1, 1. `DryLevel` -80 to 10 dB, -6. `WetLevel` -80 to 10 dB, 0 |
| `EchoSoundEffect` | `Delay` 0.01 to 5 s, 1. `Feedback` 0 to 1, 0.5. `DryLevel` and `WetLevel` -80 to 10 dB, 0 |
| `ChorusSoundEffect` | `Depth` 0 to 1, 0.15. `Mix` 0 to 1, 0.5. `Rate` 0 to 20 Hz, 0.5 |
| `DistortionSoundEffect` | `Level` 0 to 1. Dump default 0.75 (docs text says 0.5) |
| `CompressorSoundEffect` | `Threshold` -80 to 0 dB. `Ratio` 1 to 50. `Attack` up to 1 s. `Release`. `GainMakeup` -30 to 30 dB. `SideChain`: a `Sound` or `SoundGroup` whose level drives the gain reduction. Dump defaults: Threshold -40, Ratio 40, Attack 0.1, Release 0.1, GainMakeup 0 |
| `EqualizerSoundEffect` | `LowGain` (under 400 Hz), `MidGain` (400 to 4000 Hz), `HighGain` (over 4000 Hz), each -80 to 10 dB. Dump defaults: Low -20, Mid -10, High 0 |
| `FlangeSoundEffect` | `Depth` 0.01 to 1 (share of a 40 ms offset), 0.45. `Mix` 0 to 1, 0.85. `Rate` 0 to 20 Hz, 5 |
| `PitchShiftSoundEffect` | `Octave` 0.5 to 2, 1.25. Changes pitch without changing length. The docs call it computationally expensive |
| `TremoloSoundEffect` | `Depth` 0 to 1, 1. `Duty` 0 to 1, 0.5. `Frequency` 0.1 to 20 Hz, 5 |

## Code
Script in ServerScriptService, or build the same tree by hand in Studio so it exists before any client script runs.
```lua
local SoundService = game:GetService("SoundService")

local function group(name: string, parent: Instance, volume: number): SoundGroup
	local g = Instance.new("SoundGroup")
	g.Name = name
	g.Volume = volume
	g.Parent = parent
	return g
end

local master = group("Master", SoundService, 1)
local music = group("Music", master, 0.5)
local sfx = group("SFX", master, 0.8)
local ui = group("UI", master, 0.6)
local ambience = group("Ambience", master, 0.5)
group("Voice", master, 1)

-- Underwater muffle on everything diegetic; toggled from a client script later.
local muffle = Instance.new("EqualizerSoundEffect")
muffle.Name = "Underwater"
muffle.LowGain = 0
muffle.MidGain = -12
muffle.HighGain = -40
muffle.Enabled = false
muffle.Parent = sfx

-- Echo belongs on a group: on a single Sound the tail is cut when the Sound stops.
local caveEcho = Instance.new("EchoSoundEffect")
caveEcho.Delay = 0.28
caveEcho.Feedback = 0.3
caveEcho.WetLevel = -12
caveEcho.Enabled = false
caveEcho.Parent = ambience

print(music:GetFullName(), ui:GetFullName())
```

## Pitfalls
- Default trap: a freshly inserted `EqualizerSoundEffect` cuts lows by 20 dB and mids by 10 dB, a fresh compressor has threshold -40 and ratio 40, and a fresh `PitchShiftSoundEffect` shifts up by a quarter. Set every property explicitly.
- The docs disagree with themselves on compressor timing: the class page gives `Attack` 0.1 to 1 s and `Release` 0 to 5 s, the Sound Groups guide gives 0.001 to 1 s for both. Stay inside 0.1 to 1 s to be safe.
- `GainMakeup` applies whenever the effect is enabled, not only above the threshold.
- Effects cost CPU per group on every client. One reverb on a group beats one per sound.
- These classes are the legacy path. The Audio API equivalents are in [[Reference - Modular Audio API]].

## Verify in Studio
Not run in Studio. Check: nested group volumes multiply as expected, the muffle toggles without a click, and the echo tail continues after the source stops.

Related: [[Reference - Sound instance]], [[Technique - Ducking and sidechain]], [[Reference - Loudness targets and mix levels]], [[Sound design checklist]]
