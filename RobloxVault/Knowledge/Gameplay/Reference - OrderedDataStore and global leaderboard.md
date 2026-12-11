---
title: Reference - OrderedDataStore and global leaderboard
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/OrderedDataStore.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GlobalDataStore.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/error-codes-and-limits.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/players/leaderboards.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UserService.yaml]
tags: [datastore, leaderboard, ordered, caching, brain/gameplay]
---
# Reference - OrderedDataStore and global leaderboard

**Use when:** showing a top-N board across all servers.

## Key facts
- `DataStoreService:GetOrderedDataStore(name, scope?)`. Values must be **integers**. No versioning, no metadata, no `userIds` argument; `DataStoreKeyInfo` is always `nil`.
- `GetSortedAsync(ascending, pagesize, minValue?, maxValue?)` returns `DataStorePages`. Page size 1 to 100; min and max must be integers and max >= min (errors 106, 107). Each entry is `{ key = string, value = number }`. `pages.IsFinished`, `pages:GetCurrentPage()`, `pages:AdvanceToNextPageAsync()`.
- `BatchGetAsync(keys)` reads up to 100 keys at once (ordered stores only) and returns `{ [key] = { value = n } }`; missing keys are omitted; costs one read per key.
- Per-server budgets per minute: list (`GetSortedAsync` and each page advance) `5 + numPlayers x 2`; write `30 + numPlayers x 5`; read `60 + numPlayers x 40`. The list budget is the tight one.
- Cadence (starting values): refresh the board every 90 to 120 s with jitter, one page of up to 100; write a player's score on leave and at most once every 2 to 5 minutes when it changed. Never write on every stat change.
- Names: `UserService:GetUserInfosByUserIdsAsync({ userId, ... })` returns an array of `{ Id, Username, DisplayName, ... }` in arbitrary order, fewer entries for invalid ids, limited to 250 results per minute. Cache per user id for the server's lifetime.
- Seasonal boards: put the period in the store name (`Weekly_2026_50`). Old stores can be deleted later; keys never need resetting.
- Built-in option: the PlayerList has **Friends** and **Global** views fed by one ordered data store registered in Creator Hub. Requirements: one numeric score per player, key is the user id or a consistent format containing it, written by your server code. Only one registered board is active at a time.

## Code

```lua
-- Script in ServerScriptService: global top 50 with cached names
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local UserService = game:GetService("UserService")

local board = DataStoreService:GetOrderedDataStore("TotalCoins_v1")
local TOP = 50
local REFRESH = 100 -- seconds (starting value)
local WRITE_INTERVAL = 180

local nameCache: { [number]: string } = {}
local lastWritten: { [Player]: { score: number, at: number } } = {}
local current: { { userId: number, name: string, score: number } } = {}

local function getScore(player: Player): number
	local stats = player:FindFirstChild("leaderstats")
	local coins = stats and stats:FindFirstChild("Coins")
	return if coins then math.floor(coins.Value) else 0
end

local function writeScore(player: Player, force: boolean)
	local score = getScore(player)
	local last = lastWritten[player]
	if last and last.score == score then
		return
	end
	if last and not force and os.clock() - last.at < WRITE_INTERVAL then
		return
	end
	local ok, err = pcall(function()
		board:SetAsync(tostring(player.UserId), score)
	end)
	if ok then
		lastWritten[player] = { score = score, at = os.clock() }
	else
		warn("[Leaderboard] write failed:", err)
	end
end

local function resolveNames(userIds: { number })
	local missing = {}
	for _, id in userIds do
		if not nameCache[id] then
			table.insert(missing, id)
		end
	end
	if #missing == 0 then
		return
	end
	local ok, infos = pcall(function()
		return UserService:GetUserInfosByUserIdsAsync(missing)
	end)
	if ok then
		for _, info in infos do
			nameCache[info.Id] = info.DisplayName
		end
	end
end

local function refresh()
	local ok, pages = pcall(function()
		return board:GetSortedAsync(false, TOP) -- false = descending
	end)
	if not ok then
		warn("[Leaderboard] read failed:", pages)
		return -- keep showing the previous board
	end
	local ids, rows = {}, {}
	for _, entry in pages:GetCurrentPage() do
		local userId = tonumber(entry.key)
		if userId then
			table.insert(ids, userId)
			table.insert(rows, { userId = userId, name = "", score = entry.value })
		end
	end
	resolveNames(ids)
	for _, row in rows do
		row.name = nameCache[row.userId] or ("User " .. row.userId)
	end
	current = rows
	-- publish `current` to clients here (one RemoteEvent, or attributes on a board model)
end

Players.PlayerRemoving:Connect(function(player)
	writeScore(player, true)
	lastWritten[player] = nil
end)

task.spawn(function()
	task.wait(math.random() * 30) -- stagger servers
	while true do
		for _, player in Players:GetPlayers() do
			task.spawn(writeScore, player, false)
		end
		refresh()
		task.wait(REFRESH + math.random() * 20)
	end
end)
```

## Pitfalls
- Scores above 2^53 lose integer precision and exponential-economy values overflow the store. Store a rank key instead, for example `math.floor(math.log10(value + 1) * 1e6)`, and show the real value from the player's own data (starting technique, mine).
- `GetSortedAsync` errors on a non-integer min or max and on page sizes outside 1 to 100.
- A board that reads every 10 s burns the list budget and starves other list calls.
- Resolving 100 names one call each hits the 250 per minute limit; batch and cache.
- Exploited or test accounts stay on the board forever; keep a server-side ban list and skip those ids when building rows, and `RemoveAsync` their key.
- Usernames change; display names from the cache are fine for a session, not for saving.

## Verify in Studio
Not run. Check with API access enabled: entries arrive as `entry.key` and `entry.value`; the board survives a failed read; two servers in a team test do not refresh at the same second.

Related: [[Reference - DataStore limits and budgets]], [[Pattern - Player data module with session locking]], [[Reference - MemoryStoreService structures and limits]]
