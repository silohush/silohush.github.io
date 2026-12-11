---
title: Pattern - Luau error handling pcall and retry
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/globals/LuaGlobals.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/debug.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/coroutine.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, errors, pcall, retry, brain/luau]
---
# Pattern - Luau error handling pcall and retry

**Use when:** calling anything that can fail for reasons outside the code: DataStores, HTTP, MessagingService, MarketplaceService, teleports, JSON decoding, user-supplied data.

## Key facts
- `pcall(f, ...)` returns `true, results...` or `false, err`. It never throws. Pass the function and its arguments; do not call it first. For methods: `pcall(store.GetAsync, store, key)` or wrap in a closure.
- `xpcall(f, handler, ...)` calls `handler(err)` at the point of the error, while the failing stack still exists; whatever the handler returns becomes the second result. `debug.traceback` as the handler turns the message into a full stack trace.
- `error(message, level)`: level 1 (default) prefixes the position of the `error` call, level 2 the position of the caller of the function that called `error` (use it for argument validation in library functions), level 0 adds no position.
- `error` accepts any value. A table error passes through `pcall` untouched, which allows structured errors (`{code = "NotFound"}`), but no position or traceback is attached to it.
- `assert(value, message?)` throws `message` (default `assertion failed!`) when `value` is `false` or `nil`, otherwise returns `value`. The message expression is evaluated even on success, so do not build expensive strings there.
- Yielding inside `pcall`/`xpcall` is allowed in Luau. `ypcall` is deprecated.
- An uncaught error ends only the thread it happened in. Other event handlers, other scripts and later firings of the same connection keep running.
- `debug.traceback(message?, level?)` returns a human-readable stack; its format is not stable, never parse it. `debug.info(level, "sln")` returns script path, line and function name in a guaranteed format.
- `ScriptContext.Error(message, stackTrace, script)` fires for every unhandled script error on that side; use it for error reporting.

## Code
ModuleScript `ServerScriptService/Util/Retry`:
```lua
--!strict
-- ModuleScript: ServerScriptService/Util/Retry
local Retry = {}

export type Options = {
	attempts: number?, -- total tries, default 5
	baseDelay: number?, -- seconds before the second try, default 1
	maxDelay: number?, -- cap for one wait, default 30
	shouldRetry: ((err: any) -> boolean)?, -- return false to give up early
}

local function withTraceback(err: any): string
	return debug.traceback(tostring(err), 2)
end

-- Calls callback(...) until it succeeds. Yields between tries.
-- Returns true plus the callback results, or false plus the last error (a traceback string).
function Retry.call(options: Options, callback: (...any) -> ...any, ...: any): (boolean, ...any)
	local attempts = options.attempts or 5
	local baseDelay = options.baseDelay or 1
	local maxDelay = options.maxDelay or 30
	local lastError: any = nil

	for attempt = 1, attempts do
		local results = table.pack(xpcall(callback, withTraceback, ...))
		if results[1] then
			return true, table.unpack(results, 2, results.n)
		end
		lastError = results[2]
		if options.shouldRetry and not options.shouldRetry(lastError) then
			break
		end
		if attempt < attempts then
			local delay = math.min(maxDelay, baseDelay * 2 ^ (attempt - 1)) -- 1, 2, 4, 8 ...
			task.wait(delay * (0.75 + math.random() * 0.5)) -- +-25% jitter so servers do not retry in step
		end
	end
	return false, lastError
end

return Retry
```
Script in `ServerScriptService` using it:
```lua
--!strict
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local ServerScriptService = game:GetService("ServerScriptService")

local Retry = require(ServerScriptService.Util.Retry)

local store = DataStoreService:GetDataStore("PlayerData_v1")

local function loadProfile(userId: number): (boolean, any)
	return Retry.call({ attempts = 4, baseDelay = 2 }, function()
		return store:GetAsync(`user_{userId}`)
	end)
end

local ok, dataOrError = loadProfile(12345)
if not ok then
	warn("load failed, do NOT overwrite saved data:", dataOrError)
end

-- Structured error from your own code, with early exit from retrying
local function decodeConfig(json: string): { [string]: any }
	local decodedOk, value = pcall(HttpService.JSONDecode, HttpService, json)
	if not decodedOk or type(value) ~= "table" then
		error({ code = "BadConfig", detail = tostring(value) })
	end
	return value
end

local parsedOk, config = pcall(decodeConfig, "{not json")
if not parsedOk and type(config) == "table" and config.code == "BadConfig" then
	warn("config rejected:", config.detail)
end

-- Library-style validation: blame the caller's line with level 2
local function setVolume(volume: number)
	if type(volume) ~= "number" or volume < 0 or volume > 1 then
		error(`setVolume expects a number in 0..1, got {volume}`, 2)
	end
end
setVolume(0.5)
```

## Pitfalls
- A failed load is not an empty profile. Never treat `false` from a DataStore read as "new player"; kick or retry, otherwise the next save wipes real data.
- `pcall(obj:Method(arg))` calls the method first and passes its result to `pcall`. Write `pcall(obj.Method, obj, arg)` or a closure.
- Retrying a non-idempotent call (granting currency, `IncrementAsync`) can apply it twice when the first attempt succeeded but the reply was lost. Retry reads and idempotent writes only, or use an id to deduplicate.
- Retry loops yield for seconds. The player may have left meanwhile; re-check before using the result.
- Do not wrap whole systems in one `pcall`. It hides bugs. Wrap only the call that talks to the outside.
- `pcall` returning `true` only means no error was thrown; service calls can still return `nil`.
- Backoff with no cap or jitter turns one outage into synchronized request bursts and throttling.

## Verify in Studio
`Retry` was executed under the standalone Luau CLI with a fake `task.wait` (succeeded on the third try after waits of about 1 s and 2 s; gave up after `attempts`; stopped early when `shouldRetry` returned false) and passes strict analysis in both solvers. The DataStore usage has not been run in Studio; enable Studio API access before testing it.

Related: [[DataStore safety checklist]], Guide - Debugging Luau in Studio (planned), [[Pattern - Promise-style async in Luau]], [[Reference - task library scheduling]]
