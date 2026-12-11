---
title: Reference - task library scheduling
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/task.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/globals/RobloxGlobals.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/deferred.md]
tags: [luau, task, scheduler, threads, brain/luau]
---
# Reference - task library scheduling

**Use when:** anything needs to run later, run alongside, or wait.

## Key facts
| Call | What it does | Returns |
|---|---|---|
| `task.spawn(fnOrThread, ...)` | Runs it now, inside the current call, until it yields or finishes; then the caller continues. | thread |
| `task.defer(fnOrThread, ...)` | Queues it for the end of the current resumption cycle (same frame, after the current code finishes). | thread |
| `task.delay(seconds, fnOrThread, ...)` | Runs it on the first Heartbeat after `seconds` has passed. `0` means the next Heartbeat. No throttling. | thread |
| `task.wait(seconds?)` | Yields the current thread; resumes on the first Heartbeat after `seconds` (default 0, so one frame). | actual elapsed seconds |
| `task.cancel(thread)` | Closes a thread so it never resumes. | nothing |
| `task.desynchronize()` | Under an Actor: suspends and resumes in the next parallel phase. Already parallel: no effect. | nothing |
| `task.synchronize()` | Under an Actor: suspends and resumes in the next serial phase. Already serial: no effect. | nothing |

- `task.wait` resolution is one frame. `task.wait(0.01)` at 60 FPS still takes about 1/60 s. Use the returned value, not the requested one, for time maths.
- All three starters accept a thread from `coroutine.create` as well as a function. `task.spawn(thread, ...)` is the correct way to resume a thread that will yield on engine calls.
- `task.cancel` errors on the currently running thread and on a thread that is in the middle of resuming another coroutine. The docs say not to rely on which states fail. Cancel only suspended threads.
- `task.desynchronize`/`task.synchronize` error outside an Actor.
- Deprecated globals and their replacements: `wait(n)` to `task.wait(n)`; `spawn(f)` to `task.spawn(f)` or `task.defer(f)`; `delay(n, f)` to `task.delay(n, f)`. The old ones are throttled (they can resume frames late under load), `wait()` has a 0.03 s default and returns two values, and they cannot pass arguments.
- An error inside a spawned, deferred or delayed function is reported to Output with a stack trace and does not stop the caller (recall; standard engine behaviour, not stated in the task page).

## How to do it
Any script type; shown as a Script in `ServerScriptService`.
```lua
local Players = game:GetService("Players")

-- 1. Fire and forget with arguments (no closure needed)
local function announce(player: Player, text: string)
	print(player.Name, text)
end
Players.PlayerAdded:Connect(function(player)
	task.spawn(announce, player, "joined")
end)

-- 2. Cancellable timer: keep the thread, cancel it if the reason goes away
local shutdownTimers: { [Player]: thread } = {}

local function startAfkTimer(player: Player)
	local existing = shutdownTimers[player]
	if existing and coroutine.status(existing) == "suspended" then
		task.cancel(existing)
	end
	shutdownTimers[player] = task.delay(600, function()
		shutdownTimers[player] = nil
		player:Kick("Idle for 10 minutes")
	end)
end

Players.PlayerRemoving:Connect(function(player)
	local timer = shutdownTimers[player]
	if timer and coroutine.status(timer) == "suspended" then
		task.cancel(timer)
	end
	shutdownTimers[player] = nil
end)

-- 3. Fixed-rate loop that does not drift: accumulate real elapsed time
local TICK = 0.5
task.spawn(function()
	local accumulator = 0
	while true do
		accumulator += task.wait()
		while accumulator >= TICK do
			accumulator -= TICK
			-- game tick here
		end
	end
end)

-- 4. Defer: let the current event handler finish before reacting
local dirty = false
local function markDirty()
	if dirty then
		return
	end
	dirty = true
	task.defer(function()
		dirty = false
		print("recompute once, after all changes in this cycle")
	end)
end
markDirty()
markDirty() -- coalesced into one recompute
```

## Pitfalls
- `while true do ... end` without a yield freezes the server or client; the script timeout then kills it. Every long loop needs `task.wait()`.
- `task.wait()` in a tight polling loop is a smell. Prefer events (`:Wait()`, `GetPropertyChangedSignal`).
- State can change across any yield. After `task.wait`, re-check that the player, character or instance still exists.
- `task.spawn` runs the function immediately, so code after it sees side effects from the part before the first yield. Use `task.defer` when the callee must not interleave.
- A thread sleeping in `task.wait` inside a destroyed or disabled script never resumes. Threads started from a ModuleScript are tied to the script that required it (recall).
- `task.delay` closures keep everything they capture alive until they fire. Cancel long timers on cleanup.
- With deferred signal behaviour, event handlers already run at resumption points; `task.defer` inside one runs in the same flush, not next frame.

## Verify in Studio
Not run in Studio. Check on first use: `task.wait()` return values near your frame time, and that cancelling the AFK timer on `PlayerRemoving` leaves no error in Output.

Related: [[Reference - Luau coroutines]], Guide - Parallel Luau with Actors (planned), [[Pattern - Events connections and a cleaner module]]
