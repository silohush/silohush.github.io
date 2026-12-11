---
title: Guide - Testing Roblox code
type: guide
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/testez/master/README.md, https://raw.githubusercontent.com/Roblox/testez/master/docs/getting-started/writing-tests.md, https://raw.githubusercontent.com/Roblox/testez/master/docs/api-reference.md, https://raw.githubusercontent.com/jsdotlua/jest-lua/main/README.md, https://raw.githubusercontent.com/jsdotlua/jest-lua/main/docs/docs/GettingStarted.md, https://raw.githubusercontent.com/rojo-rbx/run-in-roblox/master/README.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/testing-modes.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [testing, testez, jest, lune, ci, brain/studio]
---
# Guide - Testing Roblox code

**Use when:** deciding what to unit test in a Roblox game, how to lay the tests out and where they can run.

## Key facts
- **TestEZ**: spec files are ModuleScripts named `*.spec` that return a function. `describe`, `it`, `expect` and the hooks `beforeAll`, `afterAll`, `beforeEach`, `afterEach` are injected. Matchers: `expect(x).to.equal(y)`, `.never.to.equal`, `.to.be.near(n, limit)`, `.to.be.ok()`, `.to.be.a("number")`, `.to.throw()`. Run with `TestEZ.TestBootstrap:run({ folder })`.
- **Jest-Lua** (version read: 3.10.0): runs only inside Roblox. Wally dev-dependencies `Jest = "jsdotlua/jest@3.10.0"` and `JestGlobals = "jsdotlua/jest-globals@3.10.0"`. Globals come from `require(JestGlobals)`. A `jest.config.lua` returns `{ testMatch = { "**/*.spec" } }`. Start with `runCLI(root, { verbose = false, ci = false }, { root }):awaitStatus()`.
- **run-in-roblox**: `run-in-roblox --place build.rbxlx --script run-tests.lua` opens Studio, runs one script and pipes output to the terminal.
- **Lune** runs plain Luau outside Roblox: no instances, no services unless you fake them.
- **Open Cloud Luau execution** runs a script against a published place without Studio ([[Reference - Open Cloud essentials]]).
- **StudioTestService** (plugin security) can start test sessions from a plugin: `ExecutePlayModeAsync(args)`, `ExecuteRunModeAsync(args)`, `ExecuteMultiplayerTestAsync(numPlayers, args)`; the running game reads `GetTestArgs()` and returns a value with `EndTest(value)`.

## What to test
| Test it | Why | Where it runs |
|---|---|---|
| Pure rules: damage, prices, drop tables, level curves, cooldown maths | most bugs, no engine needed | Lune or the vault's `Tools/lua_test.py`, also Studio |
| Data migration and default merging | data loss is the costliest bug | Lune with a fake store |
| Remote argument validators | exploit surface | Lune |
| Purchase handler logic (grant once, idempotent) | money | Lune with a fake player and store |
| Wiring: remotes exist, UI opens, a round completes | integration | Studio playtest, StudioTestService or the MCP playtest tools |

Do not unit test engine behaviour (physics, replication, tween timing). Check those by playing.

## How to do it
Keep rules in ModuleScripts that take their services as arguments, so a test can pass fakes.
```lua
-- ModuleScript: ReplicatedStorage.Shared.Wallet
local Wallet = {}
Wallet.__index = Wallet

function Wallet.new(store, clock)
	return setmetatable({ store = store, clock = clock }, Wallet)
end

function Wallet:spend(userId: number, price: number): boolean
	if price <= 0 or price ~= math.floor(price) then
		return false
	end
	local coins = self.store:get(userId, "coins") or 0
	if coins < price then
		return false
	end
	self.store:set(userId, "coins", coins - price)
	return true
end

return Wallet
```
```lua
-- ModuleScript: ReplicatedStorage.Shared.Wallet.spec  (TestEZ)
return function()
	local Wallet = require(script.Parent)

	local function fakeStore(start)
		local data = { coins = start }
		return {
			get = function(_, _userId, key) return data[key] end,
			set = function(_, _userId, key, value) data[key] = value end,
		}
	end

	describe("spend", function()
		it("takes coins when affordable", function()
			local store = fakeStore(100)
			local wallet = Wallet.new(store, os.clock)
			expect(wallet:spend(1, 40)).to.equal(true)
			expect(store:get(1, "coins")).to.equal(60)
		end)

		it("rejects negative, fractional and unaffordable prices", function()
			local wallet = Wallet.new(fakeStore(10), os.clock)
			expect(wallet:spend(1, -5)).to.equal(false)
			expect(wallet:spend(1, 2.5)).to.equal(false)
			expect(wallet:spend(1, 11)).to.equal(false)
		end)
	end)
end
```
```lua
-- Script in ServerScriptService, used only in a test place: runs every spec.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TestEZ = require(ReplicatedStorage.Packages.TestEZ)
TestEZ.TestBootstrap:run({ ReplicatedStorage.Shared })
```
Test doubles for services: pass a table with the same method names the code calls (`GetAsync`, `SetAsync`, `UpdateAsync` for a data store; a clock function instead of `os.clock`; a list of fake players with `UserId` and `Name`). Never reach for `game:GetService` inside a rule module.

## Pitfalls
- A spec that requires a module using `game` at load time cannot run in Lune. Move service access into an init function.
- Fakes that always succeed hide the real failure modes. Give the fake store a switch that makes `UpdateAsync` error and test the retry path.
- Tests that depend on `task.wait` timing are flaky; inject the clock and step it.
- Shipping the test runner Script in the live place wastes server start time. Keep it in a separate test place or behind `RunService:IsStudio()`.
- The TestEZ wally package path `Packages.TestEZ` depends on your `wally.toml` alias.

## Verify in Studio
Nothing here has been run. On first use confirm the runner prints a pass and fail count, then break one assertion on purpose to see a failure.

Related: [[Workflow - Gameplay logic tests]], [[Example - Gameplay logic]], [[Reference - Studio testing modes]], [[Reference - Luau tooling outside Studio]]
