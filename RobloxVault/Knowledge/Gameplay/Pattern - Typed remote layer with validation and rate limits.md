---
title: Pattern - Typed remote layer with validation and rate limits
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/remote.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RemoteEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RemoteFunction.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/security/security-tactics.md]
tags: [remotes, validation, rate-limit, security, brain/gameplay]
---
# Pattern - Typed remote layer with validation and rate limits

**Use when:** a game has more than two remotes. One module owns every remote, so no script creates or looks up remotes by hand, and no server handler runs before the arguments are checked.

## Key facts
- One definition table is the only place a remote is declared: name, kind, token bucket (`burst`, `perSecond`).
- The server creates the instances; clients `WaitForChild` them. Both sides `require` the same module.
- Every server handler is registered with a list of checks, one per argument. Wrong count, wrong type, NaN, out of range or over the rate limit: the call is dropped before the handler runs.
- Token bucket per player per remote: `tokens = min(burst, tokens + elapsed * perSecond)`, one token per call. Burst absorbs honest double clicks; the rate caps sustained spam.
- The engine's own limit is about 500 client to server requests per second per client, shared per remote type; a per-remote bucket has to be far below that to mean anything.
- Rejections return a short reason code for RemoteFunctions and nothing for events. Never return an error string or stack trace.

## Code

```lua
-- ModuleScript: ReplicatedStorage/Shared/Net   (required by server and client)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

type Def = { kind: "event" | "unreliable" | "function", burst: number, perSecond: number }
type Check = (value: any) -> boolean

-- The only place remotes are declared.
local DEFS: { [string]: Def } = {
	BuyItem = { kind = "function", burst = 3, perSecond = 1 },
	UseAbility = { kind = "event", burst = 5, perSecond = 4 },
	AimDirection = { kind = "unreliable", burst = 30, perSecond = 20 },
	Notify = { kind = "event", burst = 0, perSecond = 0 }, -- server to client only
}

local CLASS = { event = "RemoteEvent", unreliable = "UnreliableRemoteEvent", ["function"] = "RemoteFunction" }
local IS_SERVER = RunService:IsServer()

local folder: Instance
if IS_SERVER then
	folder = Instance.new("Folder")
	folder.Name = "Remotes"
	for name, def in DEFS do
		local remote = Instance.new(CLASS[def.kind])
		remote.Name = name
		remote.Parent = folder
	end
	folder.Parent = ReplicatedStorage
else
	folder = ReplicatedStorage:WaitForChild("Remotes")
end

local function get(name: string): any
	assert(DEFS[name], "unknown remote " .. name)
	return if IS_SERVER then folder:FindFirstChild(name) else folder:WaitForChild(name)
end

local Net = {}

-- Argument checks -----------------------------------------------------------
Net.check = {}

function Net.check.number(min: number, max: number, integer: boolean?): Check
	return function(v)
		return type(v) == "number" and v == v and v >= min and v <= max and (not integer or v % 1 == 0)
	end
end

function Net.check.string(maxLength: number): Check
	return function(v)
		return type(v) == "string" and #v <= maxLength
	end
end

function Net.check.boolean(): Check
	return function(v)
		return type(v) == "boolean"
	end
end

function Net.check.oneOf(list: { any }): Check
	local set = {}
	for _, item in list do
		set[item] = true
	end
	return function(v)
		return v ~= nil and set[v] == true
	end
end

function Net.check.instance(className: string): Check
	return function(v)
		return typeof(v) == "Instance" and v:IsA(className)
	end
end

function Net.check.vector3(maxMagnitude: number): Check
	return function(v)
		return typeof(v) == "Vector3" and v.X == v.X and v.Y == v.Y and v.Z == v.Z and v.Magnitude <= maxMagnitude
	end
end

-- Rate limiting -------------------------------------------------------------
local buckets: { [Player]: { [string]: { tokens: number, at: number } } } = {}

local function allow(player: Player, name: string, def: Def, now: number): boolean
	local mine = buckets[player]
	if not mine then
		mine = {}
		buckets[player] = mine
	end
	local bucket = mine[name]
	if not bucket then
		bucket = { tokens = def.burst, at = now }
		mine[name] = bucket
	end
	bucket.tokens = math.min(def.burst, bucket.tokens + (now - bucket.at) * def.perSecond)
	bucket.at = now
	if bucket.tokens < 1 then
		return false
	end
	bucket.tokens -= 1
	return true
end

-- Server API ----------------------------------------------------------------
function Net.handle(name: string, checks: { Check }, handler: (player: Player, ...any) -> ...any)
	assert(IS_SERVER, "Net.handle is server only")
	local def = DEFS[name]
	local remote = get(name)

	local function accept(player: Player, ...: any): boolean
		if not allow(player, name, def, os.clock()) then
			return false
		end
		local args = table.pack(...)
		if args.n ~= #checks then
			return false
		end
		for i, check in checks do
			if not check(args[i]) then
				return false
			end
		end
		return true
	end

	if def.kind == "function" then
		remote.OnServerInvoke = function(player: Player, ...: any)
			if not accept(player, ...) then
				return false, "rejected"
			end
			local ok, a, b = pcall(handler, player, ...)
			if not ok then
				warn(`[Net] {name} failed for {player.UserId}: {a}`)
				return false, "error"
			end
			return a, b
		end
	else
		remote.OnServerEvent:Connect(function(player: Player, ...: any)
			if accept(player, ...) then
				handler(player, ...)
			end
		end)
	end
end

function Net.fireClient(player: Player, name: string, ...: any)
	get(name):FireClient(player, ...)
end

function Net.fireAll(name: string, ...: any)
	get(name):FireAllClients(...)
end

-- Client API ----------------------------------------------------------------
function Net.fire(name: string, ...: any)
	get(name):FireServer(...)
end

function Net.invoke(name: string, ...: any): ...any
	return get(name):InvokeServer(...)
end

function Net.on(name: string, handler: (...any) -> ()): RBXScriptConnection
	return get(name).OnClientEvent:Connect(handler)
end

if IS_SERVER then
	Players.PlayerRemoving:Connect(function(player)
		buckets[player] = nil
	end)
end

Net._allow = allow -- exposed for tests
return Net
```

```lua
-- Script in ServerScriptService: a handler never sees unchecked arguments
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Net = require(ReplicatedStorage.Shared.Net)

local PRICES = { Sword = 100, Shield = 250 } -- price lives on the server

Net.handle("BuyItem", { Net.check.oneOf({ "Sword", "Shield" }), Net.check.number(1, 99, true) }, function(player, itemId, amount)
	local cost = PRICES[itemId] * amount
	-- check balance in server-held data, deduct, grant, then report
	return true, cost
end)
```

```lua
-- LocalScript
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Net = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Net"))
local ok, info = Net.invoke("BuyItem", "Sword", 1)
```

## Pitfalls
- A check that only tests `type(v) == "number"` lets NaN and infinity through; `v == v` rejects NaN and a finite range rejects infinity.
- Exact argument count is enforced. A trailing `nil` from the client shortens the count, so optional arguments need their own remote or a table argument checked field by field.
- Table arguments need a check that rejects unknown keys and bounds the number of entries, or a client can send megabytes.
- `Net.check.instance` proves the class, not ownership or distance. Check those in the handler.
- Type checks are not authorization. The handler still checks balance, cooldown, range and state.
- Do not create remotes at runtime per player; exploiters can fire any remote they can see, including ones meant for someone else.

## Verify in Studio
Not run in Studio. The token bucket and the checks were run in standalone Luau with a stubbed environment (burst, refill, NaN and range cases). In Studio check: the `Remotes` folder appears before the first client `require`; a spam loop of 100 calls gets through only `burst` times; a wrong-typed call returns `false, "rejected"`.

Related: [[Reference - Remote and bindable events]], [[Secure remotes checklist]], Checklist - Anti-exploit sanity checks by system (planned)
