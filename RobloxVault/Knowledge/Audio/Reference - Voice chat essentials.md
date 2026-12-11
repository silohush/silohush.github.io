---
title: Reference - Voice chat essentials
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/chat/voice-chat.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/VoiceChatService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioDeviceInput.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AudioApiRollout.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, voice, reference, audio-api, brain/audio]
---
# Reference - Voice chat essentials

**Use when:** a design involves player voice: proximity chat, team channels, voice-reactive UI, or deciding whether a feature may depend on voice at all.

## Key facts
Eligibility (Voice Chat guide):
- Available to age-verified users aged 13 or over, in a set of countries; users elsewhere need ID verification. Each user opts in, in account settings or inside a voice-enabled experience.
- Only places with a maximum of 100 players support voice. Lower the place's maximum visitor count and restart servers if it was higher.
- Enabled by default for new experiences with 100 players or fewer. Toggle: Studio, File, Experience Settings, Communication, Enable Voice Chat; publish to apply.
- Voice must be enabled for the speech-to-text API to work.

`VoiceChatService`:
- `EnableDefaultVoice` (default true): each eligible player is heard from their character. Turn it off to disable voice in one place or to build your own routing.
- `UseAudioApi` (`Enum.AudioApiRollout`: `Disabled`, `Automatic`, `Enabled`; default `Automatic`, which currently behaves as `Disabled`). When `Enabled`, the default setup is made of audio objects: an `AudioDeviceInput` under each eligible `Player`, an `AudioEmitter` under each such player's character, and an `AudioListener` under `Workspace.CurrentCamera`.
- `DefaultDistanceAttenuation` (`Enum.VoiceChatDistanceAttenuationType`: `Inverse`, `Legacy`; default `Inverse`): curve given to the generated emitters. Only applies when both properties above are on.
- `IsVoiceEnabledForUserIdAsync(userId)`: yields and can throw. A client may ask only about the local player; the server only about players in that server.
- `GetChatGroupsAsync(players)`: server only; players who share a chat group id are able to talk to each other. For matchmaking.

`AudioDeviceInput` (one Output pin):
- `Player`: whose microphone. Assign it on the server.
- `Muted` (scriptable), `Active` (read-only for game scripts; the device is recording), `Volume` 0 to 3 (default 1).
- `AccessType` (`Enum.AccessModifierType`: `Allow`, `Deny`; default `Deny`) with `SetUserIdAccessList(userIds)`: an allow-list means only those users hear this input; a deny-list means everyone except them. Call it on the server.
- A microphone stream is protected: `AudioAnalyzer:GetSpectrum()` returns an empty array when any input is an `AudioDeviceInput`, and `AudioRecorder` cannot record it. `PeakLevel` and `RmsLevel` are the documented way to drive a talking indicator.

Design rules:
- Never require voice. Many players are under 13, unverified, on a muted device or simply opted out. Every voice feature needs a text or ping equivalent.
- Default voice is proximity based. Team-only, radio or stage voice needs `UseAudioApi = Enabled` and your own access lists or wiring.
- Voice shares the listener with the Audio API world. Effects placed after that listener (underwater filter, reverb) also process voices.

## Code
Script in ServerScriptService. Team-only voice with the default voice setup and `UseAudioApi` enabled.
```lua
local Players = game:GetService("Players")
local Teams = game:GetService("Teams")

local function inputOf(player: Player): AudioDeviceInput?
	return player:FindFirstChildWhichIsA("AudioDeviceInput")
end

local function refreshTeam(team: Team)
	local members = team:GetPlayers()
	local ids = {}
	for _, member in members do
		table.insert(ids, member.UserId)
	end
	for _, member in members do
		local input = inputOf(member)
		if input then
			input.AccessType = Enum.AccessModifierType.Allow
			input:SetUserIdAccessList(ids)
		end
	end
end

local function refreshAll()
	for _, team in Teams:GetTeams() do
		refreshTeam(team)
	end
end

Players.PlayerAdded:Connect(function(player)
	player:GetPropertyChangedSignal("Team"):Connect(refreshAll)
	player.ChildAdded:Connect(function(child)
		if child:IsA("AudioDeviceInput") then
			refreshAll() -- the input appears some time after the player joins
		end
	end)
end)
Players.PlayerRemoving:Connect(function()
	task.defer(refreshAll)
end)
```

LocalScript: check the local player's voice status before showing voice UI.
```lua
local Players = game:GetService("Players")
local VoiceChatService = game:GetService("VoiceChatService")

local ok, enabled = pcall(function()
	return VoiceChatService:IsVoiceEnabledForUserIdAsync(Players.LocalPlayer.UserId)
end)
local hasVoice = ok and enabled
print("voice available:", hasVoice)
```

## Pitfalls
- `UseAudioApi = Automatic` is not `Enabled`. Without `Enabled`, no `AudioDeviceInput` objects exist and the team script finds nothing.
- Custom routing that wires every input to one shared output lets players hear themselves; remove the local player's own wire on their client.
- Setting `Player` or the access list on a client does not replicate.
- `IsVoiceEnabledForUserIdAsync` makes a web call. Wrap it in `pcall` and cache the answer.
- Voice cannot be tested alone in Studio. Plan a live test with two eligible accounts.
- Moderation and safety of voice are Roblox's; do not record, analyse spectra of, or transcribe other players' voice beyond what the documented APIs allow.

## Verify in Studio
Not run. Needs a published place and two voice-eligible accounts. Check: inputs appear under each `Player`, team switching updates who is heard, and the status call's result on an unverified account.

Related: [[Reference - Modular Audio API]], [[Reference - SoundService]], Checklist - Audio performance and accessibility (planned)
