---
title: Pattern - Promise-style async in Luau
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/task.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/coroutine.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/globals/LuaGlobals.yaml]
tags: [luau, async, promise, timeout, cancel, brain/luau]
---
# Pattern - Promise-style async in Luau

**Use when:** an operation yields and may fail, and callers need a timeout, cancellation, or to wait for several operations together. For a single call that just needs a retry, plain `pcall` is simpler.

## Key facts
- Roblox has no built-in promise type. Async engine calls simply yield the calling thread (`GetAsync`, `WaitForChild`, `:Wait()`), and failures are thrown errors.
- The three primitives underneath are documented: `task.spawn` (start a thread and get its handle), `task.cancel` (kill a suspended thread), `coroutine.running` + `coroutine.yield` (park the caller until someone resumes it).
- This module is a minimal original implementation, not the community Promise library. Differences to know: no unhandled-rejection warning, `all` reports a failure when it reaches that entry (not instantly), `resolve(...)`/`reject(...)` after the first settle are ignored.
- Statuses: `"Pending"`, `"Resolved"`, `"Rejected"`, `"Cancelled"`.
- The executor starts immediately in its own thread and may yield. An error thrown inside it rejects the promise with a traceback string.
- `promise:await()` yields and returns `true, values...` or `false, err`. It is the bridge back to ordinary yielding code.
- `promise:cancel()` kills the executor thread if it is suspended, runs the `onCancel` hook, and makes waiters receive `false, Promise.Cancelled`. Cancelling the last promise of an `andThen` chain cancels the promises before it.
- `promise:timeout(seconds)` rejects with a message and cancels the source.

## Code
ModuleScript `ReplicatedStorage/Shared/Promise`:
```lua
--!strict
-- ModuleScript: ReplicatedStorage/Shared/Promise (minimal, original)
local Promise = {}
Promise.__index = Promise

-- Rejection value handed to anything waiting on a cancelled promise.
Promise.Cancelled = table.freeze({ kind = "PromiseCancelled" })

export type Status = "Pending" | "Resolved" | "Rejected" | "Cancelled"
type Executor = (resolve: (...any) -> (), reject: (...any) -> (), onCancel: (hook: () -> ()) -> ()) -> ()

local function errorHandler(err: any): any
	return if type(err) == "string" then debug.traceback(err, 2) else err
end

-- Forwards a packed await() result to the matching settle function.
local function settleFrom(result: { [number]: any, n: number }, resolve: (...any) -> (), reject: (...any) -> ())
	if result[1] then
		resolve(table.unpack(result, 2, result.n))
	else
		reject(table.unpack(result, 2, result.n))
	end
end

function Promise.new(executor: Executor)
	local self = setmetatable({
		status = "Pending" :: Status,
		_values = table.pack() :: { [number]: any, n: number },
		_waiters = {} :: { thread },
		_cancelHook = nil :: (() -> ())?,
		_thread = nil :: thread?,
	}, Promise)

	local function settle(status: Status, ...: any)
		if self.status ~= "Pending" then
			return -- first settle wins
		end
		self.status = status
		self._values = table.pack(...)
		local waiters = self._waiters
		self._waiters = {}
		for _, thread in waiters do
			if coroutine.status(thread) == "suspended" then
				task.spawn(thread)
			end
		end
	end
	local function resolve(...: any)
		settle("Resolved", ...)
	end
	local function reject(...: any)
		settle("Rejected", ...)
	end
	local function onCancel(hook: () -> ())
		self._cancelHook = hook
	end

	(self :: any)._settle = settle
	self._thread = task.spawn(function()
		local ok, err = xpcall(executor :: any, errorHandler, resolve, reject, onCancel)
		if not ok then
			reject(err)
		end
	end)
	return self
end

export type Promise = typeof(Promise.new(function() end))

-- Yields until settled. Returns true plus the values, or false plus the error.
function Promise.await(self: Promise): (boolean, ...any)
	if self.status == "Pending" then
		table.insert(self._waiters, coroutine.running())
		coroutine.yield()
	end
	local values = self._values
	return self.status == "Resolved", table.unpack(values, 1, values.n)
end

function Promise.andThen(self: Promise, onResolved: ((...any) -> ...any)?, onRejected: ((...any) -> ...any)?): Promise
	return Promise.new(function(resolve, reject, onCancel)
		onCancel(function()
			self:cancel() -- cancelling the tail of a chain cancels the work feeding it
		end)
		local result = table.pack(self:await())
		local handler = (if result[1] then onResolved else onRejected) :: any
		if handler == nil then
			settleFrom(result, resolve, reject)
			return
		end
		local out = table.pack((handler :: any)(table.unpack(result, 2, result.n))) -- an error here rejects
		local first = out[1]
		if type(first) == "table" and getmetatable(first) == Promise then
			settleFrom(table.pack((first :: any):await()), resolve, reject)
		else
			resolve(table.unpack(out, 1, out.n))
		end
	end)
end

function Promise.catch(self: Promise, onRejected: (...any) -> ...any): Promise
	return self:andThen(nil, onRejected)
end

-- Runs fn after success, failure or cancellation, then passes the outcome through.
function Promise.finally(self: Promise, fn: () -> ()): Promise
	return self:andThen(function(...)
		fn()
		return ...
	end, function(err)
		fn()
		error(err, 0)
	end)
end

function Promise.cancel(self: Promise)
	if self.status ~= "Pending" then
		return
	end
	local hook = self._cancelHook;
	(self :: any)._settle("Cancelled", Promise.Cancelled)
	local thread = self._thread
	if thread and coroutine.status(thread) == "suspended" then
		task.cancel(thread)
	end
	if hook then
		hook()
	end
end

-- Rejects with a message and cancels the source if it has not settled in time.
function Promise.timeout(self: Promise, seconds: number): Promise
	return Promise.new(function(resolve, reject, onCancel)
		local timer = task.delay(seconds, function()
			reject(`Promise timed out after {seconds}s`)
			self:cancel()
		end)
		onCancel(function()
			task.cancel(timer)
			self:cancel()
		end)
		local result = table.pack(self:await())
		if coroutine.status(timer) == "suspended" then
			task.cancel(timer)
		end
		settleFrom(result, resolve, reject)
	end)
end

function Promise.resolve(...: any): Promise
	local values = table.pack(...)
	return Promise.new(function(resolve)
		resolve(table.unpack(values, 1, values.n))
	end)
end

function Promise.reject(...: any): Promise
	local values = table.pack(...)
	return Promise.new(function(_, reject)
		reject(table.unpack(values, 1, values.n))
	end)
end

-- Wraps a yielding or throwing function call. Errors become rejections.
function Promise.try(fn: (...any) -> ...any, ...: any): Promise
	local args = table.pack(...)
	return Promise.new(function(resolve)
		resolve(fn(table.unpack(args, 1, args.n)))
	end)
end

function Promise.delay(seconds: number): Promise
	return Promise.new(function(resolve)
		resolve(task.wait(seconds))
	end)
end

-- Resolves with an array of first values, or rejects with the first failure found.
function Promise.all(promises: { Promise }): Promise
	return Promise.new(function(resolve, reject, onCancel)
		local function cancelAll()
			for _, promise in promises do
				promise:cancel()
			end
		end
		onCancel(cancelAll)
		local results = table.create(#promises)
		for index, promise in promises do
			local ok, value = promise:await()
			if not ok then
				reject(value)
				cancelAll()
				return
			end
			results[index] = value
		end
		resolve(results)
	end)
end

return Promise
```
Usage, LocalScript in `StarterPlayerScripts`:
```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Promise = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Promise"))
local player = Players.LocalPlayer

-- 1. Wait for something with a deadline instead of an infinite yield
local function waitForChildPromise(parent: Instance, name: string)
	return Promise.try(function()
		return parent:WaitForChild(name)
	end)
end

local ok, guiOrError = waitForChildPromise(player:WaitForChild("PlayerGui"), "Hud"):timeout(10):await()
if not ok then
	warn("HUD did not appear:", guiOrError)
end

-- 2. Wrap an event as a one-shot promise with proper disconnect on cancel
local function fromEvent(event: RBXScriptSignal)
	return Promise.new(function(resolve, _, onCancel)
		local connection = event:Once(resolve)
		onCancel(function()
			connection:Disconnect()
		end)
	end)
end

-- 3. Chain, recover, always clean up
local loading = true
fromEvent(player.CharacterAdded)
	:timeout(15)
	:andThen(function(character: Model)
		return character:WaitForChild("Humanoid")
	end)
	:andThen(function(humanoid: Instance)
		print("ready:", humanoid:GetFullName())
	end)
	:catch(function(err)
		if err == Promise.Cancelled then
			return -- someone cancelled on purpose
		end
		warn("spawn flow failed:", err)
	end)
	:finally(function()
		loading = false
	end)

-- 4. Several things at once
local assets = Promise.all({
	waitForChildPromise(ReplicatedStorage, "Remotes"),
	waitForChildPromise(ReplicatedStorage, "Shared"),
})
local allOk, results = assets:timeout(20):await()
print(allOk, results, loading)
```

## Pitfalls
- A rejected promise that nobody awaits or catches is silent. End every chain with `catch` or `await`.
- Cancelling kills the executor thread at its current yield. Code after that yield never runs, so resources opened before it must be released in the `onCancel` hook (disconnect, destroy, clear flags).
- `task.cancel` cannot undo an engine call that is already in flight: cancelling a promise around `SetAsync` stops your code from seeing the result, the write may still happen.
- A hand-rolled timeout that only ignores a late result leaves the waiting thread parked forever. `timeout` here cancels the source so the thread is closed.
- `catch` handlers also run for cancellation (the error is `Promise.Cancelled`). Compare against the sentinel when cancel is a normal path.
- Callbacks run in new threads and may interleave with other code at any yield; re-check state (player still in game, UI still open) inside each step.
- Do not send promises across remotes or bindables. Await on one side, send plain data.

## Verify in Studio
The module was executed in the standalone Luau CLI with a fake scheduler: sync and async resolve, error to rejection, pass-through of rejections, returning a promise from `andThen`, `timeout` firing and not firing, cancel from the tail of a chain (executor never resumed, hook ran, `finally` ran), `all` success and failure, and first-settle-wins all behaved as described; strict analysis passes in both solvers. The LocalScript usage has not been run in Studio.

Related: [[Pattern - Luau error handling pcall and retry]], [[Reference - Luau coroutines]], [[Reference - task library scheduling]], [[Pattern - Pure Luau Signal module]]
