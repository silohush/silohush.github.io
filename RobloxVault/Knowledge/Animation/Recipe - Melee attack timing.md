---
title: Recipe - Melee attack timing
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeMarker.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/events.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [combat, melee, timing, markers, combo, brain/animation]
---
# Recipe - Melee attack timing

**Use when:** authoring light, heavy or combo attacks and wiring their hit and cancel windows.

## Key facts
- 30 fps timeline: 3 frames = 0.1 s. Markers are named `KeyframeMarker`s read with `track:GetMarkerReachedSignal(name)`; the marker's `Value` string arrives as the argument.
- With `AdjustSpeed(s)`, a marker at clip time `t` fires at `t / s` seconds; hit windows on the server must use the retimed values.
- Attack clips sit above locomotion: `Action2` for full attacks, `Action` for holds.
- Timings below are starting values for a third-person action game. The vault example `GroundSlam` (1.05 s; strike 0.42 to 0.52 s; `Hit` at 0.52; hold to 0.68) fits the heavy row.

## Values
| Phase | Light | Heavy | Combo hit (each of 3) |
|---|---|---|---|
| Wind-up (anticipation) | 0.07 to 0.13 s (2 to 4 f) | 0.35 to 0.60 s (10 to 18 f) | 0.07 to 0.10 s; first hit only needs the full wind-up |
| Strike (fast travel) | 0.07 to 0.10 s (2 to 3 f) | 0.10 to 0.13 s (3 to 4 f) | 0.07 to 0.10 s |
| Impact hold / hit-stop | 0.03 to 0.07 s | 0.08 to 0.13 s | 0.03 to 0.05 s; finisher 0.10 s |
| Recovery | 0.20 to 0.30 s | 0.40 to 0.60 s | 0.25 to 0.35 s, cancellable |
| Total | 0.40 to 0.60 s | 1.0 to 1.4 s | 0.35 to 0.45 s to the cancel point |

Marker set (names are this vault's convention):
| Marker | Placed at | Used for |
|---|---|---|
| `Swing` | first strike frame | whoosh sound, trail on |
| `Hit` | contact frame (last strike frame) | hit test request, impact VFX, camera shake |
| `HitEnd` | 1 to 2 frames after `Hit` | trail off, active frames end |
| `CancelOpen` | `Hit` + 0.05 to 0.10 s | next combo input or dodge may interrupt from here |
| `CancelClose` | recovery end - 0.10 s | later input starts a fresh chain |
| `Step` | any lunge footfall | footstep, root push |

Input buffer: accept a press up to 0.20 s before `CancelOpen` and run it when the window opens. Lunge: 2 to 4 studs for a light, 5 to 8 for a heavy, applied during the strike frames only. Hit-stop: freeze attacker and victim tracks with `AdjustSpeed(0)` for the hold time, then restore.

## How to do it
1. Block four poses: ready, wind-up (opposite to the strike direction), contact, follow-through. Make the wind-up to contact segment the fastest in the clip.
2. Add the markers above in the Animation Editor (or in the pose JSON `marker` field).
3. Client plays the clip and tracks the combo; the server validates hit timing and range.

LocalScript in StarterCharacterScripts (combo logic only; hit request as in [[Reference - Animation events and track signals]]):
```lua
local UserInputService = game:GetService("UserInputService")

local character = script.Parent
local animator = character:WaitForChild("Humanoid"):WaitForChild("Animator") :: Animator

local IDS = {"rbxassetid://0", "rbxassetid://0", "rbxassetid://0"} -- hit 1, 2, 3
local BUFFER = 0.2
local tracks: {AnimationTrack} = {}
local index = 0          -- 0 = not attacking
local canCancel = false
local bufferedAt = -math.huge

local startHit: (number) -> ()

for i, id in IDS do
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Priority = Enum.AnimationPriority.Action2
	track.Looped = false
	tracks[i] = track

	track:GetMarkerReachedSignal("CancelOpen"):Connect(function()
		if index ~= i then return end
		canCancel = true
		if os.clock() - bufferedAt <= BUFFER and i < #IDS then
			startHit(i + 1)
		end
	end)
	track:GetMarkerReachedSignal("CancelClose"):Connect(function()
		if index == i then canCancel = false end
	end)
	track.Stopped:Connect(function()
		if index == i then index = 0; canCancel = false end
	end)
end

function startHit(i: number)
	local previous = tracks[index]
	index = i
	canCancel = false
	bufferedAt = -math.huge
	if previous then previous:Stop(0.08) end
	tracks[i]:Play(0.08)
end

UserInputService.InputBegan:Connect(function(input, processed)
	if processed or input.UserInputType ~= Enum.UserInputType.MouseButton1 then return end
	if index == 0 then
		startHit(1)
	elseif canCancel and index < #IDS then
		startHit(index + 1)
	else
		bufferedAt = os.clock()
	end
end)
```

## Pitfalls
- Wind-up longer than about 0.15 s on a basic attack reads as input lag. Move the delay into recovery.
- `Stopped` fires for the old track when a combo advances; the `index == i` guard above prevents it from resetting the new hit.
- Hit detection on the marker alone misses fast swings between frames; test a short window (`Swing` to `HitEnd`) on the server.
- Never trust the client's `Hit` for damage: check elapsed time since the server saw the start, distance, facing and cooldown.
- Blending two attack clips at the same priority averages poses; the short `Stop(0.08)` then `Play(0.08)` crossfade is deliberate.
- Mobile needs a touch button; mouse input alone excludes most players.

## Verify in Studio
Not run. Record at 60 fps and count frames for each phase; confirm the buffered input fires exactly at `CancelOpen`; test with 200 ms simulated latency for server validation tolerance.

Related: [[Reference - Animation events and track signals]], [[Recipe - Hit reactions, knockback and ragdoll hand-off]], [[Recipe - Paired attacker and victim with hit marker]], [[Guide - Twelve animation principles in Roblox numbers]], [[Recipe - Retime a clip to gameplay length]]
