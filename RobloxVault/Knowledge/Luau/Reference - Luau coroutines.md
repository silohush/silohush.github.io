---
title: Reference - Luau coroutines
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/coroutine.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/task.yaml]
tags: [luau, coroutines, threads, generators, brain/luau]
---
# Reference - Luau coroutines

**Use when:** writing generators, step-by-step producers, or code that parks a thread and resumes it later (signals, promises).

## Key facts
| Function | Behaviour |
|---|---|
| `coroutine.create(f)` | New suspended thread. Does not run `f`. |
| `coroutine.resume(co, ...)` | Runs until the next yield or return. Returns `true, values...` or `false, errorMessage`. Never throws. |
| `coroutine.yield(...)` | Suspends the running thread; the values go to the resumer; returns whatever the next resume passes in. |
| `coroutine.wrap(f)` | Returns a function that resumes the coroutine. No leading boolean; an error inside is rethrown in the caller. |
| `coroutine.status(co)` | `"suspended"` (not started or yielded), `"running"`, `"normal"` (it resumed another coroutine and waits for it), `"dead"` (returned or errored). |
| `coroutine.running()` | The current thread. |
| `coroutine.isyieldable()` | Whether a yield is legal here. |
| `coroutine.close(co)` | Kills a suspended thread. Returns `true`, or `false, err` if the thread had died with an error. Cannot close the running thread. |
| `coroutine.finally(co, callback)` | Listed in the Roblox coroutine page: registers a callback called once with `"finished", results...`, `"error", err` or `"cancelled"` when the thread ends. Callbacks run last-registered first. Registering on a dead thread errors. Raises an error if the thread ends through a `coroutine.wrap` function. |

- Resuming a dead coroutine returns `false, "cannot resume dead coroutine"`.
- Yielding is allowed inside `pcall` and `xpcall` in Luau. It is not allowed inside metamethods or library callbacks such as a `table.sort` comparator or a `string.gsub` replacement function: `attempt to yield across metamethod/C-call boundary`.
- Every script, event handler and `task.spawn` call already runs in its own coroutine. Engine yields (`task.wait`, `:Wait()`, `WaitForChild`, async service calls) suspend that coroutine and the engine resumes it.
- `coroutine.resume` on a thread that then yields to the engine works, but errors after that first engine yield are not returned to you. Prefer `task.spawn(thread, ...)` for threads that will touch engine yields; keep raw `coroutine.resume` for pure generators.
- `task.cancel(thread)` and `coroutine.close(thread)` both leave the thread dead.

## How to do it
Pure Luau; runs in any script.
```lua
--!strict
-- Generator: values on demand without building the whole list.
local function range(first: number, last: number, step: number?): () -> number?
	local increment = step or 1
	return coroutine.wrap(function()
		for value = first, last, increment do
			coroutine.yield(value)
		end
		return nil
	end)
end

for value in range(1, 5, 2) do
	print(value) --> 1, 3, 5
end

-- Producer and consumer with two-way messages.
local producer = coroutine.create(function(batchSize: number)
	local nextId = 1
	while true do
		local batch = table.create(batchSize)
		for index = 1, batchSize do
			batch[index] = nextId
			nextId += 1
		end
		-- hand a batch out, receive the next requested size back
		batchSize = coroutine.yield(batch)
	end
end)

local _, firstBatch = coroutine.resume(producer, 3) -- {1, 2, 3}
local _, secondBatch = coroutine.resume(producer, 2) -- {4, 5}
print(#firstBatch, #secondBatch, coroutine.status(producer)) --> 3 2 suspended
coroutine.close(producer) -- stop an endless producer explicitly
print(coroutine.status(producer)) --> dead

-- Spread heavy work over frames (needs the Roblox scheduler).
local function processInSlices(items: { any }, budgetSeconds: number, handle: (any) -> ())
	local sliceStart = os.clock()
	for _, item in items do
		handle(item)
		if os.clock() - sliceStart > budgetSeconds then
			task.wait() -- give the frame back
			sliceStart = os.clock()
		end
	end
end

task.spawn(processInSlices, table.create(10000, 1), 0.002, function() end)

-- Park the current thread and let something else wake it with a value.
local function waitForCallback(register: (resume: (...any) -> ()) -> ()): ...any
	local thread = coroutine.running()
	register(function(...)
		task.spawn(thread, ...)
	end)
	return coroutine.yield()
end

local answer = waitForCallback(function(resume)
	task.delay(1, resume, "done")
end)
print(answer) --> done
```

## Pitfalls
- `coroutine.wrap` functions throw when called after the body finished (`cannot resume dead coroutine`). In a `for ... in` loop return `nil` to end cleanly, as `range` does.
- `coroutine.resume` swallows errors into its return values. If you ignore them the failure is silent; check the boolean or use `task.spawn`, which reports errors to Output.
- In `waitForCallback`, if `register` calls `resume` synchronously the thread is not yet suspended and `task.spawn` on a running thread fails. Make sure the callback is always asynchronous, or check `coroutine.status(thread) == "suspended"` and fall back to returning the values directly.
- A suspended coroutine that nobody references is garbage collected without ever finishing. Cleanup code after the last yield may never run.
- Do not resume a thread that the engine also plans to resume (for example one sleeping in `task.wait`); it will run twice.

## Verify in Studio
The generator and producer blocks ran in the standalone Luau CLI with the outputs shown; the yield-across-pcall and yield-in-sort-comparator behaviours were also executed there. `coroutine.finally` exists in that CLI build but was not exercised. Nothing was run in Studio; the `task`-based parts need a first run there.

Related: [[Reference - task library scheduling]], [[Pattern - Promise-style async in Luau]], [[Pattern - Pure Luau Signal module]]
