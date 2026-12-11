---
title: Pattern - Events connections and a cleaner module
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RBXScriptSignal.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RBXScriptConnection.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/deferred.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, events, connections, cleanup, lifecycle, brain/luau]
---
# Pattern - Events connections and a cleaner module

**Use when:** connecting to any event whose listener should stop at some point: per player, per character, per UI screen, per round.

## Key facts
- `signal:Connect(fn)` returns an `RBXScriptConnection`. Each firing runs `fn` in its own thread, so a handler may yield and an error in one handler does not stop the others.
- `signal:Once(fn)` delivers only the first event and disconnects itself before calling `fn`.
- `signal:Wait()` yields the current thread until the next firing and returns the event arguments. It has no timeout.
- `signal:ConnectParallel(fn)` runs the handler in the parallel phase; the script must be under an Actor.
- `connection:Disconnect()` stops delivery; `connection.Connected` becomes `false`. Disconnecting twice is harmless.
- `Instance:Destroy()` disconnects every connection made to that instance's events (and its descendants'). Connections to other objects made on behalf of it are not touched.
- `Workspace.SignalBehavior` (not scriptable): `Deferred` queues handlers until the next resumption point (input, PreRender, PreAnimation, PreSimulation, PostSimulation, task resumption, Heartbeat). `Default` currently behaves as `Immediate` per the docs, with a planned switch; template places are set to `Deferred`. Write code that works under both.
- Under deferred behaviour a handler cannot observe "just before" states, and code like "fire, then read the result on the next line" fails. Re-entrant event chains stop at depth 10.
- Handler order between several connections on the same event is not guaranteed.

## Code
ModuleScript `ReplicatedStorage/Shared/Cleaner` (original; the same idea as community "maid/janitor/trove" helpers):
```lua
--!strict
-- ModuleScript: ReplicatedStorage/Shared/Cleaner
local Cleaner = {}
Cleaner.__index = Cleaner

type Entry = { item: any, method: string? }
export type Cleaner = typeof(setmetatable({} :: { _entries: { Entry } }, Cleaner))

local function dispose(entry: Entry)
	local item: any = entry.item
	local kind = typeof(item)
	if entry.method then
		item[entry.method](item)
	elseif kind == "function" then
		item()
	elseif kind == "thread" then
		if coroutine.status(item) == "suspended" then
			task.cancel(item)
		end
	elseif kind == "RBXScriptConnection" then
		item:Disconnect()
	elseif kind == "Instance" then
		item:Destroy()
	elseif kind == "table" then
		local method = item.Destroy or item.Disconnect or item.Clean
		if method then
			(method :: any)(item)
		end
	end
end

local function reportFailure(err: any)
	warn(`Cleaner: dispose failed: {err}`)
end

function Cleaner.new(): Cleaner
	return setmetatable({ _entries = {} }, Cleaner)
end

-- Registers anything that needs undoing and returns it so calls can be chained inline.
function Cleaner.Add<T>(self: Cleaner, item: T, method: string?): T
	table.insert(self._entries, { item = item, method = method })
	return item
end

function Cleaner.Connect(self: Cleaner, signal: any, fn: (...any) -> ()): any
	return self:Add(signal:Connect(fn))
end

-- Disposes one item early. Returns false when the item was not registered.
function Cleaner.Remove(self: Cleaner, item: any): boolean
	for index, entry in self._entries do
		if entry.item == item then
			table.remove(self._entries, index)
			dispose(entry)
			return true
		end
	end
	return false
end

-- Disposes everything, newest first. The cleaner stays usable afterwards.
function Cleaner.Clean(self: Cleaner)
	local entries = self._entries
	self._entries = {}
	for index = #entries, 1, -1 do
		xpcall(dispose, reportFailure, entries[index])
	end
end

Cleaner.Destroy = Cleaner.Clean

-- Cleans automatically when the instance is destroyed.
function Cleaner.BindToInstance(self: Cleaner, instance: Instance)
	self:Add(instance.Destroying:Connect(function()
		self:Clean()
	end))
end

return Cleaner
```
Script in `ServerScriptService`: one cleaner per player, one per character.
```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Cleaner = require(ReplicatedStorage.Shared.Cleaner)

local playerCleaners: { [Player]: Cleaner.Cleaner } = {}

local function onCharacterAdded(player: Player, character: Model, playerCleaner: Cleaner.Cleaner)
	local characterCleaner = Cleaner.new()
	playerCleaner:Add(characterCleaner) -- leaving the game also cleans the character scope

	-- end the scope when this character goes away, whether or not the engine destroys the model
	characterCleaner:Connect(player.CharacterRemoving, function(removed)
		if removed == character then
			playerCleaner:Remove(characterCleaner) -- disposes it and drops the entry
		end
	end)

	local humanoid = character:WaitForChild("Humanoid", 5) :: Humanoid?
	if not humanoid then
		return
	end

	characterCleaner:Connect(humanoid.Died, function()
		print(player.Name, "died")
	end)

	-- a loop that must stop with the character
	characterCleaner:Add(task.spawn(function()
		while true do
			task.wait(1)
			humanoid.Health = math.min(humanoid.MaxHealth, humanoid.Health + 1)
		end
	end))

	-- a temporary instance owned by this scope
	local marker = characterCleaner:Add(Instance.new("Highlight"))
	marker.Parent = character

end

local function onPlayerAdded(player: Player)
	local cleaner = Cleaner.new()
	playerCleaners[player] = cleaner

	cleaner:Connect(player.CharacterAdded, function(character)
		onCharacterAdded(player, character, cleaner)
	end)
	if player.Character then
		onCharacterAdded(player, player.Character, cleaner)
	end
end

Players.PlayerAdded:Connect(onPlayerAdded)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player) -- players who joined before this script ran
end

Players.PlayerRemoving:Connect(function(player)
	local cleaner = playerCleaners[player]
	if cleaner then
		playerCleaners[player] = nil
		cleaner:Clean()
	end
end)
```

## Pitfalls
- Connecting inside a handler that fires repeatedly (`CharacterAdded`, a button press, a loop) without disconnecting stacks listeners: the code runs twice, then three times. Scope connections to a cleaner that dies with the thing they serve.
- `signal:Wait()` after the event already fired waits forever. Check the state first (`player.Character or player.CharacterAdded:Wait()`).
- A closure passed to `Connect` keeps everything it captures alive for as long as the connection exists.
- Old characters and leaving `Player` objects are only destroyed automatically when `Workspace.PlayerCharacterDestroyBehavior` is enabled (`Default`/`Disabled`/`Enabled`, set in Studio, not scriptable). Do not rely on `Destroying` for character cleanup; use `CharacterRemoving` as above. `BindToInstance` suits instances you destroy yourself.
- `Cleaner:Clean()` cancels only suspended threads; a thread cannot cancel itself through it. Do not call `Clean` from inside a loop the cleaner owns and then keep running.
- `PlayerAdded` does not fire for players already present when the script starts; always loop over `GetPlayers()` as well.
- With deferred signals, `Destroying` handlers may run after the instance has been destroyed. Do not read children there; capture what you need earlier.

## Verify in Studio
`Cleaner` was executed in the standalone Luau CLI with fake signals and a fake scheduler: reverse-order disposal, custom method names, thread cancelling, early `Remove`, error isolation and reuse after `Clean` all behaved as described, and it passes strict analysis in both solvers. The `typeof` branches for `RBXScriptConnection` and `Instance`, and the player script, have not been run in Studio.

Related: [[Pitfalls - Memory leaks in Roblox Luau]], [[Pattern - Pure Luau Signal module]], [[Reference - Instance lifecycle and lookup]], [[Pattern - CollectionService tag components]]
