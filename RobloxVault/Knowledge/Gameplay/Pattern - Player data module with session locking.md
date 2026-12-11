---
title: Pattern - Player data module with session locking
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/player-data-purchasing.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/best-practices.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/error-codes-and-limits.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GlobalDataStore.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/DataModel.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [datastore, session-lock, persistence, migration, brain/gameplay]
---
# Pattern - Player data module with session locking

**Use when:** a game saves anything per player. This is the full module behind [[DataStore safety checklist]].

## Key facts
- One key per player (`User_<UserId>`) in one store. The stored record is `{ schema, data, lock }`.
- **Session lock:** the load is a single `UpdateAsync` that reads the record and writes `lock = { job = game.JobId, at = os.time() }` in the same atomic call. A second server that finds a fresh foreign lock returns `nil` from the callback (write cancelled) and retries later. Without this, a slow final save on server A plus a fast rejoin on server B duplicates or rolls back items.
- Every later save re-checks the lock. If the lock is gone or belongs to another job, this server stops writing and drops the session.
- The lock expires (`LOCK_TTL`) so a crashed server cannot lock a player out forever. Autosave refreshes it, so `AUTOSAVE` must be well below `LOCK_TTL`. The official sample autosaves every 180 s.
- The `UpdateAsync` callback cannot yield and may run several times; it must be a pure function of its input.
- `BindToClose` functions run in parallel and the server waits at most **30 seconds** for all of them, so final saves run in parallel too.
- Never save a session that failed to load. Writing defaults over a real record is the classic wipe.
- Return `{ userId }` as the second value on every write so the key stays tagged for data-erasure requests.

## Code

```lua
-- ModuleScript: ServerScriptService/PlayerData
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

local STORE = DataStoreService:GetDataStore("PlayerData")
local SCHEMA = 3
local LOCK_TTL = 600 -- seconds a foreign lock is respected (starting value)
local AUTOSAVE = 180 -- seconds between saves per player, must be < LOCK_TTL
local LOAD_ATTEMPTS = 6 -- 6 tries, 5 s apart, before the player is kicked
local JOB = if game.JobId ~= "" then game.JobId else "studio"

local DEFAULTS = {
	coins = 0,
	gems = 0,
	inventory = {},
	receipts = {},
	stats = { rebirths = 0 },
}

-- MIGRATIONS[n] upgrades data from schema n to n + 1. Never delete old steps.
local MIGRATIONS = {
	[1] = function(data)
		data.gems = data.gems or 0
	end,
	[2] = function(data)
		data.stats = data.stats or { rebirths = data.rebirths or 0 }
		data.rebirths = nil
	end,
}

type Session = { key: string, data: any, nextSave: number, saving: boolean }
local sessions: { [Player]: Session } = {}
local PlayerData = {}

local function deepCopy(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local copy = {}
	for k, v in value do
		copy[k] = deepCopy(v)
	end
	return copy
end

local function reconcile(data: any, defaults: any)
	for k, v in defaults do
		if data[k] == nil then
			data[k] = deepCopy(v)
		elseif type(v) == "table" and type(data[k]) == "table" and next(v) ~= nil then
			reconcile(data[k], v)
		end
	end
end

-- Pure: decides what a load writes. Returns nil plus a reason to cancel.
local function transformLoad(stored: any, now: number): (any, string)
	if stored and stored.lock and stored.lock.job ~= JOB and now - stored.lock.at < LOCK_TTL then
		return nil, "locked"
	end
	local record = stored or { schema = SCHEMA, data = deepCopy(DEFAULTS) }
	if record.schema > SCHEMA then
		return nil, "newer-schema" -- an old server must not touch newer data
	end
	while record.schema < SCHEMA do
		MIGRATIONS[record.schema](record.data)
		record.schema += 1
	end
	reconcile(record.data, DEFAULTS)
	record.lock = { job = JOB, at = now }
	return record, "ok"
end

-- Pure: decides what a save writes. Returns nil when the lock was lost.
local function transformSave(stored: any, data: any, now: number, release: boolean): any
	if not stored or not stored.lock or stored.lock.job ~= JOB then
		return nil
	end
	return {
		schema = SCHEMA,
		data = data,
		lock = if release then nil else { job = JOB, at = now },
	}
end

local function withRetry(attempts: number, fn: () -> ()): boolean
	local delay = 1
	for attempt = 1, attempts do
		local ok, err = pcall(fn)
		if ok then
			return true
		end
		warn(`[PlayerData] attempt {attempt} failed: {err}`)
		if attempt < attempts then
			task.wait(delay + math.random()) -- backoff with jitter
			delay = math.min(delay * 2, 16)
		end
	end
	return false
end

function PlayerData.load(player: Player): any?
	local key = "User_" .. player.UserId
	for _ = 1, LOAD_ATTEMPTS do
		local accepted, reason = nil, "error"
		local ok = withRetry(3, function()
			STORE:UpdateAsync(key, function(stored)
				accepted, reason = transformLoad(stored, os.time())
				if not accepted then
					return nil
				end
				return accepted, { player.UserId }
			end)
		end)
		if not player:IsDescendantOf(Players) then
			if ok and accepted then -- left while loading: give the lock back
				sessions[player] = { key = key, data = accepted.data, nextSave = 0, saving = false }
				PlayerData.release(player)
			end
			return nil
		end
		if ok and accepted then
			sessions[player] = {
				key = key,
				data = accepted.data,
				nextSave = os.clock() + AUTOSAVE * (0.5 + math.random()), -- stagger
				saving = false,
			}
			return accepted.data
		end
		if reason == "newer-schema" then
			break
		end
		task.wait(5)
	end
	player:Kick("Your data could not be loaded, or is still in use by another server. Please rejoin in a minute.")
	return nil
end

local function save(player: Player, release: boolean): boolean
	local session = sessions[player]
	if not session then
		return false
	end
	while session.saving do -- one write at a time per key, in order
		task.wait()
	end
	if sessions[player] ~= session then
		return false
	end
	session.saving = true
	local lost = false
	local ok = withRetry(4, function()
		STORE:UpdateAsync(session.key, function(stored)
			local record = transformSave(stored, session.data, os.time(), release)
			lost = record == nil
			if not record then
				return nil
			end
			return record, { player.UserId }
		end)
	end)
	session.saving = false
	session.nextSave = os.clock() + AUTOSAVE
	if lost then
		sessions[player] = nil
		player:Kick("Your data was opened on another server. Progress since the last save here was not kept.")
		return false
	end
	return ok
end

function PlayerData.get(player: Player): any?
	local session = sessions[player]
	return session and session.data
end

function PlayerData.saveNow(player: Player): boolean -- use after purchases
	return save(player, false)
end

function PlayerData.release(player: Player)
	save(player, true)
	sessions[player] = nil
end

function PlayerData.start()
	Players.PlayerAdded:Connect(PlayerData.load)
	for _, player in Players:GetPlayers() do
		task.spawn(PlayerData.load, player)
	end
	Players.PlayerRemoving:Connect(PlayerData.release)

	task.spawn(function()
		while true do
			task.wait(5)
			local now = os.clock()
			for player, session in sessions do
				if now >= session.nextSave and not session.saving then
					task.spawn(save, player, false)
				end
			end
		end
	end)

	game:BindToClose(function()
		local pending = 0
		for player in sessions do
			pending += 1
			task.spawn(function()
				PlayerData.release(player)
				pending -= 1
			end)
		end
		while pending > 0 do
			task.wait()
		end
	end)
end

PlayerData._transformLoad = transformLoad -- exposed for tests
PlayerData._transformSave = transformSave
return PlayerData
```

```lua
-- Script in ServerScriptService
local PlayerData = require(script.Parent.PlayerData)
PlayerData.start()
```

## Pitfalls
- `PlayerData.get` returns `nil` until the load finishes. Every caller must handle that; do not create leaderstats from defaults and save them back.
- Session data is a plain Luau table on the server. Do not mirror it into Instances that the client can edit, and never accept a whole data table from a client.
- `os.time()` differs slightly between servers; `LOCK_TTL` of minutes makes that irrelevant. Do not shorten it to seconds.
- A forced lock steal (ignoring a fresh lock) is what duplicates items in trading games. Wait and kick instead.
- Adding a schema step without bumping `SCHEMA`, or editing an old step, corrupts old accounts. Test a stored v1 record against current code.
- During a rolling update, old servers meet records already migrated by new servers: the `newer-schema` branch refuses instead of downgrading.
- A stolen lock means the other server loaded data from the last save; whatever this server held since then is discarded. That is the price of an expired lock, and the reason `AUTOSAVE` refreshes it.

## Verify in Studio
Not run in Studio. The two pure transforms were run in standalone Luau: fresh load, foreign fresh lock refused, expired lock taken over, v1 record migrated to v3, save refused after another job took the lock, release clears the lock. Still to check in Studio with API access on: join, change a value, leave, rejoin; start a two-player test and confirm `BindToClose` saves both within 30 s; confirm the kick message appears when a record is hand-edited to a foreign lock.

Related: [[DataStore safety checklist]], [[Reference - DataStore limits and budgets]], Pattern - Soft shutdown and server updates (planned), [[Reference - Developer products and ProcessReceipt]]
