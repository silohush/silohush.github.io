---
title: Pattern - Sound manager module
type: pattern
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundGroup.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, pattern, pooling, sfx, module, brain/audio]
---
# Pattern - Sound manager module

**Use when:** a game plays more than a handful of one-shot sounds and needs one place for pooling, categories, variation and voice limits.

## Key facts
- Runs on the client. The server sends gameplay events; each client decides what to play. This keeps latency low and lets every player have their own volume settings.
- Pool is keyed by asset id: a `Sound` keeps its `SoundId` for life, so replays never trigger a load.
- 2D plays parent the `Sound` to `SoundService`. 3D plays parent it to a pooled `Attachment`, either on one hidden anchored part (play at a position) or on the target part (follows it).
- Categories map to `SoundGroup`s by name ([[Reference - SoundGroup and classic SoundEffects]] creates Master, Music, SFX, UI, Ambience, Voice).
- No event bookkeeping: a voice is free when `IsPlaying` is false. That survives parts being destroyed mid-sound, where `Ended` never fires.
- Limits (starting values): 24 voices in total, 4 per definition, 40 ms between starts of the same definition.

## Code
ModuleScript `ReplicatedStorage/SoundManager`. Require it from LocalScripts only.
```lua
local ContentProvider = game:GetService("ContentProvider")
local SoundService = game:GetService("SoundService")
local Workspace = game:GetService("Workspace")

export type Def = {
	ids: { string },
	category: string,
	volume: number?, -- default 0.5
	volumeJitter: number?, -- 0.1 means plus or minus 10 percent
	speed: { number }?, -- { min, max } PlaybackSpeed
	maxVoices: number?,
	cooldown: number?,
	minDistance: number?,
	maxDistance: number?,
}
type Voice = { sound: Sound, attachment: Attachment, id: string, startedAt: number }

local DEFS: { [string]: Def } = {
	UiClick = { ids = { "rbxassetid://0" }, category = "UI", volume = 0.5, speed = { 0.98, 1.02 }, maxVoices = 2 },
	SwordHit = {
		ids = { "rbxassetid://0", "rbxassetid://0", "rbxassetid://0" },
		category = "SFX", volume = 0.8, volumeJitter = 0.1, speed = { 0.92, 1.08 },
		maxVoices = 4, cooldown = 0.04, minDistance = 8, maxDistance = 120,
	},
}

local MAX_VOICES = 24
local rng = Random.new()
local voicesById: { [string]: { Voice } } = {}
local allVoices: { Voice } = {}
local lastStart: { [string]: number } = {}
local lastIndex: { [string]: number } = {}
local groups: { [string]: SoundGroup } = {}

local anchor = Instance.new("Part")
anchor.Name = "SfxAnchor"
anchor.Anchored = true
anchor.CanCollide = false
anchor.CanQuery = false
anchor.CanTouch = false
anchor.Transparency = 1
anchor.Size = Vector3.one
anchor.Parent = Workspace

local function getGroup(category: string): SoundGroup
	local found = groups[category]
	if found then
		return found
	end
	local existing = SoundService:FindFirstChild(category, true)
	local g: SoundGroup
	if existing and existing:IsA("SoundGroup") then
		g = existing
	else
		g = Instance.new("SoundGroup")
		g.Name = category
		g.Volume = 1
		g.Parent = SoundService
	end
	groups[category] = g
	return g
end

local function newSound(id: string): Sound
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.Parent = SoundService -- a live instance always has a parent; nil means destroyed
	return sound
end

local function newAttachment(): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Parent = anchor
	return attachment
end

local function playingCount(): number
	local count = 0
	for _, voice in allVoices do
		if voice.sound.IsPlaying then
			count += 1
		end
	end
	return count
end

local function acquire(def: Def, id: string): Voice
	local list = voicesById[id]
	if not list then
		list = {}
		voicesById[id] = list
	end
	local now = os.clock()
	local oldest: Voice? = nil
	for _, voice in list do
		if voice.sound.Parent == nil then
			voice.sound = newSound(id) -- destroyed together with the part it was attached to
		end
		if voice.attachment.Parent == nil then
			voice.attachment = newAttachment()
		end
		if not voice.sound.IsPlaying and now - voice.startedAt > 0.1 then
			return voice
		end
		if not oldest or voice.startedAt < oldest.startedAt then
			oldest = voice
		end
	end
	if oldest and #list >= (def.maxVoices or 4) then
		oldest.sound:Stop() -- steal the oldest copy of the same asset
		return oldest
	end
	local voice: Voice = { sound = newSound(id), attachment = newAttachment(), id = id, startedAt = 0 }
	table.insert(list, voice)
	table.insert(allVoices, voice)
	return voice
end

local function pickId(name: string, def: Def): string
	local n = #def.ids
	local index = 1
	local last = lastIndex[name]
	if n > 1 and last then
		index = rng:NextInteger(1, n - 1)
		if index >= last then
			index += 1 -- never the same variant twice in a row
		end
	elseif n > 1 then
		index = rng:NextInteger(1, n)
	end
	lastIndex[name] = index
	return def.ids[index]
end

local function start(name: string, part: BasePart?, position: Vector3?): Sound?
	local def = DEFS[name]
	if not def then
		warn("SoundManager: unknown sound", name)
		return nil
	end
	local now = os.clock()
	local last = lastStart[name]
	if last and def.cooldown and now - last < def.cooldown then
		return nil
	end
	if def.category ~= "UI" and playingCount() >= MAX_VOICES then
		return nil -- drop instead of piling up; UI always plays
	end
	local voice = acquire(def, pickId(name, def))
	local sound = voice.sound
	if position then
		voice.attachment.Parent = anchor
		voice.attachment.WorldPosition = position
		sound.Parent = voice.attachment
	elseif part then
		voice.attachment.Parent = part
		voice.attachment.Position = Vector3.zero
		sound.Parent = voice.attachment
	else
		sound.Parent = SoundService
	end
	local volume = def.volume or 0.5
	local jitter = def.volumeJitter or 0
	sound.Volume = volume * (1 + rng:NextNumber(-jitter, jitter))
	local speed = def.speed
	sound.PlaybackSpeed = if speed then rng:NextNumber(speed[1], speed[2]) else 1
	sound.RollOffMinDistance = def.minDistance or 10
	sound.RollOffMaxDistance = def.maxDistance or 150
	sound.SoundGroup = getGroup(def.category)
	sound.TimePosition = 0
	sound:Play()
	voice.startedAt = now
	lastStart[name] = now
	return sound
end

local SoundManager = {}

function SoundManager.play(name: string): Sound?
	return start(name, nil, nil)
end

function SoundManager.playAt(name: string, position: Vector3): Sound?
	return start(name, nil, position)
end

function SoundManager.playOn(name: string, part: BasePart): Sound?
	return start(name, part, nil)
end

function SoundManager.setVolume(category: string, volume: number)
	getGroup(category).Volume = math.clamp(volume, 0, 2)
end

-- Yields. Creates one voice per asset and waits for the downloads.
function SoundManager.preload()
	local sounds = {}
	for _, def in DEFS do
		for _, id in def.ids do
			table.insert(sounds, acquire(def, id).sound)
		end
	end
	ContentProvider:PreloadAsync(sounds)
end

return SoundManager
```

Usage from a LocalScript: `SoundManager.preload()` once inside `task.spawn`, then `SoundManager.playAt("SwordHit", hitPosition)` in the handler of the server's hit remote.

## Pitfalls
- Requiring this on the server creates server-side sounds that replicate to everyone. Guard with `RunService:IsClient()` if the module might be required from shared code.
- The returned `Sound` is pooled. Do not destroy it, connect permanent events to it or keep a reference past its end.
- `FindFirstChild(category, true)` matches any descendant with that name. Keep group names unique under `SoundService`.
- Voices attached to a part are destroyed with it; the next `acquire` rebuilds them. The sound is cut off at that moment, so play death and destruction sounds with `playAt`, not `playOn`.
- The 0.1 s guard assumes a sound reports `IsPlaying` within 100 ms of `Play()`. If an unloaded sound is reused early, raise it or preload.
- Never let a remote argument choose an arbitrary asset id; send a definition name and validate it (see [[Secure remotes checklist]]).

## Verify in Studio
Not run in Studio. Static checks only: the code compiles with `luau-compile` and passes `Tools/api.py check`. First run: confirm stealing under rapid fire, that `playOn` follows a moving part, and that the voice count stays under the cap in the Developer Console memory and sound stats.

Related: [[Technique - Sound variation without more assets]], Checklist - Audio performance and accessibility (planned), [[Reference - Sound instance]], [[Sound design checklist]]
