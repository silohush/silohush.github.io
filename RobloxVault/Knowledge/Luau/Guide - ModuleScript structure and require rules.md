---
title: Guide - ModuleScript structure and require rules
type: guide
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ModuleScript.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/module.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/globals/LuaGlobals.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/locations.md]
tags: [luau, modules, require, architecture, brain/luau]
---
# Guide - ModuleScript structure and require rules

**Use when:** creating a module, deciding where it lives, or chasing a `require` that hangs or errors.

## Key facts
- A ModuleScript must return exactly one value, and it cannot be `nil`. Usually a table of functions, sometimes a function or a frozen config table.
- The body runs once per Luau environment. Later `require` calls return the same value, so module-level locals are shared state for that side.
- Server and each client are separate environments: a module in `ReplicatedStorage` required on both sides runs twice and shares nothing. The Studio command bar is another separate environment.
- `require` only yields if the module body yields; then every requirer waits. If the body errors, the require errors.
- `require` accepts a ModuleScript instance, or a string path: `./Name` resolves from `script.Parent`, `../Name` from `script.Parent.Parent`, `@self/Name` from `script`, `@game/ReplicatedStorage/Name` from `game`. String requires do not wait: a missing module throws immediately.
- Cyclic requires fail. The scripting guide says the error is `Requested module was required recursively`; the ModuleScript class page says the thread hangs with no error. Treat both as possible.
- Requiring by asset id still appears in the `require` signature (number argument); do not use it for game code.

| Location | Who can see it | Put here |
|---|---|---|
| `ReplicatedStorage` | server and all clients | shared modules, client modules, remotes, config that is safe to read |
| `ServerScriptService` | server only | server logic modules next to the bootstrap Script |
| `ServerStorage` | server only | server-only modules and assets cloned on demand; scripts never auto-run here |
| `ReplicatedFirst` | clients, first | only the loading-screen modules |

## How to do it
Module layout, in this order: mode comment, services, requires, constants, types, module table, private state, private functions, public functions, `return`.
```lua
--!strict
-- ModuleScript: ServerScriptService/Services/CoinService
local Players = game:GetService("Players")

local MAX_COINS = 1_000_000

local CoinService = {}

local balances: { [Player]: number } = {}

local function clampCoins(amount: number): number
	return math.clamp(amount, 0, MAX_COINS)
end

function CoinService.get(player: Player): number
	return balances[player] or 0
end

function CoinService.add(player: Player, amount: number): number
	local total = clampCoins(CoinService.get(player) + amount)
	balances[player] = total
	return total
end

function CoinService.start()
	Players.PlayerRemoving:Connect(function(player)
		balances[player] = nil
	end)
end

return CoinService
```
Breaking a cycle. `ShopService` needs coins, `CoinService` wants to announce purchases. Three fixes, best first:
```lua
-- 1. Move the shared piece into a third module both can require (types, constants, a Signal).
-- ModuleScript: ServerScriptService/Services/CoinEvents
local CoinEvents = {}
CoinEvents.listeners = {} :: { (player: Player, total: number) -> () }

function CoinEvents.onChanged(callback: (player: Player, total: number) -> ())
	table.insert(CoinEvents.listeners, callback)
end

function CoinEvents.fire(player: Player, total: number)
	for _, callback in CoinEvents.listeners do
		task.spawn(callback, player, total)
	end
end

return CoinEvents
```
```lua
-- 2. Inject the dependency from the bootstrap instead of requiring it.
-- ShopService.init(CoinService) stores the reference; CoinService never requires ShopService.

-- 3. Last resort: require lazily inside the function that needs it,
--    so the require happens after both modules finished loading.
local ServerScriptService = game:GetService("ServerScriptService")

local function getShop()
	return require(ServerScriptService.Services.ShopService)
end
```

## Pitfalls
- Top-level work in a module (connecting events, `WaitForChild`, DataStore calls) runs at first require, in an order nobody chose. Put it in `init`/`start` functions called by the bootstrap.
- A module body that yields forever (an infinite `WaitForChild`) freezes every script that requires it.
- Secrets or server logic in `ReplicatedStorage` are readable by exploiters. Server-only modules go in `ServerScriptService` or `ServerStorage`.
- Returning a table and then mutating it from several scripts is shared global state. Freeze config tables with `table.freeze`.
- On the client, `ReplicatedStorage.Shared.Thing` may not exist yet when a script in `ReplicatedFirst` runs; use `WaitForChild` there. Scripts that start after `game.Loaded` can index directly.
- Lazy requires hide the dependency from the type checker and from readers; comment why the cycle exists.

## Verify in Studio
Not run in Studio. On first use: require the module twice and confirm a top-level `print` appears once per side; build a deliberate two-module cycle to see which failure (error or hang) the current engine produces.

Related: Pattern - Single-entry bootstrap architecture (planned), Reference - Script types and run contexts (planned), [[Reference - Luau type annotations and strict mode]]
