---
title: Pattern - UI controller architecture
type: pattern
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/on-screen-containers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PlayerGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/LayerCollector.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [architecture, controller, state, menu-stack, remotes, brain/ui]
---
# Pattern - UI controller architecture

**Use when:** a game has more than two screens. One bootstrap script owns all UI; screens are modules; data arrives in one store.

## Key facts
- All on-screen UI code runs on the client. ScreenGuis under StarterGui are cloned into PlayerGui when the character first spawns; with `ResetOnSpawn = false` they are cloned once.
- `ScreenGui.Enabled = false` stops rendering, input and updates, so it is the cheap way to hide a whole screen.
- The server owns the truth. The client store is a cache for display; every action goes through a remote the server validates ([[Secure remotes checklist]]).
- Player attributes replicate from server to client and fire `GetAttributeChangedSignal`; they suit small scalar values (coins, level). Tables go through one RemoteEvent.

## Layout
```
ReplicatedStorage/UI/Store        ModuleScript  state + change signals
ReplicatedStorage/UI/Router       ModuleScript  menu stack
ReplicatedStorage/UI/Motion       ModuleScript  see the motion library note
ReplicatedStorage/UI/Screens/*    ModuleScripts each returns { Init, Open, Close }
ReplicatedStorage/Remotes/StateSync  RemoteEvent
StarterPlayerScripts/UIBootstrap  LocalScript   the only LocalScript
StarterGui/<Screen>               ScreenGui per screen, ResetOnSpawn false, Enabled false
```

## Code
`Store` (ModuleScript):
```lua
local Store = {}
local state: { [string]: any } = {}
local listeners: { [string]: { (any, any) -> () } } = {}

function Store.get(key: string): any
	return state[key]
end

function Store.set(key: string, value: any)
	local old = state[key]
	if old == value and type(value) ~= "table" then return end
	state[key] = value
	local list = listeners[key]
	if list then
		for _, fn in table.clone(list) do
			task.spawn(fn, value, old)
		end
	end
end

-- calls fn now (if a value exists) and on every change; returns a disconnect function
function Store.observe(key: string, fn: (any, any) -> ()): () -> ()
	local list = listeners[key] or {}
	listeners[key] = list
	table.insert(list, fn)
	if state[key] ~= nil then task.spawn(fn, state[key], nil) end
	return function()
		local i = table.find(list, fn)
		if i then table.remove(list, i) end
	end
end

return Store
```
`Router` (ModuleScript): a stack, so Back always returns to the previous menu.
```lua
local Store = require(script.Parent.Store)

export type Screen = { Init: (ctx: any) -> (), Open: (args: any?) -> (), Close: () -> () }

local Router = {}
local screens: { [string]: Screen } = {}
local stack: { string } = {}

local function publish()
	Store.set("TopScreen", stack[#stack] or "")
end

function Router.register(name: string, screen: Screen)
	screens[name] = screen
end

function Router.push(name: string, args: any?)
	local top = stack[#stack]
	if top == name then return end
	if top then screens[top].Close() end
	table.insert(stack, name)
	screens[name].Open(args)
	publish()
end

function Router.pop()
	local name = table.remove(stack)
	if not name then return end
	screens[name].Close()
	local below = stack[#stack]
	if below then screens[below].Open() end
	publish()
end

function Router.clear()
	while #stack > 0 do
		screens[table.remove(stack) :: string].Close()
	end
	publish()
end

return Router
```
`UIBootstrap` (LocalScript in StarterPlayerScripts):
```lua
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local UI = ReplicatedStorage:WaitForChild("UI")
local Store = require(UI:WaitForChild("Store"))
local Router = require(UI:WaitForChild("Router"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

-- 1. small values: attributes the server sets on the Player
for _, key in { "Coins", "Gems", "Level" } do
	Store.set(key, player:GetAttribute(key) or 0)
	player:GetAttributeChangedSignal(key):Connect(function()
		Store.set(key, player:GetAttribute(key) or 0)
	end)
end

-- 2. tables (inventory, quests): one remote, server pushes whole keys
local sync = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("StateSync") :: RemoteEvent
sync.OnClientEvent:Connect(function(key: string, value: any)
	Store.set(key, value)
end)
sync:FireServer() -- request the first snapshot

-- 3. screens
for _, module in UI:WaitForChild("Screens"):GetChildren() do
	if module:IsA("ModuleScript") then
		local screen = require(module) :: any
		screen.Init({ playerGui = playerGui, store = Store, router = Router })
		Router.register(module.Name, screen)
	end
end
```
A screen module (`Screens/Shop`):
```lua
local Motion = require(script.Parent.Parent.Motion)

local Shop = {}
local gui: ScreenGui, panel: GuiObject

function Shop.Init(ctx)
	gui = ctx.playerGui:WaitForChild("Shop") :: ScreenGui
	panel = gui:WaitForChild("Panel") :: GuiObject
	gui.Enabled = false
	(panel:WaitForChild("Close") :: GuiButton).Activated:Connect(ctx.router.pop)
	ctx.store.observe("Coins", function(coins)
		(panel:WaitForChild("Coins") :: TextLabel).Text = tostring(coins)
	end)
end

function Shop.Open()
	gui.Enabled = true
	Motion.open(panel)
end

function Shop.Close()
	Motion.close(panel, function()
		gui.Enabled = false
	end)
end

return Shop
```
Server side (Script in ServerScriptService), minimal:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local sync = ReplicatedStorage.Remotes.StateSync :: RemoteEvent
local lastAsk: { [Player]: number } = {}

sync.OnServerEvent:Connect(function(player)
	local now = os.clock()
	if lastAsk[player] and now - lastAsk[player] < 5 then return end -- rate limit
	lastAsk[player] = now
	sync:FireClient(player, "Inventory", {}) -- send the real tables from your data module
end)
game:GetService("Players").PlayerRemoving:Connect(function(player)
	lastAsk[player] = nil
end)
```

## Pitfalls
- One LocalScript per button scatters state and breaks on respawn; keep one bootstrap.
- With `ResetOnSpawn = true` the instances captured in `Init` die on respawn. Keep it false, or re-run Init on CharacterAdded.
- Never trust the store for decisions that cost currency; ask the server and wait for the store to update.
- Mutating a table in the store without calling `set` again fires no listener; replace the table.
- Screens that observe the store while closed still do work; keep closed-screen observers cheap or connect in Open and disconnect in Close.

## Verify in Studio
Not run. Check load order: the bootstrap can run before StarterGui has finished cloning, hence `WaitForChild` in `Init`.

Related: [[Pattern - UI motion library]], [[Secure remotes checklist]], Reference - Core GUI control and PlayerGui replication (planned), [[Recipe - Shop screen and purchase flow]]
