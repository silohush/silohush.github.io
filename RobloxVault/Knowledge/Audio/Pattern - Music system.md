---
title: Pattern - Music system
type: pattern
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundGroup.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, music, pattern, crossfade, settings, brain/audio]
---
# Pattern - Music system

**Use when:** the game needs background music with a shuffled playlist, zone tracks, crossfades, ducking under stingers and a mute setting that persists.

## Key facts
- Music is 2D and client-side: two `Sound` decks under `SoundService`, crossfaded with `TweenService`.
- Equal-power crossfade: fade in with `Sine`/`Out` and fade out with `Sine`/`In`. The two curves are sin and cos, so the summed power stays constant and there is no dip in the middle.
- Two nested groups: `Music` (the player's volume or mute) with a child `MusicDuck` (ducking). Nested group volumes multiply, so ducking never fights the setting.
- A second tween on the same property cancels the first, so a new crossfade can interrupt an old one safely. The old tween then completes with a cancelled state, which the code ignores.
- `Ended` fires only on a natural end of a non-looped sound: playlist tracks are not looped, zone tracks are.
- The mute flag lives on the player as an attribute set by the server; the client asks to change it through a validated remote.
- Starting values: track volume 0.5, crossfade 2 s, duck to 0.35 in 0.08 s, release 0.6 s.

## Code
ModuleScript `ReplicatedStorage/MusicController`, required by one LocalScript in StarterPlayerScripts that calls `MusicController.start()`.
```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local PLAYLIST = { "rbxassetid://0", "rbxassetid://0", "rbxassetid://0" }
local ZONE_TRACKS = { Cave = "rbxassetid://0", Boss = "rbxassetid://0" }
local TRACK_VOLUME = 0.5
local FADE = 2

local player = Players.LocalPlayer
local settingRemote = ReplicatedStorage:WaitForChild("SetAudioSetting") :: RemoteEvent
local rng = Random.new()

local function ensureGroup(name: string, parent: Instance): SoundGroup
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA("SoundGroup") then
		return existing
	end
	local g = Instance.new("SoundGroup")
	g.Name = name
	g.Volume = 1
	g.Parent = parent
	return g
end

local musicGroup = ensureGroup("Music", SoundService:FindFirstChild("Master") or SoundService)
local duckGroup = ensureGroup("MusicDuck", musicGroup)

local function newDeck(name: string): Sound
	local deck = Instance.new("Sound")
	deck.Name = name
	deck.Volume = 0
	deck.SoundGroup = duckGroup
	deck.Parent = SoundService
	return deck
end

local decks = { newDeck("MusicDeckA"), newDeck("MusicDeckB") }
local active = 1
local currentId: string? = nil
local zone: string? = nil
local bag: { string } = {}
local userVolume = 1
local duckToken = 0

local function fade(sound: Instance, volume: number, seconds: number, direction: Enum.EasingDirection): Tween
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, direction)
	local tween = TweenService:Create(sound, info, { Volume = volume })
	tween:Play()
	return tween
end

local function crossfadeTo(id: string, looped: boolean)
	if id == currentId then
		return
	end
	currentId = id
	local old = decks[active]
	active = 3 - active
	local new = decks[active]
	new.SoundId = id
	new.Looped = looped
	new.Volume = 0
	new.TimePosition = 0
	new:Play()
	fade(new, TRACK_VOLUME, FADE, Enum.EasingDirection.Out)
	local out = fade(old, 0, FADE, Enum.EasingDirection.In)
	out.Completed:Once(function(state)
		if state == Enum.PlaybackState.Completed and decks[active] ~= old then
			old:Stop()
		end
	end)
end

local function nextFromPlaylist()
	if #bag == 0 then
		bag = table.clone(PLAYLIST)
		for i = #bag, 2, -1 do
			local j = rng:NextInteger(1, i)
			bag[i], bag[j] = bag[j], bag[i]
		end
		if #bag > 1 and bag[#bag] == currentId then
			bag[1], bag[#bag] = bag[#bag], bag[1] -- do not repeat across a reshuffle
		end
	end
	local id = table.remove(bag) :: string
	currentId = nil -- allow the same asset again when the playlist has one entry
	crossfadeTo(id, false)
end

local MusicController = {}

function MusicController.setZone(name: string?)
	if name == zone then
		return
	end
	zone = name
	local track = name and ZONE_TRACKS[name]
	if track then
		crossfadeTo(track, true)
	else
		nextFromPlaylist()
	end
end

-- Lower the music for `hold` seconds, for example under a stinger or dialogue line.
function MusicController.duck(depth: number, hold: number)
	duckToken += 1
	local token = duckToken
	fade(duckGroup, depth, 0.08, Enum.EasingDirection.Out)
	task.delay(hold, function()
		if token == duckToken then
			fade(duckGroup, 1, 0.6, Enum.EasingDirection.InOut)
		end
	end)
end

function MusicController.playStinger(stinger: Sound)
	local length = if stinger.IsLoaded and stinger.TimeLength > 0 then stinger.TimeLength else 2
	MusicController.duck(0.35, length)
	stinger.TimePosition = 0
	stinger:Play()
end

local function applyMuted(muted: boolean)
	musicGroup.Volume = if muted then 0 else userVolume
end

function MusicController.setMuted(muted: boolean)
	applyMuted(muted) -- instant local response
	settingRemote:FireServer("MusicMuted", muted)
end

function MusicController.start()
	applyMuted(player:GetAttribute("MusicMuted") == true)
	player:GetAttributeChangedSignal("MusicMuted"):Connect(function()
		applyMuted(player:GetAttribute("MusicMuted") == true)
	end)
	for _, deck in decks do
		deck.Ended:Connect(function()
			if deck == decks[active] and not (zone and ZONE_TRACKS[zone]) then
				nextFromPlaylist()
			end
		end)
	end
	nextFromPlaylist()
end

return MusicController
```

Script in ServerScriptService. Owns the saved value.
```lua
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local store = DataStoreService:GetDataStore("AudioSettings_v1")
local remote = Instance.new("RemoteEvent")
remote.Name = "SetAudioSetting"
remote.Parent = ReplicatedStorage

local lastChange: { [Player]: number } = {}

Players.PlayerAdded:Connect(function(player)
	local ok, saved = pcall(function()
		return store:GetAsync(`u{player.UserId}`)
	end)
	player:SetAttribute("MusicMuted", ok and type(saved) == "table" and saved.musicMuted == true)
end)

remote.OnServerEvent:Connect(function(player, key, value)
	if key ~= "MusicMuted" or type(value) ~= "boolean" then
		return
	end
	local now = os.clock()
	if now - (lastChange[player] or 0) < 0.5 then
		return -- rate limit
	end
	lastChange[player] = now
	player:SetAttribute("MusicMuted", value)
end)

Players.PlayerRemoving:Connect(function(player)
	lastChange[player] = nil
	pcall(function()
		store:SetAsync(`u{player.UserId}`, { musicMuted = player:GetAttribute("MusicMuted") == true })
	end)
end)
```

## Pitfalls
- The crossfade starts when the old track ends, so there is a short gap-free handover but no overlap. For an overlap, poll `TimePosition` and call `nextFromPlaylist()` when `TimeLength - TimePosition < FADE`.
- A track that is not loaded starts late and the fade-in plays over silence. Wait for `IsLoaded` on the new deck when exact timing matters.
- Zone changes at a border flip back and forth. Add hysteresis in the zone detector (see [[Recipe - Ambience beds and zones]]).
- Fold the settings into the game's main player profile instead of a second DataStore key when one exists; follow [[DataStore safety checklist]] and [[Secure remotes checklist]]. The server sample has no retry and no `BindToClose` save.
- A player who joins before the attribute is set hears music for a moment. Set the attribute before the character spawns, or start music only after it is non-nil.

## Verify in Studio
Not run in Studio. Static checks only (`luau-compile`, `Tools/api.py check`). First run: listen for level dips during the crossfade, confirm ducking recovers after overlapping stingers, and confirm the mute flag survives a rejoin.

Related: [[Technique - Adaptive music layers]], [[Technique - Ducking and sidechain]], [[TweenService and easing - reference]], [[Reference - Loudness targets and mix levels]]
