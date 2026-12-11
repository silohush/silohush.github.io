---
title: Reference - Loudness targets and mix levels
type: reference
region: audio
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/objects.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/groups.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, mixing, loudness, reference, mobile, brain/audio]
---
# Reference - Loudness targets and mix levels

**Use when:** you set file levels before upload and `Volume` values in the game so music, effects, UI, ambience and voice sit together without clipping.

## Key facts
Checked against the docs and API dump:
- `Sound.Volume` and `SoundGroup.Volume` range 0 to 10 and multiply. The docs describe volume as multiplicative (4 is four times 1) and advise against going above 2 on loud sources. Defaults: `Sound.Volume` 0.5, `SoundGroup.Volume` 0.5, `AudioPlayer.Volume` 1, `AudioFader.Volume` 1.
- Treating volume as linear amplitude gives dB = 20 x log10(volume): 1 is 0 dB, 0.7 is -3, 0.5 is -6, 0.35 is -9, 0.25 is -12, 0.1 is -20.
- `AudioLimiter` (`MaxLevel` -12 to 0 dB) exists in the Audio API. The classic `Sound` path has no limiter object, only `CompressorSoundEffect`.
- The docs I read give no loudness target (LUFS) for uploads and do not say whether Roblox normalises audio. Assume it does not.

Everything below is my recommended starting point, not a Roblox rule.

## Values
File targets before upload (measure with `Tools/audio_check.py`, which reports peak, RMS and integrated LUFS for clips of 1 s or more):

| Category | Peak | Loudness | Notes |
|---|---|---|---|
| Music | -1 dBFS true peak | -16 to -14 LUFS integrated | leave dynamics; no brickwall mastering |
| Ambience bed | -6 dBFS | -26 to -22 LUFS | steady, no events |
| One-shot SFX | -3 to -1 dBFS | RMS -24 to -14 dB | normalise by category, not per file |
| UI | -6 dBFS | RMS -26 to -18 dB | short, bright sounds read louder than they measure |
| Voice lines, creature calls | -3 dBFS | -20 to -16 LUFS | compress gently so words stay even |

Group volumes (set `Master` to 1 and never use it for balance):

| Group | Volume | Relative |
|---|---|---|
| Music | 0.5 | -6 dB |
| SFX | 0.8 | -2 dB |
| UI | 0.6 | -4.5 dB |
| Ambience | 0.5 | -6 dB |
| Voice (lines, barks) | 1.0 | 0 dB |

Per-sound `Volume` inside a group, typical: hero sounds (player's own hits, pickups) 0.8 to 1.0; other players' and enemies' actions 0.5 to 0.7; footsteps 0.3 to 0.4; debris and tails 0.2 to 0.3; music tracks 0.5; beds 0.3 to 0.5.

Order of importance when two things compete: spoken or critical cues, then the player's own actions, then threats, then other actors, then music, then ambience. Lower the less important one (see [[Technique - Ducking and sidechain]]) instead of raising the important one.

Headroom rules:
- Levels add. Two equal uncorrelated sounds are +3 dB, four are +6 dB, ten are +10 dB. A busy fight of ten voices at 0.8 will clip unless individual sounds peak well under full scale.
- Keep `Volume` at or below 1 in normal use. If something needs more than 1 to be heard, the file is too quiet or everything else is too loud.
- Leave about 6 dB between the usual mix and full scale; reserve the top for explosions and level-up moments.
- Player settings multiply the group volumes. Store the sliders as 0 to 1 and apply `groupVolume = base x slider`, so the mix balance survives.

Phone speakers and small earbuds:
- Little output below roughly 200 to 300 Hz. A sub-only impact is silent there: every important sound needs content between 1 and 4 kHz (the smack on a hit, the click on a footstep).
- Many phones play mono or near-mono. Check the mix summed to mono; do not rely on panning alone to say where something is.
- Small speakers distort when pushed. Keep music 2 to 3 dB lower than feels right on headphones.
- Players often play muted. Nothing essential may exist only as sound (Checklist - Audio performance and accessibility (planned)).

## Code
ModuleScript helper, shared.
```lua
local Levels = {}

function Levels.dbToVolume(db: number): number
	return 10 ^ (db / 20)
end

function Levels.volumeToDb(volume: number): number
	return if volume <= 0 then -math.huge else 20 * math.log10(volume)
end

-- Slider 0..1 to a perceptually even volume: 0.5 on the slider is about -12 dB, not -6.
function Levels.sliderToVolume(slider: number): number
	return math.clamp(slider, 0, 1) ^ 2
end

return Levels
```

## Pitfalls
- A new `SoundGroup` starts at 0.5. Forgetting to set it makes one category mysteriously 6 dB quiet.
- Normalising every file to the same peak makes soft sounds (cloth, footsteps) as loud as explosions. Normalise within a category and set the differences on purpose.
- Balancing at high monitor volume hides problems. Set levels at a quiet listening level, then check loud.
- Do not fix a harsh sound with volume. Fix the file (cut 2 to 5 kHz) and re-export.

## Verify in Studio
Nothing here was measured in Roblox and nothing was listened to. First project: play the ten loudest moments, watch for audible distortion, and adjust the group table. Record the values that worked in the project notes.

Related: [[Reference - SoundGroup and classic SoundEffects]], [[Sound design checklist]], [[Workflow - Audio synthesis]]
