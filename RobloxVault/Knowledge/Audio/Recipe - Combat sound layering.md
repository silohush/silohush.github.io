---
title: Recipe - Combat sound layering
type: recipe
region: audio
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, combat, recipe, layering, timing, brain/audio]
---
# Recipe - Combat sound layering

**Use when:** a melee or ranged hit should feel heavy: you need the layers, their timing against the animation's hit marker, and how damage changes pitch and level.

## Key facts
- API used (checked): `AnimationTrack:GetMarkerReachedSignal(name)` for the swing and hit moments; the rest is [[Pattern - Sound manager module]].
- Timing and level numbers below are design starting values from general practice, not measured in Roblox.
- t = 0 is the hit marker, the frame the weapon touches. Sound is triggered on that frame, never later; see Guide - Pairing sound with haptics and VFX (planned).
- Each layer has one job and its own variants, so a re-roll of one layer makes a new combination: 4 whooshes x 5 bodies x 3 sweeteners = 60 distinct hits from 12 files.

## Values
| Layer | Job | Start vs hit | Length | Band | Variants | Level |
|---|---|---|---|---|---|---|
| Whoosh | anticipation, speed | at the swing marker, 80 to 120 ms before the hit; its loudest point lands 0 to 20 ms before the hit | 250 to 400 ms | 500 Hz to 4 kHz moving noise | 4 | -6 dB |
| Impact body | weight | 0 ms | 150 to 300 ms | 60 to 250 Hz thump plus 1 to 3 kHz smack | 5 to 6 | 0 dB (reference) |
| Sweetener | material and outcome: flesh, metal clang, shield, critical sparkle | 0 to 15 ms | 100 to 400 ms | above 2 kHz | 3 per material | -4 dB |
| Voice | attacker effort at the swing; victim grunt after the hit | effort -100 ms; grunt +40 to +80 ms | 200 to 500 ms | 200 Hz to 3 kHz | 4 to 6 per character type | -5 dB |
| Debris tail | aftermath: rubble, armour rattle, cloth | +60 to +120 ms | 0.4 to 1.2 s | broadband, quiet | 3 | -12 dB |

Damage scaling, with r = clamp(damage / maxDamage, 0, 1):
- Body `PlaybackSpeed` = 1.08 - 0.20 x r (light hits are higher and shorter, heavy hits lower and longer).
- Body volume = base x (0.6 + 0.4 x r).
- Sweetener only when r > 0.3; debris only when r > 0.6 or on a kill.
- Critical hit: add a second sweetener one octave up at +10 ms and a 40 to 60 ms hit-stop; do not just make it louder.
- Per-hit random on top: speed plus or minus 4 percent, volume plus or minus 10 percent.

Misses play the whoosh alone. Blocks swap the body for a short dry clank and skip the grunt.

## Code
ModuleScript `ReplicatedStorage/CombatAudio`, client only. Definitions `Whoosh`, `HitBody`, `Sweet_Flesh`, `Sweet_Metal`, `Grunt`, `Debris` live in the sound manager.
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundManager = require(ReplicatedStorage:WaitForChild("SoundManager"))

local CombatAudio = {}

-- Call from the attacker's animation: track:GetMarkerReachedSignal("Swing")
function CombatAudio.swing(weapon: BasePart)
	SoundManager.playOn("Whoosh", weapon)
end

-- Call on the hit marker (attacker's client) or when the server's hit event arrives (other clients).
function CombatAudio.hit(position: Vector3, damage: number, maxDamage: number, material: string, killed: boolean)
	local r = math.clamp(damage / maxDamage, 0, 1)

	local body = SoundManager.playAt("HitBody", position)
	if body then
		body.PlaybackSpeed *= 1.08 - 0.2 * r
		body.Volume *= 0.6 + 0.4 * r
	end
	if r > 0.3 then
		task.delay(0.01, function()
			SoundManager.playAt("Sweet_" .. material, position)
		end)
	end
	task.delay(0.06, function()
		SoundManager.playAt("Grunt", position)
	end)
	if r > 0.6 or killed then
		task.delay(0.09, function()
			local tail = SoundManager.playAt("Debris", position)
			if tail then
				tail.Volume *= 0.5 + 0.5 * r
			end
		end)
	end
end

function CombatAudio.bindAttack(animationTrack: AnimationTrack, weapon: BasePart)
	return animationTrack:GetMarkerReachedSignal("Swing"):Connect(function()
		CombatAudio.swing(weapon)
	end)
end

return CombatAudio
```

## Pitfalls
- Whoosh timing is set by where the swing marker sits, not by a delay in code. If the whoosh peaks after the hit, move the marker earlier or trim the head of the file.
- `task.delay` resolution is one frame (about 16 ms at 60 fps). Offsets under 15 ms are better baked into the file as leading silence.
- The attacker should hear their own hit from client prediction on the marker; waiting for the server adds the round trip. Other clients play on the replicated event. Do not play it twice for the attacker.
- Five layers per hit times many fighters hits the voice cap fast. Drop debris and voice first for distant fights (the manager's per-definition `maxVoices` does this).
- Several low bodies stacked in the same 50 ms sum to a boom. Keep `HitBody` at `cooldown` 0.04 and `maxVoices` 3.
- `material` must come from a fixed list on the client, never from an arbitrary remote string.

## Verify in Studio
Not run in Studio and not listened to. First run: record gameplay at 60 fps and step through frames to confirm the body starts on the contact frame and the whoosh peak just before it.

Related: [[Recipe - Paired attacker and victim with hit marker]], [[Recipe - Numeric synth recipes for ten effects]], [[Technique - Sound variation without more assets]], [[Sound design checklist]]
