---
title: Technique - Sound variation without more assets
type: technique
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/objects.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, variation, technique, pitch, sfx, brain/audio]
---
# Technique - Sound variation without more assets

**Use when:** a sound repeats often (steps, hits, shots, pickups) and you must avoid the machine-gun effect without uploading more files.

## Key facts
- `Sound.PlaybackSpeed` changes pitch and length together: 2 is an octave up, 0.5 an octave down (docs). One semitone is a factor of 2^(1/12) = 1.0595, so speed = 2^(semitones / 12).
- `Sound.Volume` is a plain multiplier, so a jitter of plus or minus 10 percent is about plus or minus 1 dB.
- `Sound:Play()` starts from the last `TimePosition` set by a script (or 0), so a start offset is "set `TimePosition`, then `Play()`". `TimeLength` is 0 until the sound is loaded.
- `PlaybackSpeed` and `TimePosition` are tagged not replicated: do the randomising on each client.
- The ranges below are starting values from general practice.

## Values
| Category | PlaybackSpeed range | Semitones | Volume jitter | Selection |
|---|---|---|---|---|
| UI | 0.98 to 1.02 | under 0.5 | 0 | fixed |
| Footsteps | 0.92 to 1.08 | 1.5 | 15 % | random, no repeat |
| Melee impacts | 0.92 to 1.08, then scaled by damage | 1.5 | 10 % | random, no repeat |
| Gunshots, bows | 0.96 to 1.04 | 0.7 | 5 % | round-robin |
| Whooshes | 0.85 to 1.15 | 2.5 | 10 % | random |
| Coins, pickups | rising 1.0, 1.06, 1.12 ... for a streak, reset after 1 s | scale steps | 0 | sequence |
| Creature voices | 0.94 to 1.06 | 1 | 10 % | shuffle bag |
| Explosions, large impacts | 0.9 to 1.1 | 2 | 5 % | random, no repeat |
| Voice lines with words | 1.0 | 0 | 0 | shuffle bag |
| Ambience one-shots | 0.9 to 1.1 | 2 | 20 % | shuffle bag |

Selection methods:
- Random with no immediate repeat: enough for 3 or more variants. Cheap, no memory beyond the last index.
- Shuffle bag: play every variant once in random order, reshuffle, and do not let the first of the new bag equal the last of the old. Best for 4 to 8 variants heard many times (barks, ambience), because plain random can still play A B A B.
- Round-robin: fixed order. Good for rhythmic sounds (automatic fire) where even coverage matters more than surprise.
- Sequence: the order means something (pickup streak rising in pitch, combo hits 1, 2, 3).

Multiplying variety: 4 files x 5 audible pitch steps is about 20 perceived variants. Layers multiply again ([[Recipe - Combat sound layering]]).

Limits: beyond about plus or minus 2 semitones a recording changes character (small creature becomes large). Tonal or melodic sounds tolerate much less than noise-like ones; keep musical UI sounds fixed or move them by scale steps only.

Start offsets: for loops and long textures, start at a random `TimePosition` so two emitters of the same loop do not play in phase. Never offset a one-shot: it cuts off the transient.

## Code
ModuleScript `ReplicatedStorage/Variation`, shared helpers.
```lua
local Variation = {}
local rng = Random.new()

function Variation.semitones(st: number): number
	return 2 ^ (st / 12)
end

-- Random pitch centred in semitones, e.g. spread 1.5 gives 0.917 to 1.091
function Variation.speed(spread: number): number
	return 2 ^ (rng:NextNumber(-spread, spread) / 12)
end

function Variation.jitter(base: number, fraction: number): number
	return base * (1 + rng:NextNumber(-fraction, fraction))
end

export type Bag = { items: { any }, order: { number }, last: number? }

function Variation.newBag(items: { any }): Bag
	return { items = items, order = {}, last = nil }
end

function Variation.draw(bag: Bag): any
	if #bag.order == 0 then
		for i = 1, #bag.items do
			bag.order[i] = i
		end
		for i = #bag.order, 2, -1 do
			local j = rng:NextInteger(1, i)
			bag.order[i], bag.order[j] = bag.order[j], bag.order[i]
		end
		local n = #bag.order
		if n > 1 and bag.order[n] == bag.last then
			bag.order[1], bag.order[n] = bag.order[n], bag.order[1]
		end
	end
	local index = table.remove(bag.order) :: number
	bag.last = index
	return bag.items[index]
end

-- Pickup streak: each pickup within `window` seconds steps up the scale.
local MAJOR = { 0, 2, 4, 5, 7, 9, 11, 12 }
local streak, lastTime = 0, 0
function Variation.streakSpeed(window: number): number
	local now = os.clock()
	streak = if now - lastTime <= window then math.min(streak + 1, #MAJOR) else 1
	lastTime = now
	return 2 ^ (MAJOR[streak] / 12)
end

-- Start a loop at a random point (sound must be loaded).
function Variation.playLoopOffset(sound: Sound)
	sound.Looped = true
	sound.TimePosition = rng:NextNumber(0, math.max(sound.TimeLength, 0))
	sound:Play()
end

return Variation
```

## Pitfalls
- Lower speed makes the sound longer and may overlap the next trigger; higher speed shortens tails. Check the extremes, not the centre.
- Randomising pitch on a sound with a clear musical note makes the game sound out of tune against the music.
- Symmetric ranges in speed are not symmetric in pitch: 0.9 to 1.1 is -1.8 to +1.65 semitones. Use the semitone helper when it matters.
- `PitchShiftSoundEffect` changes pitch without length but is documented as expensive; do not use it for per-play variation.
- Variation does not fix a bad source. If one variant stands out (a squeak, a distinct ring), players spot it every time it comes round; cut it.

## Verify in Studio
Not run in Studio. Static checks only. `Tools/audio_check.py --group` measures how similar uploaded variants are (onset correlation under 0.9); it cannot judge runtime pitch variation, which needs listening.

Related: [[Pattern - Sound manager module]], [[Pattern - Footsteps by floor material]], [[Sound design checklist]]
