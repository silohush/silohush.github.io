---
title: Pitfalls - Memory leaks in Roblox Luau
type: pitfalls
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/identify.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/developer-console.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/debug.yaml]
tags: [luau, memory, leaks, connections, cleanup, brain/luau]
---
# Pitfalls - Memory leaks in Roblox Luau

**Use when:** writing anything per player, per character, per round or per spawned object on a server that stays up for days, or when LuaHeap keeps climbing.

## Key facts
- Luau frees a value only when nothing reachable references it. A leak is a reference you forgot: a connection, a table entry, an upvalue, a sleeping thread.
- A live connection keeps its callback and everything the callback captures. The docs state the engine never collects events connected to an instance or values referenced inside the connected callback.
- `Instance:Destroy()` disconnects the connections on that instance and its descendants. Parenting to `nil` does not.
- By default the engine does not destroy a `Player` object or character model when the player leaves, so connections on them persist. Enable `Workspace.PlayerCharacterDestroyBehavior` (Studio property, not scriptable) to have the engine call `Destroy()` on replaced characters and departed players, or destroy them yourself in `CharacterRemoving`/`PlayerRemoving` with `task.defer`.
- Signals to watch in the Developer Console (F9) Memory tab: `LuaHeap` growing, `InstanceCount` growing, `PlaceScriptMemory` for a per-script breakdown. The Luau heap tool takes snapshots you can compare.
- Server memory is not returned when players leave; a leak only ends when the server shuts down.
- Weak tables: `setmetatable({}, { __mode = "k" })` (weak keys), `"v"` (weak values), `"kv"`. An entry disappears once its weak part is otherwise unreferenced. Strings, numbers and booleans are never collected out of a weak table.
- `gcinfo()` returns the Luau heap size in kilobytes for the current side. `debug.setmemorycategory(tag)` labels allocations made by the current thread in the console.
- `collectgarbage` is deprecated in the docs; do not build logic on forcing collection.

## The leaks and their fixes
| Leak | Why it leaks | Fix |
|---|---|---|
| `playerData[player] = {...}` never cleared | The table holds the Player and its data forever | Clear in `PlayerRemoving` |
| Connecting in `CharacterAdded` without disconnecting | One more listener per respawn, each holding the old character | Scope connections to the character; disconnect in `CharacterRemoving` |
| Connection to a long-lived signal (`RunService.Heartbeat`, `Players.PlayerAdded`, a module Signal) from a short-lived object | The signal outlives the object and keeps it alive | Store the connection, disconnect in the object's `Destroy` |
| `while true do task.wait(1) ... end` per object with no exit | The thread and its upvalues never die | Loop on a condition (`while object.Parent do`) or cancel the thread on cleanup |
| `part.Parent = nil` as "delete" | Instance and its connections survive | `Destroy()` |
| Unbounded caches (`cache[key] = value` for arbitrary keys) | Grows with every distinct key | Cap the size, expire entries, or use weak values |
| Tweens, AnimationTracks, Sounds created per use and kept in a table | Table entries pin the instances | Destroy and remove after `Completed`/`Ended` |
| Closures capturing a big table when they need one field | The whole table stays reachable | Capture the field in a local first |
| Instance referenced by its own event handler and never destroyed | Engine-side signal keeps the closure, closure keeps the instance | `Destroy()` the instance when done |

## How to do it
Script in `ServerScriptService`: per-player state with complete teardown.
```lua
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

type Session = {
	coins: number,
	connections: { RBXScriptConnection },
	regenThread: thread?,
}

local sessions: { [Player]: Session } = {}

local function onCharacterAdded(session: Session, character: Model)
	local humanoid = character:WaitForChild("Humanoid", 5)
	if not (humanoid and humanoid:IsA("Humanoid")) then
		return
	end
	-- connection belongs to the character: Died is on an instance that will be destroyed,
	-- but we still track it so teardown does not depend on engine settings
	table.insert(session.connections, humanoid.Died:Connect(function()
		session.coins = math.max(0, session.coins - 5)
	end))
end

local function onPlayerAdded(player: Player)
	local session: Session = { coins = 0, connections = {}, regenThread = nil }
	sessions[player] = session

	table.insert(session.connections, player.CharacterAdded:Connect(function(character)
		onCharacterAdded(session, character)
	end))

	-- a per-player loop with an exit condition and a handle for cancelling
	session.regenThread = task.spawn(function()
		while sessions[player] == session do
			task.wait(5)
			session.coins += 1
		end
	end)
end

local function onPlayerRemoving(player: Player)
	local session = sessions[player]
	if not session then
		return
	end
	sessions[player] = nil -- 1. drop the table entry (also ends the loop condition)
	for _, connection in session.connections do
		connection:Disconnect() -- 2. drop every connection made for this player
	end
	table.clear(session.connections)
	local thread = session.regenThread
	if thread and coroutine.status(thread) == "suspended" then
		task.cancel(thread) -- 3. stop sleeping threads now rather than at their next wake
	end
	-- 4. only needed when Workspace.PlayerCharacterDestroyBehavior is not Enabled
	task.defer(player.Destroy, player)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end

-- Leak check during development: print the heap every 30 s and watch the trend
if RunService:IsStudio() then
	task.spawn(function()
		while true do
			task.wait(30)
			print(`LuaHeap {gcinfo()} KB, sessions {#Players:GetPlayers()}`)
		end
	end)
end
```
Weak-keyed side table, for recomputable metadata only:
```lua
-- An entry disappears when its key is no longer referenced anywhere else.
local lastTouchTime: { [BasePart]: number } = setmetatable({}, { __mode = "k" }) :: any

local function markTouched(part: BasePart)
	lastTouchTime[part] = os.clock()
end

local function secondsSinceTouched(part: BasePart): number
	return os.clock() - (lastTouchTime[part] or 0)
end
```

## Pitfalls
- The character-scoped connections above accumulate in `session.connections` across respawns until the player leaves. For long sessions keep a separate list per character and clear it in `CharacterRemoving`, as the cleaner pattern does.
- Weak tables keyed by Instance can lose entries while the instance still exists in the data model if no Luau reference to it remains (recall, long-standing engine quirk). Use them only for data you can recompute; use explicit cleanup for anything that matters.
- Weak values with closures or tables created inline vanish immediately, since nothing else references them.
- A memory graph that rises and falls is the collector working. A leak is a baseline that keeps rising after players join and leave repeatedly; test with several join/leave cycles.
- `Destroy()` on a Player inside `PlayerRemoving` without `task.defer` can break other `PlayerRemoving` handlers that still need the object (the official sample defers it).
- Client leaks matter less per session but hit low-memory phones first: UI screens that connect on open and never disconnect on close are the usual cause.

## Verify in Studio
Not run in Studio. On first use: join and leave with two test clients several times and confirm `sessions` is empty, `InstanceCount` returns to its baseline, and `LuaHeap` does not ratchet upward.

Related: [[Pattern - Events connections and a cleaner module]], [[Checklist - Luau performance idioms]], Guide - Debugging Luau in Studio (planned), [[Pattern - CollectionService tag components]]
