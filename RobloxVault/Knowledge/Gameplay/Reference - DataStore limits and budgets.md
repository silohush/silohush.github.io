---
title: Reference - DataStore limits and budgets
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/error-codes-and-limits.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/versioning-listing-and-caching.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/best-practices.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/DataStoreService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GlobalDataStore.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/DataStore.yaml]
tags: [datastore, limits, budgets, persistence, brain/gameplay]
---
# Reference - DataStore limits and budgets

**Use when:** sizing save data, choosing an autosave interval, or reading a throttle error.

## Key facts

### Sizes
- Data store name, key name, scope: **50 characters** each.
- Value: **4,194,304 characters per key** after serialisation (JSON). Measure with `HttpService:JSONEncode(value)`.
- User metadata: key name 50, value 250, all pairs together 300 characters.
- Strings must be valid UTF-8. Do not store `inf`, `-inf` or `nan`. A table with numeric keys and length 0 gets string keys.
- Storage quota per game: `500 MB + 1 MB x lifetime users`, measured on the compressed latest version of each key. Do not pre-compress.

### Request budgets (requests per minute)
Per server, defaults (`numPlayers` = players in that server):

| Type (`Enum.DataStoreRequestType`) | Calls | Standard | Ordered |
|---|---|---|---|
| `StandardRead` / `OrderedRead` | `GetAsync`, `GetVersionAsync`, `GetVersionAtTimeAsync`, read half of `UpdateAsync`; ordered also `BatchGetAsync` | 60 + numPlayers x 40 | 60 + numPlayers x 40 |
| `StandardWrite` / `OrderedWrite` | `SetAsync`, `IncrementAsync`, write half of `UpdateAsync` | 60 + numPlayers x 40 | 30 + numPlayers x 5 |
| `StandardList` / `OrderedList` | `ListDataStoresAsync`, `ListKeysAsync`, `ListVersionsAsync`; ordered: `GetSortedAsync` | 5 + numPlayers x 2 | 5 + numPlayers x 2 |
| `StandardRemove` / `OrderedRemove` | `RemoveAsync` | 60 + numPlayers x 40 | 30 + numPlayers x 5 |

Per experience, shared with Open Cloud (`concurrentUsers` = whole game): read `300 + CCU x 40`, write `300 + CCU x 20`, list `300 + CCU x 2`, remove `300 + CCU x 40`, the same for ordered stores.

- `UpdateAsync` spends one read **and** one write.
- A new server gets a one-time startup burst of extra budget.
- `DataStoreService:GetRequestBudgetForRequestType(type)` returns what this server can still send. `SetRateLimitForRequestType(type, baseLimit, perPlayerLimit)` lowers a server's share (call once at start; cannot exceed the defaults).
- Studio Run mode uses separate, possibly lower, static limits.

### Throttling
- Over budget, requests wait in one of four queues (set, ordered set, get, ordered get) of **30 requests** each; the call keeps yielding. A full queue drops the request with error 301 to 306.
- Per key throughput, across all servers, over the last 60 seconds: **25 MB read, 4 MB write**; each request rounds up to the next KB. Exceeding gives `KeyThrottled` or `DatastoreThrottled`.
- `GetAsync` caches each key locally for **4 seconds**; cached reads cost no budget. Pass a `DataStoreGetOptions` with `UseCache = false` for a verification read.
- A failed write means "no success response", not "nothing was written". Re-read without cache before refunding or retrying something non-idempotent.

### Versioning, metadata, listing
- The first write to a key in each UTC hour creates a version; later writes in the same hour overwrite it. Old versions expire 30 days after being superseded; the latest never expires.
- `DataStore:ListVersionsAsync(key, sortDirection, minDate, maxDate, pageSize)`, `GetVersionAsync(key, version)`, `GetVersionAtTimeAsync(key, timestampMillis)`. `RemoveVersionAsync` is deprecated.
- `GetAsync`, `UpdateAsync`, `IncrementAsync`, `RemoveAsync` return `(value, DataStoreKeyInfo)`: `.Version`, `.CreatedTime`, `.UpdatedTime` (milliseconds), `:GetUserIds()`, `:GetMetadata()`.
- `SetAsync(key, value, userIds, DataStoreSetOptions)`; the `UpdateAsync` callback receives `(value, keyInfo)` and returns `value, userIds, metadata`. Return user ids and metadata on **every** write or they are lost.
- `DataStore:ListKeysAsync(prefix, pageSize, cursor, excludeDeleted)` returns `DataStoreKeyPages`; items have `.KeyName`. Listing is not cached and uses the small List budget.
- Scopes are legacy; for new games use key prefixes such as `User_123/Profile/Mage`.
- `OrderedDataStore` has no versions or metadata and stores integers only.

## Code

```lua
-- Script in ServerScriptService: budget-aware write and a listing loop
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")

local store = DataStoreService:GetDataStore("PlayerData")

local function waitForBudget(requestType: Enum.DataStoreRequestType)
	while DataStoreService:GetRequestBudgetForRequestType(requestType) < 1 do
		task.wait(1)
	end
end

local function sizeOf(value: any): number
	return #HttpService:JSONEncode(value) -- compare against 4,194,304
end

local function listKeys(prefix: string): { string }
	local names = {}
	waitForBudget(Enum.DataStoreRequestType.StandardList)
	local pages = store:ListKeysAsync(prefix, 100)
	while true do
		for _, key in pages:GetCurrentPage() do
			table.insert(names, key.KeyName)
		end
		if pages.IsFinished then
			break
		end
		waitForBudget(Enum.DataStoreRequestType.StandardList)
		pages:AdvanceToNextPageAsync()
	end
	return names
end

local function readFresh(key: string)
	local options = Instance.new("DataStoreGetOptions")
	options.UseCache = false
	return store:GetAsync(key, options)
end
```

## Pitfalls
- Old numbers are wrong. The docs no longer list `60 + numPlayers x 10` or a 6 second same-key write cooldown; use the table above and the per-key MB throughput rule.
- The `UpdateAsync` callback must not yield, and can run more than once when another server wrote in between.
- One key per player is the documented default. Split only when a part nears 4 MB or has a different access pattern; keys that must change together stay together.
- Autosaving every server on the same schedule creates spikes; add a random offset per server or player.
- Data stores only work from server scripts; Studio needs "Enable Studio Access to API Services" (error 403 otherwise).

## Verify in Studio
Not run. On first use print `GetRequestBudgetForRequestType` for `StandardRead` and `StandardWrite` at server start and after a save burst to see the real numbers, and log `sizeOf(profile)` for a heavy account.

Related: [[DataStore safety checklist]], [[Pattern - Player data module with session locking]], [[Reference - OrderedDataStore and global leaderboard]]
