---
title: Pattern - Pure Luau Signal module
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BindableEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/bindable.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/task.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RBXScriptSignal.yaml]
tags: [luau, signal, events, modules, brain/luau]
---
# Pattern - Pure Luau Signal module

**Use when:** modules on the same side (server or client) need to announce things to each other: "round ended", "coins changed", "item equipped".

## Key facts
- A pure Luau signal passes arguments by reference. Tables keep their identity, metatables, functions and mixed keys; nothing is copied or converted.
- `BindableEvent:Fire(...)` copies table arguments, strips metatables and turns non-string table keys into strings, per the bindable guide. It never yields, and each listener runs in its own thread. Listener order is not guaranteed.
- Neither crosses the client-server boundary. That needs a RemoteEvent.
- This module mirrors the `RBXScriptSignal` surface (`Connect`, `Once`, `Wait`, plus `Fire`, `DisconnectAll`, `Destroy`), so calling code reads the same as engine events and works with the cleaner module.
- Behaviour of this implementation: handlers run immediately inside `Fire`, in connection order, each in its own thread via `task.spawn` (a yield or error in one does not block the rest). Handlers connected during a `Fire` first run on the next `Fire`. Disconnecting during a `Fire` is safe.

Prefer `BindableEvent` when: the event must be reachable through the data model (another script finds it with `WaitForChild` without requiring a module), you want engine deferred-signal semantics, the listener is a script you do not control (a plugin, a packaged model), or you need the event visible in Explorer for debugging.
Prefer the Luau signal when: you pass objects with methods, large tables you do not want copied, or you fire often.

## Code
ModuleScript `ReplicatedStorage/Shared/Signal`:
```lua
--!strict
-- ModuleScript: ReplicatedStorage/Shared/Signal
local Signal = {}
Signal.__index = Signal

local Connection = {}
Connection.__index = Connection

type Callback = (...any) -> ()

type ConnectionData = {
	Connected: boolean,
	_fn: Callback,
	_signal: any,
}
export type Connection = typeof(setmetatable({} :: ConnectionData, Connection))

type SignalData = {
	_conns: { Connection },
	_waiting: { thread },
	_firing: number,
	_dirty: boolean,
}
export type Signal = typeof(setmetatable({} :: SignalData, Signal))

function Connection.Disconnect(self: Connection)
	if not self.Connected then
		return
	end
	self.Connected = false
	local signal = self._signal :: Signal
	if signal._firing > 0 then
		signal._dirty = true -- removed after the current Fire finishes
	else
		local index = table.find(signal._conns, self)
		if index then
			table.remove(signal._conns, index)
		end
	end
end

function Signal.new(): Signal
	return setmetatable({
		_conns = {},
		_waiting = {},
		_firing = 0,
		_dirty = false,
	}, Signal)
end

function Signal.Connect(self: Signal, fn: Callback): Connection
	local conn = setmetatable({ Connected = true, _fn = fn, _signal = self }, Connection)
	table.insert(self._conns, conn)
	return conn
end

function Signal.Once(self: Signal, fn: Callback): Connection
	local conn: Connection
	conn = self:Connect(function(...)
		conn:Disconnect()
		fn(...)
	end)
	return conn
end

function Signal.Wait(self: Signal): ...any
	table.insert(self._waiting, coroutine.running())
	return coroutine.yield()
end

function Signal.Fire(self: Signal, ...: any)
	local conns = self._conns
	self._firing += 1
	for i = 1, #conns do -- length read once: handlers added during this Fire wait for the next one
		local conn = conns[i]
		if conn.Connected then
			task.spawn(conn._fn, ...)
		end
	end
	self._firing -= 1

	if self._firing == 0 and self._dirty then
		self._dirty = false
		local kept = 0
		for i = 1, #conns do
			local conn = conns[i]
			if conn.Connected then
				kept += 1
				conns[kept] = conn
			end
		end
		for i = #conns, kept + 1, -1 do
			conns[i] = nil
		end
	end

	if #self._waiting > 0 then
		local waiting = self._waiting
		self._waiting = {}
		for _, thread in waiting do
			if coroutine.status(thread) == "suspended" then
				task.spawn(thread, ...)
			end
		end
	end
end

function Signal.DisconnectAll(self: Signal)
	for _, conn in self._conns do
		conn.Connected = false
	end
	if self._firing > 0 then
		self._dirty = true
	else
		table.clear(self._conns)
	end
end

Signal.Destroy = Signal.DisconnectAll

return Signal
```
Usage: a module exposes signals as fields and fires them itself.
```lua
--!strict
-- ModuleScript: ServerScriptService/Services/RoundService
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Signal = require(ReplicatedStorage.Shared.Signal)

local RoundService = {}
RoundService.roundStarted = Signal.new() -- (roundNumber: number)
RoundService.roundEnded = Signal.new() -- (roundNumber: number, winner: Player?)

local roundNumber = 0

function RoundService.start()
	task.spawn(function()
		while true do
			roundNumber += 1
			RoundService.roundStarted:Fire(roundNumber)
			task.wait(60)
			RoundService.roundEnded:Fire(roundNumber, nil)
			task.wait(10)
		end
	end)
end

return RoundService
```
```lua
-- Any other server module, inside its start():
local ServerScriptService = game:GetService("ServerScriptService")
local RoundService = require(ServerScriptService.Services.RoundService)

local connection = RoundService.roundEnded:Connect(function(round: number, winner: Player?)
	print("round", round, "winner", winner)
end)

task.spawn(function()
	local round = RoundService.roundStarted:Wait() -- yields this thread until the next round
	print("first round seen:", round)
	connection:Disconnect()
end)
```

## Pitfalls
- Handlers run synchronously inside `Fire` until their first yield. A slow handler delays the code after `Fire`. If the firing code must finish first, change `task.spawn` to `task.defer` in `Fire` (then every handler runs at the end of the current resumption cycle).
- Listeners receive the same table the sender holds. A listener that mutates it changes the sender's data. Freeze or document.
- A Signal is not cleaned up automatically. Whoever connects must disconnect; whoever owns the signal calls `Destroy` when the owner dies. A forgotten connection keeps its closure and everything it captured alive.
- `Wait` has no timeout. If the event may never fire, race it against `task.delay` or use the Promise note.
- Do not fire a signal with data the client supplied without validating it first; the signal gives no protection.
- Document the argument list next to each `Signal.new()`; the module is untyped per signal (`...any`).

## Verify in Studio
Executed in the standalone Luau CLI with a fake `task` library: ordered delivery, disconnect during fire, connect during fire (delivered from the next fire), `Once`, `Wait` with multiple values, a cancelled waiting thread, nested `Fire` and `DisconnectAll` all behaved as described; strict analysis passes in both solvers. Not run in Studio: confirm there that a handler error shows a stack trace in Output and does not stop later handlers.

Related: [[Pattern - Events connections and a cleaner module]], [[Pattern - Promise-style async in Luau]], Pattern - Single-entry bootstrap architecture (planned), [[Secure remotes checklist]]
