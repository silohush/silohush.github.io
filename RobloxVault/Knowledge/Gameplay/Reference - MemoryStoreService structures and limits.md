---
title: Reference - MemoryStoreService structures and limits
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/memory-stores/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/memory-stores/sorted-map.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/memory-stores/queue.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/memory-stores/hash-map.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MemoryStoreService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MemoryStoreSortedMap.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MemoryStoreQueue.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MemoryStoreHashMap.yaml]
tags: [memorystore, matchmaking, cross-server, limits, brain/gameplay]
---
# Reference - MemoryStoreService structures and limits

**Use when:** servers must share fast-changing, short-lived state: matchmaking queues, cross-server cooldowns, live event counters, server lists, auction bids. Not for anything that must survive (use data stores).

## Key facts

| Structure | Get it | Methods | Use |
|---|---|---|---|
| Hash map | `GetHashMap(name)` | `GetAsync(key)`, `SetAsync(key, value, expiration)`, `UpdateAsync(key, fn, expiration)`, `RemoveAsync(key)`, `ListItemsAsync(count)` | keyed lookups, cooldowns, caches |
| Sorted map | `GetSortedMap(name)` | `GetAsync`, `SetAsync(key, value, expiration, sortKey?)`, `UpdateAsync(key, fn, expiration)`, `RemoveAsync`, `GetRangeAsync(direction, count, exclusiveLowerBound?, exclusiveUpperBound?)`, `GetSizeAsync()` | live leaderboards, server browser |
| Queue | `GetQueue(name, invisibilityTimeout = 30)` | `AddAsync(value, expiration, priority = 0)`, `ReadAsync(count, allOrNothing = false, waitTimeout = -1)`, `RemoveAsync(id)`, `GetSizeAsync(excludeInvisible)` | matchmaking, work queues |

- **Expiration is required on every write**, in seconds, maximum **3,888,000 (45 days)**. Use the shortest value that works; expiry is the only automatic cleanup.
- Sizes: key 128 characters, value 32 KB, sort key 128 characters (hash map and sorted map). One sorted map or queue: at most 1,000,000 items and 100 MB.
- Memory quota for the whole game: `64 KB + 1.2 KB x users`. Over it, writes that add memory fail (`TotalMemoryOverLimit`).
- Request quota for the whole game: `1000 + 120 x concurrent users` request units per minute. One unit per call except: `GetRangeAsync` and queue `ReadAsync` cost one unit per returned item (minimum one); `ReadAsync` adds one unit per 2 s of waiting; hash map `UpdateAsync` costs at least two; `ListItemsAsync` costs partitions scanned plus items returned.
- Per-partition throttling starts around 30,000 units per minute (an estimate, can change). A sorted map or a queue lives on one partition; a hash map spreads over many, so prefer hash maps when order is not needed. Hash map per-key limits are about 5,000 writes and 15,000 reads per minute.
- `GetRangeAsync` count maximum 200; `ReadAsync` count maximum 100. Bounds are tables `{ key = string, sortKey = any }`. Sort order: numeric sort keys, then string sort keys, then items without a sort key, ties by key.
- `UpdateAsync(key, fn, expiration)`: `fn(oldValue)` (sorted map: `fn(oldValue, oldSortKey)` returning `value, sortKey`) returns the new value or `nil` to cancel; it is re-run on conflict.
- Queue reads do not delete. Items turn invisible for the invisibility timeout; call `RemoveAsync(id)` with the id returned by `ReadAsync` before it ends, or they reappear.
- Studio and live data are isolated from each other.

## Code

```lua
-- Script in ServerScriptService
local MemoryStoreService = game:GetService("MemoryStoreService")
local Players = game:GetService("Players")

-- 1) Cross-server cooldown: one global boss spawn per 10 minutes
local cooldowns = MemoryStoreService:GetHashMap("Cooldowns")

local function tryClaim(name: string, seconds: number): boolean
	local claimed = false
	local ok, err = pcall(function()
		cooldowns:UpdateAsync(name, function(old)
			if old ~= nil then
				claimed = false
				return nil -- someone holds it: cancel
			end
			claimed = true
			return game.JobId
		end, seconds)
	end)
	if not ok then
		warn("[Cooldown]", err)
		return false -- fail closed
	end
	return claimed
end

-- 2) Matchmaking: lobby servers enqueue, one loop per server forms groups
local queue = MemoryStoreService:GetQueue("Match_1v1", 30)
local MATCH_SIZE = 2

local function enqueue(player: Player)
	pcall(function()
		queue:AddAsync({ userId = player.UserId, job = game.JobId }, 120, 0) -- expires after 2 min
	end)
end

local function matchLoop(onMatch: (entries: { any }) -> boolean)
	while true do
		local ok, entries, id = pcall(function()
			return queue:ReadAsync(MATCH_SIZE, true, 10) -- all or nothing, wait up to 10 s
		end)
		if ok and entries and #entries == MATCH_SIZE then
			if onMatch(entries) then
				pcall(function()
					queue:RemoveAsync(id)
				end)
			end -- not removed: the items reappear after the invisibility timeout
		elseif not ok then
			task.wait(2 + math.random() * 2) -- backoff
		end
	end
end

-- 3) Live cross-server leaderboard
local live = MemoryStoreService:GetSortedMap("EventScore")

local function report(player: Player, score: number)
	pcall(function()
		live:SetAsync(tostring(player.UserId), player.DisplayName, 3600, score)
	end)
end

local function top(count: number): { any }
	local ok, items = pcall(function()
		return live:GetRangeAsync(Enum.SortDirection.Descending, math.min(count, 200))
	end)
	return if ok then items else {} -- items: { key, value, sortKey }
end
```

## Pitfalls
- No expiration discipline fills the quota, after which every memory-adding write in the game fails. Delete processed items and keep TTLs short.
- A matched group whose players sit on different servers still needs a way to reach them: publish the match over [[Reference - MessagingService and cross-server announcements]] or have each server poll a hash map entry for its own players.
- `ReadAsync` with a long `waitTimeout` in a loop on every server burns one unit per 2 s per server. Run the match loop only on servers that have queued players.
- Players who leave stay in the queue until expiry; validate each entry before teleporting.
- Every call can throw (throttled, conflict, internal). Wrap in `pcall` and back off 2, 4, 8 s.
- Values are copies; storing instances or functions does not work.

## Verify in Studio
Not run. Memory stores work in Studio with API access but use separate test data. Check `ReadAsync` return shape and that an unremoved read reappears after 30 s.

Related: [[Reference - MessagingService and cross-server announcements]], [[Reference - TeleportService and reserved servers]], [[Reference - DataStore limits and budgets]]
