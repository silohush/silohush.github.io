---
title: Reference - Animation events and track signals
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeMarker.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Keyframe.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/events.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [markers, events, hit-frame, combat, animationtrack, brain/animation]
---
# Reference - Animation events and track signals

**Use when:** code must run on an exact frame of a clip (hit, footstep, VFX) or when a clip ends.

## Key facts
- `track:GetMarkerReachedSignal(name: string): RBXScriptSignal`. Fires each time playback passes a `KeyframeMarker` with that name. The listener receives the marker's `Value` string (the editor's "Parameter" field).
- Marker names need not be unique; several markers with one name fire one after another.
- Create markers in the Animation Editor (settings icon, Show Animation Events, Edit Animation Events, Add Event) or in code with `Keyframe:AddMarker`.
- `track.KeyframeReached(keyframeName)` is **deprecated**, superseded by markers. It fired for any keyframe whose name is not the default `Keyframe`.
- `track.Stopped`: fires when the track finishes playing. The pose may still be fading out.
- `track.Ended`: fires when the track no longer moves anything (fade-out complete). Use this for cleanup.
- `track.DidLoop`: fires on the update after a looped track wraps. It may also fire at the end of a non-looped track; do not rely on that.
- `track:GetTimeOfKeyframe(keyframeName)`: time of the first keyframe with that name; errors if the name does not exist or the clip has not loaded (`Length == 0`).
- Correction to the older vault note: `Stopped` is **not** flagged deprecated in the current docs or API dump; only `KeyframeReached` is.
- After `AdjustSpeed(s)`, a marker at clip time `t` arrives at `t / s` real seconds.

## Code
Hit frame with the server deciding damage. Marker `Hit` sits on the contact frame.

LocalScript in StarterCharacterScripts:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local swingRemote = ReplicatedStorage:WaitForChild("Swing") :: RemoteEvent
local character = script.Parent
local animator = character:WaitForChild("Humanoid"):WaitForChild("Animator") :: Animator

local animation = Instance.new("Animation")
animation.AnimationId = "rbxassetid://0" -- your slash clip
local track = animator:LoadAnimation(animation)
track.Priority = Enum.AnimationPriority.Action2

local busy = false
track:GetMarkerReachedSignal("Hit"):Connect(function(param: string)
	swingRemote:FireServer("hit") -- ask; the server checks time and range
end)
track.Ended:Connect(function()
	busy = false
end)

UserInputService.InputBegan:Connect(function(input, processed)
	if processed or busy then return end
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		busy = true
		swingRemote:FireServer("start")
		track:Play(0.05)
	end
end)
```
Script in ServerScriptService:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local swingRemote = ReplicatedStorage:WaitForChild("Swing") :: RemoteEvent

local HIT_TIME, TOLERANCE, COOLDOWN = 0.25, 0.2, 0.5 -- seconds; HIT_TIME = marker time in the clip
local started: {[Player]: number} = {}

swingRemote.OnServerEvent:Connect(function(player, phase)
	local now = os.clock()
	if phase == "start" then
		if now - (started[player] or 0) >= COOLDOWN then
			started[player] = now
		end
	elseif phase == "hit" then
		local t0 = started[player]
		if t0 and math.abs((now - t0) - HIT_TIME) <= TOLERANCE then
			-- overlap or raycast from the server's copy of the character, then damage
		end
	end
end)

game:GetService("Players").PlayerRemoving:Connect(function(player)
	started[player] = nil
end)
```

## Pitfalls
- Connect marker signals **before** `Play`; a marker at time 0 can otherwise be missed.
- A track stopped early never reaches later markers. Do not put state resets on a marker; use `Ended`.
- The signal fires on the machine that owns the track object. A client's marker is a request, never proof; validate time, range and cooldown on the server.
- A track with weight near 0 still runs and still fires markers.
- One connection per loaded track. Reloading the animation per swing leaks connections and tracks.
- Looped tracks fire the same marker every pass.

## Verify in Studio
Not run. Check: marker timing against `TimePosition`; whether markers fire during fade-out; whether a marker on the final keyframe fires on a non-looped clip; server-side marker firing for NPC tracks.

Related: [[AnimationTrack and Animator - reference]], [[Recipe - Melee attack timing]], [[Recipe - Paired attacker and victim with hit marker]], [[Recipe - Retime a clip to gameplay length]], [[Secure remotes checklist]]
