---
title: Recipe - UI sound set
type: recipe
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiButton.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiObject.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, ui, recipe, sfx, feedback, brain/audio]
---
# Recipe - UI sound set

**Use when:** you design or synthesise the interface sounds of a game and wire them to buttons.

## Key facts
- Events (API checked): `GuiButton.Activated(inputObject, clickCount)` fires for mouse click, touch release and gamepad A in UI navigation, client only. `GuiObject.MouseEnter` is the mouse hover. `GuiObject.SelectionGained` is the gamepad or keyboard focus. Touch has no hover.
- UI sounds are 2D, in the `UI` group, never pitch-randomised by more than 2 percent: a button must sound the same every time.
- One family: build every sound from the same two or three timbres and the same key so the set reads as one voice. The values below assume a key of C (C5 523 Hz, E5 659, G5 784, C6 1047).
- Outcome sounds (confirm, error, purchase, reward) belong to the result of the action, not to the button press. Play them when the server answers.

## Values
All starting values. Loudness is the peak of the file relative to the click.

| Sound | Length | Pitch contour | Timbre | Level | Trigger |
|---|---|---|---|---|---|
| Hover | 30 to 50 ms | one tick near 1.5 kHz, flat or slightly falling | sine or filtered noise, 1 ms attack | -9 dB | `MouseEnter`, `SelectionGained`, throttled to one per 50 ms |
| Click | 60 to 90 ms | 900 Hz falling fast to 600 Hz | sine body plus noise tick above 3 kHz | 0 dB (reference) | `Activated` |
| Confirm | 250 to 400 ms | two notes up a fifth, C5 then G5, 90 ms apart | sine plus 2nd and 3rd harmonic | +1 dB | action accepted |
| Cancel or back | 150 to 250 ms | two notes down a fourth, G5 then D5, or a 600 to 400 Hz glide | same as confirm, softer attack | -2 dB | close, back |
| Error | 200 to 300 ms | two equal low notes near 200 Hz, 80 ms apart, no rise | square-like (odd harmonics), slight detune | 0 dB | action refused |
| Purchase | 500 to 800 ms | three or four quick rising notes (C6 E6 G6 C7, 60 ms apart) over a coin ping | bright sine bells, short noise shimmer | +2 dB | purchase granted by the server |
| Reward | 0.8 to 1.5 s | rising major arpeggio, then a sustained top note with sparkle | bells plus high noise tail | +3 dB | chest, quest, daily reward |
| Level-up | 1.5 to 2.5 s | four or five note rising figure, held final chord, low thump under the first note | fuller: octave doubling, sub at 60 to 80 Hz | +4 dB, ducks music | level gained |

Rules: rising pitch means success, falling means leaving, flat and low means refusal. Short sounds for frequent actions, long sounds only for rare ones. Nothing above the click level for anything the player triggers more than once a second.

Synthesis: `ui_click` and `ui_confirm` exist in `Tools/audio_synth.py`; `ui_pop` and `coin_pickup` are in [[Recipe - Numeric synth recipes for ten effects]]. Cancel is `ui_confirm` with the note order reversed and the interval 4/3; error is two 200 Hz notes with harmonics 1, 3, 5 at 1, 1/3, 1/5.

## Code
LocalScript in StarterPlayerScripts. Buttons choose their sound with a string attribute `UiSound` ("Click" by default, "Cancel", "None").
```lua
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")

local IDS = {
	Hover = "rbxassetid://0", Click = "rbxassetid://0", Confirm = "rbxassetid://0", Cancel = "rbxassetid://0",
	Error = "rbxassetid://0", Purchase = "rbxassetid://0", Reward = "rbxassetid://0", LevelUp = "rbxassetid://0",
}
local VOLUME = { Hover = 0.18, Click = 0.5, Confirm = 0.55, Cancel = 0.4, Error = 0.5, Purchase = 0.63, Reward = 0.7, LevelUp = 0.8 }

local uiGroup = SoundService:FindFirstChild("UI", true)
local sounds: { [string]: Sound } = {}
for name, id in IDS do
	local sound = Instance.new("Sound")
	sound.Name = "Ui" .. name
	sound.SoundId = id
	sound.Volume = VOLUME[name]
	sound.SoundGroup = if uiGroup and uiGroup:IsA("SoundGroup") then uiGroup else nil
	sound.Parent = SoundService
	sounds[name] = sound
end

local lastHover = 0
local function play(name: string)
	local sound = sounds[name]
	if not sound then
		return
	end
	sound.TimePosition = 0
	sound:Play() -- retriggering restarts it, which is what a UI sound should do
end

local function bind(button: GuiButton)
	local function hover()
		local now = os.clock()
		if now - lastHover < 0.05 or UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			return
		end
		lastHover = now
		play("Hover")
	end
	button.MouseEnter:Connect(hover)
	button.SelectionGained:Connect(hover)
	button.Activated:Connect(function()
		local choice = button:GetAttribute("UiSound")
		if choice ~= "None" then
			play(if type(choice) == "string" then choice else "Click")
		end
	end)
end

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
for _, item in playerGui:GetDescendants() do
	if item:IsA("GuiButton") then
		bind(item)
	end
end
playerGui.DescendantAdded:Connect(function(item)
	if item:IsA("GuiButton") then
		bind(item)
	end
end)

-- Outcome sounds are called by game code: play("Confirm"), play("Error"), play("Purchase") ...
```

## Pitfalls
- Hover sounds on a scrolling grid fire in bursts; keep the throttle and keep the hover file tiny.
- A ScreenGui with `ResetOnSpawn` recreates its buttons on respawn. `DescendantAdded` rebinds them; connections on the destroyed buttons are released with them.
- Do not play the purchase sound on the click. A failed or cancelled purchase must not sound like success.
- Loud, bright UI sounds are the first thing players mute. Keep the whole set under the gameplay SFX level ([[Reference - Loudness targets and mix levels]]).
- Pair with haptics through `GuiButton.HoverHapticEffect` and `PressHapticEffect` (Guide - Pairing sound with haptics and VFX (planned)).

## Verify in Studio
Not run in Studio. Static checks only. First run: test mouse, touch and gamepad navigation, and listen to twenty fast clicks in a row for fatigue.

Related: [[Workflow - Audio synthesis]], [[Sound design checklist]], [[Pattern - Sound manager module]]
