---
title: Reference - Instance lifecycle and lookup
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Debris.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Object.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, instance, lifecycle, lookup, replication, brain/luau]
---
# Reference - Instance lifecycle and lookup

**Use when:** creating, cloning, finding or removing instances from code.

## Key facts
Creation
- `Instance.new(className)` returns an unparented instance. Set every property first and `Parent` last: a server-created object starts replicating when it enters a replicated container, so parenting last sends one complete object instead of a stream of property changes. Children added to a not-yet-parented model can be parented at any time.
- Do not use the second `parent` argument of `Instance.new`; it parents before the properties are set.
- `instance:Clone()` copies the instance and its descendants, returns the copy with `Parent = nil`. Descendants with `Archivable = false` are skipped; if the root is not `Archivable`, `Clone` returns `nil`. References between cloned objects point at the copies; references to outside objects are kept.

Removal
- `instance:Destroy()` sets `Parent` to `nil`, locks `Parent` (assigning it afterwards throws), disconnects all connections on the instance and destroys all descendants. It is the correct disposal call. Variables still pointing at it keep a dead object alive; set them to `nil`.
- `instance.Parent = nil` only removes it from the tree. Connections stay, it can be re-parented later. Use it for pooling or temporarily hiding, never as disposal.
- `instance:ClearAllChildren()` destroys all children and their descendants.
- `Destroying` fires just before destruction with immediate signals, and may be deferred until after it with deferred signals.
- `Debris:AddItem(instance, lifetime)`: default lifetime 10 seconds, does not yield, and still destroys the instance if the calling script is disabled or destroyed. `Debris` holds at most 1,000 items; beyond that the oldest are destroyed immediately.

Lookup
- `parent:FindFirstChild(name, recursive?)` returns the child or `nil` immediately. `recursive = true` searches all descendants (slow on big trees). The docs measure it at about 20% slower than dot access and about 8 times slower than using a stored reference.
- `parent.Name` (dot access) throws if the child is missing, and a property with the same name wins over a child.
- `parent:WaitForChild(name, timeout?)` yields until the child exists. With `timeout` it returns `nil` after that many seconds. Without `timeout`, after 5 seconds it prints the "Infinite yield possible" warning and keeps waiting.
- By class: `FindFirstChildOfClass(className)` exact class; `FindFirstChildWhichIsA(className, recursive?)` class or subclass. Upwards: `FindFirstAncestor(name)`, `FindFirstAncestorOfClass`, `FindFirstAncestorWhichIsA`.
- `FindFirstDescendant` is listed but the docs say it is disabled; use `FindFirstChild(name, true)`.
- `GetChildren()` returns a new array of direct children. `GetDescendants()` returns a new array of every descendant, in no guaranteed order; the cost grows with tree size (allocation plus traversal), so never call it per frame on `Workspace`.
- `QueryDescendants(selector)` filters descendants with a CSS-like selector: `ClassName`, `.Tag`, `#Name`, `[Property = value]`, `[$Attribute]`, `[$Attribute = value]`, `:not(...)`, combinable as in `Model.Apple[$Variety = Fuji]`.
- `IsA(className)` respects inheritance; `ClassName` is the exact class. `IsDescendantOf(ancestor)`, `IsAncestorOf(descendant)`, `GetFullName()` for logs.

## How to do it
Script in `ServerScriptService`.
```lua
local Debris = game:GetService("Debris")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

-- Build first, parent last
local function createPickup(position: Vector3): Part
	local part = Instance.new("Part")
	part.Name = "Pickup"
	part.Size = Vector3.new(2, 2, 2)
	part.Anchored = true
	part.CanCollide = false
	part.Position = position

	local light = Instance.new("PointLight")
	light.Range = 12
	light.Parent = part -- fine: part is not in the data model yet

	part.Parent = Workspace
	return part
end

-- Clone a template that only the server can see, configure, then parent
local function spawnEnemy(spawnCFrame: CFrame): Model?
	local template = ServerStorage:FindFirstChild("EnemyTemplate")
	if not (template and template:IsA("Model")) then
		warn("EnemyTemplate missing from ServerStorage")
		return nil
	end
	local enemy = template:Clone()
	enemy:PivotTo(spawnCFrame)
	enemy.Parent = Workspace
	return enemy
end

-- Timed removal that survives this script being stopped
local spark = createPickup(Vector3.new(0, 5, 0))
Debris:AddItem(spark, 3)

-- Safe lookups
local map = Workspace:WaitForChild("Map", 10) -- nil after 10 s instead of hanging
if map then
	local door = map:FindFirstChild("Door")
	local firstSpawn = map:FindFirstChildWhichIsA("SpawnLocation", true)
	print(door, firstSpawn)

	-- One pass over descendants at startup, cache what you need
	local lamps = {}
	for _, descendant in map:GetDescendants() do
		if descendant:IsA("PointLight") then
			table.insert(lamps, descendant)
		end
	end
	print(#lamps, "lamps cached")
end

-- Pooling: Parent = nil keeps the object alive for reuse
local pool: { Part } = {}
local function release(part: Part)
	part.Parent = nil
	table.insert(pool, part)
end
local function acquire(position: Vector3): Part
	local part = table.remove(pool) or createPickup(position)
	part.Position = position
	part.Parent = Workspace
	return part
end
release(acquire(Vector3.new(10, 5, 0)))

print(spawnEnemy(CFrame.new(0, 10, 0)))
```

## Pitfalls
- `WaitForChild` on the server for objects that exist at edit time is unnecessary; use it on the client (replication order is not guaranteed) and for things created at runtime.
- `WaitForChild` without a timeout inside a ModuleScript body can hang every script that requires the module.
- `Parent = nil` without `Destroy` leaks the instance if any reference or connection remains.
- After `Destroy`, `instance.Parent` is `nil` but properties still read; `if instance.Parent then` is the usual liveness check, and re-parenting throws.
- Client-created instances exist only on that client. Server scripts cannot see them.
- With StreamingEnabled, parts far from the player may be absent on the client; `FindFirstChild` returning `nil` there is normal.
- Names are not unique. `FindFirstChild` returns the first match in an unspecified order; give lookup targets unique names or use tags or attributes.

## Verify in Studio
Not run in Studio. On first use check the pooled part reappears, that `Debris` removes the spark after about 3 seconds, and that the 10 second `WaitForChild` returns `nil` when `Map` is absent.

Related: [[Reference - Attributes vs ValueObjects vs tables]], [[Pattern - Events connections and a cleaner module]], [[Pitfalls - Memory leaks in Roblox Luau]], Guide - Client server boundary basics (planned)
