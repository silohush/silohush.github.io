---
title: Pattern - CollectionService tag components
type: pattern
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CollectionService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/locations.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, collectionservice, tags, components, architecture, brain/luau]
---
# Pattern - CollectionService tag components

**Use when:** many instances share one behaviour (lava, doors, pickups, spinners, NPC spawners). One module binds the behaviour to every tagged instance instead of a script copied into each.

## Key facts
- Tags are strings on instances. Add in Studio (Tags section of Properties) or with `instance:AddTag(tag)` / `CollectionService:AddTag(instance, tag)`. Check with `instance:HasTag(tag)`, remove with `instance:RemoveTag(tag)`, list with `instance:GetTags()`.
- Tags are saved with the place and replicate from server to client. All tags on an instance replicate together: if the server changes any tag, tags a client added locally to that instance are overwritten.
- `CollectionService:GetTagged(tag)` returns an array of tagged instances that are descendants of the DataModel, in no guaranteed order. That includes tagged templates sitting in `ReplicatedStorage` or `ServerStorage`.
- `CollectionService:GetInstanceAddedSignal(tag)` fires when the tag is added to an instance in the DataModel, or when an already-tagged instance enters the DataModel (for example a clone being parented). It does not fire for instances that already qualified before you connected: always combine it with a `GetTagged` loop.
- `CollectionService:GetInstanceRemovedSignal(tag)` fires when the tag is removed or the instance leaves the DataModel (destroyed, parented to `nil`, streamed out on a client). Use it to release connections and tables.
- Repeated calls with the same tag return the same signal object.
- Newer API also on the page: `CollectionService:CreateCollection(query, root?)` returns a live `Collection` driven by a selector such as `"Part.KillBrick"`, root defaulting to Workspace. Not used here.
- The official script-location guidance recommends exactly this: tag instances and drive them from one ModuleScript rather than attaching scripts in Workspace.

## Code
ModuleScript `ReplicatedStorage/Shared/TagBinder`. Usable on server and client.
```lua
--!strict
-- ModuleScript: ReplicatedStorage/Shared/TagBinder
local CollectionService = game:GetService("CollectionService")
local Workspace = game:GetService("Workspace")

local TagBinder = {}

export type Component = { Destroy: (self: any) -> () }
export type Constructor = (instance: Instance) -> Component?

local function report(err: any): string
	return debug.traceback(tostring(err), 2)
end

-- Runs construct(instance) for every instance that has `tag` and sits under `root`
-- (default Workspace), now and in the future, and calls component:Destroy() when the
-- tag is removed or the instance leaves `root`. Returns a function that stops everything.
function TagBinder.bind(tag: string, construct: Constructor, root: Instance?): () -> ()
	local scope: Instance = root or Workspace
	local components: { [Instance]: Component } = {}
	local building: { [Instance]: boolean } = {}
	local watchers: { [Instance]: RBXScriptConnection } = {}
	local stopped = false

	local function destroyComponent(instance: Instance)
		local component = components[instance]
		if component then
			components[instance] = nil
			xpcall(component.Destroy, function(err)
				warn(`[TagBinder:{tag}] Destroy failed for {instance:GetFullName()}: {report(err)}`)
			end, component)
		end
	end

	local function evaluate(instance: Instance)
		local wanted = watchers[instance] ~= nil and instance:IsDescendantOf(scope)
		if not wanted then
			destroyComponent(instance)
			return
		end
		if components[instance] or building[instance] then
			return
		end
		building[instance] = true
		local ok, result = xpcall(construct, report, instance) -- may yield
		building[instance] = nil
		if not ok then
			warn(`[TagBinder:{tag}] constructor failed for {instance:GetFullName()}: {result}`)
			return
		end
		local component = result :: Component?
		if component then
			components[instance] = component
			-- the instance may have been untagged or moved while the constructor yielded
			if stopped or watchers[instance] == nil or not instance:IsDescendantOf(scope) then
				destroyComponent(instance)
			end
		end
	end

	local function onTagged(instance: Instance)
		if stopped or watchers[instance] then
			return
		end
		watchers[instance] = instance.AncestryChanged:Connect(function()
			evaluate(instance)
		end)
		evaluate(instance)
	end

	local function onUntagged(instance: Instance)
		local watcher = watchers[instance]
		if watcher then
			watcher:Disconnect()
			watchers[instance] = nil
		end
		destroyComponent(instance)
	end

	local addedConnection = CollectionService:GetInstanceAddedSignal(tag):Connect(onTagged)
	local removedConnection = CollectionService:GetInstanceRemovedSignal(tag):Connect(onUntagged)
	for _, instance in CollectionService:GetTagged(tag) do
		task.spawn(onTagged, instance)
	end

	return function()
		stopped = true
		addedConnection:Disconnect()
		removedConnection:Disconnect()
		for instance in table.clone(watchers) do
			onUntagged(instance)
		end
	end
end

return TagBinder
```
A component: ModuleScript `ServerScriptService/Components/Lava`. Tag parts `Lava`; optional number attribute `Damage`.
```lua
--!strict
local Players = game:GetService("Players")

local HIT_INTERVAL = 0.5 -- seconds between hits per player (starting value)
local DEFAULT_DAMAGE = 10

local Lava = {}
Lava.__index = Lava
Lava.Tag = "Lava"

type LavaData = {
	part: BasePart,
	damage: number,
	_lastHit: { [Player]: number },
	_touched: RBXScriptConnection?,
}
export type Lava = typeof(setmetatable({} :: LavaData, Lava))

function Lava.new(instance: Instance): Lava?
	if not instance:IsA("BasePart") then
		warn(`Lava tag on a non-part: {instance:GetFullName()}`)
		return nil -- TagBinder skips nil
	end
	local damage = instance:GetAttribute("Damage")
	local self: Lava = setmetatable({
		part = instance,
		damage = if type(damage) == "number" then damage else DEFAULT_DAMAGE,
		-- weak keys: a Player who left does not stay referenced by this table
		_lastHit = setmetatable({}, { __mode = "k" }) :: any,
		_touched = nil,
	}, Lava)
	self._touched = instance.Touched:Connect(function(otherPart)
		self:_onTouched(otherPart)
	end)
	return self
end

function Lava._onTouched(self: Lava, otherPart: BasePart)
	local character = otherPart.Parent
	if not (character and character:IsA("Model")) then
		return
	end
	local player = Players:GetPlayerFromCharacter(character)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not (player and humanoid) then
		return
	end
	local now = os.clock()
	if now - (self._lastHit[player] or 0) < HIT_INTERVAL then
		return
	end
	self._lastHit[player] = now
	humanoid:TakeDamage(self.damage)
end

function Lava.Destroy(self: Lava)
	if self._touched then
		self._touched:Disconnect()
		self._touched = nil
	end
	table.clear(self._lastHit)
end

return Lava
```
Binding it, from the server bootstrap Script in `ServerScriptService`:
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local TagBinder = require(ReplicatedStorage.Shared.TagBinder)

for _, module in ServerScriptService.Components:GetChildren() do
	if module:IsA("ModuleScript") then
		local component = require(module) :: any
		TagBinder.bind(component.Tag, component.new)
	end
end
```

## Pitfalls
- Without the `IsDescendantOf(Workspace)` scope, a tagged template in storage gets a live component. `TagBinder` scopes to Workspace by default; pass another root for UI or `ReplicatedStorage` content.
- Forgetting `Destroy` leaks one connection and one table per instance ever tagged. Everything the constructor connects, the component must disconnect.
- On the client with StreamingEnabled, instances stream in and out: components are constructed and destroyed repeatedly, and children may not have arrived when the constructor runs. Use `WaitForChild` with a timeout inside the constructor; the binder destroys the component if the instance left while it yielded.
- Client-side tags are local and can be wiped by a server tag change. Tag on the server.
- `Touched` fires many times per contact and for every touching part; rate-limit per player as above. Do damage on the server only.
- Constructor order between instances is arbitrary. Components must not assume another component already exists.
- One tag, one responsibility. Combine behaviours by giving an instance several tags, not by branching inside one component.

## Verify in Studio
`TagBinder` was executed in the standalone Luau CLI against fake instances and a fake CollectionService: existing tagged instances, later tags, a template moved into and out of scope, a constructor that errors, one that returns nil, an instance untagged while its constructor yields, and the stop function all behaved as described; it passes strict analysis in both solvers. `Lava` and the real CollectionService signals have not been run in Studio.

Related: [[Pattern - Events connections and a cleaner module]], [[Reference - Attributes vs ValueObjects vs tables]], Pattern - Single-entry bootstrap architecture (planned), [[Pitfalls - Memory leaks in Roblox Luau]]
