---
title: Reference - Attributes vs ValueObjects vs tables
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/attributes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/properties.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/module.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, attributes, state, replication, data, brain/luau]
---
# Reference - Attributes vs ValueObjects vs tables

**Use when:** deciding where a piece of state lives: on an instance, in a value object, or in a Luau table.

## Key facts
Attributes
- `instance:SetAttribute(name, value)` creates or updates; setting `nil` removes it. `instance:GetAttribute(name)` returns the value or `nil`. `instance:GetAttributes()` returns a dictionary of all of them.
- Supported value types (Studio properties page): string, boolean, number, `UDim`, `UDim2`, `BrickColor`, `Color3`, `Vector2`, `Vector3`, `CFrame`, `NumberSequence`, `ColorSequence`, `NumberRange`, `Rect`, `Font`. An unsupported type throws. No tables, no Instance references, no functions.
- Names: letters and digits plus period, hyphen, slash and underscore; no spaces or other symbols; at most 100 characters; may not start with `RBX`.
- `instance.AttributeChanged` fires with the attribute name for any change, including removal. `instance:GetAttributeChangedSignal(name)` fires with no arguments for one attribute; repeated calls return the same signal. Read the new value with `GetAttribute` inside the handler.
- Attributes are saved with the place and are editable in the Properties window, so designers can tune them without opening code.
- Replication follows the instance: a server-side change reaches every client that has the instance. A client-side change stays on that client (standard replication rule; the attribute pages only state that values replicate so clients can read them).

Value objects (`IntValue`, `NumberValue`, `StringValue`, `BoolValue`, `ObjectValue`, `CFrameValue`, `Vector3Value`, `Color3Value`, `BrickColorValue`, `RayValue`)
- One instance per value, read and written through `.Value`. Their `Changed` event passes the new value (unlike `Instance.Changed`, which passes a property name).
- `ObjectValue.Value` holds an Instance reference, the one thing attributes cannot store.
- `Configuration` is a plain container class meant for grouping value objects.
- Heavier than attributes: each is a full instance with its own replication and memory cost.

Tables in ModuleScripts
- Hold anything: nested data, functions, per-player state. Not visible in Explorer, not replicated, not saved. Each side has its own copy of a module's table.

| Need | Use |
|---|---|
| Designer-tunable number or flag on a model (damage, cooldown, price) | Attribute |
| Small per-instance state clients should see (Health, Team, IsOpen, Owner user id) | Attribute set by the server |
| Reference to another instance | `ObjectValue`, or a tag plus lookup |
| leaderstats for the default player list | `IntValue`/`StringValue` under a `leaderstats` folder (recall) |
| Structured or large data (inventories, quest state) | Table on the server; send to the client through remotes |
| Shared constants and item definitions | Frozen table in a `ReplicatedStorage` ModuleScript |
| Secrets, anti-cheat state, anything the client must not read | Server-side table only |
| Values changing every frame | Local variables or tables; not attributes (each change replicates and fires signals) |

## How to do it
Script in `ServerScriptService`; doors are models tagged `Door` with attributes `IsOpen` (boolean) and `OpenSeconds` (number) set in Studio.
```lua
local CollectionService = game:GetService("CollectionService")

local DEFAULT_OPEN_SECONDS = 3

local function setUpDoor(door: Instance)
	-- defaults for doors that were not configured in Studio
	if door:GetAttribute("IsOpen") == nil then
		door:SetAttribute("IsOpen", false)
	end

	local prompt = door:FindFirstChildWhichIsA("ProximityPrompt", true)
	if not prompt then
		return
	end

	prompt.Triggered:Connect(function(player: Player)
		if door:GetAttribute("IsOpen") then
			return
		end
		local openSeconds = door:GetAttribute("OpenSeconds")
		if type(openSeconds) ~= "number" then
			openSeconds = DEFAULT_OPEN_SECONDS -- attributes are untyped: validate what you read
		end
		door:SetAttribute("IsOpen", true)
		door:SetAttribute("OpenedBy", player.UserId)
		task.wait(openSeconds)
		if door.Parent then
			door:SetAttribute("IsOpen", false)
			door:SetAttribute("OpenedBy", nil) -- removes the attribute
		end
	end)
end

for _, door in CollectionService:GetTagged("Door") do
	setUpDoor(door)
end
CollectionService:GetInstanceAddedSignal("Door"):Connect(setUpDoor)
```
LocalScript in `StarterPlayerScripts`: react to the replicated attribute.
```lua
local CollectionService = game:GetService("CollectionService")

local function watchDoor(door: Instance)
	local function refresh()
		local isOpen = door:GetAttribute("IsOpen") == true
		for _, descendant in door:GetDescendants() do
			if descendant:IsA("BasePart") then
				descendant.LocalTransparencyModifier = if isOpen then 0.7 else 0
			end
		end
	end
	door:GetAttributeChangedSignal("IsOpen"):Connect(refresh)
	refresh() -- the value may already be set when this runs
end

for _, door in CollectionService:GetTagged("Door") do
	watchDoor(door)
end
CollectionService:GetInstanceAddedSignal("Door"):Connect(watchDoor)
```

## Pitfalls
- Every attribute on a replicated instance is readable by exploiters, and a client can change its local copy. The server must never read back a value from the client's view; it reads its own.
- `GetAttribute` returns `nil` for a typo. Keep attribute names as constants in one shared module.
- An attribute set to a table throws; encode small lists as strings or use child instances or tags.
- Always call the handler once after connecting (`refresh()` above); the change may have happened before the connection existed.
- Numbers lose their "integer" flavour: attributes store doubles. Round when you need integers.
- Storing authoritative gameplay data only in attributes ties it to instance lifetime. When the instance is destroyed the data is gone. Keep the source of truth in a server table and mirror to attributes for display.

## Verify in Studio
Not run in Studio. On first use confirm: setting an attribute to a table errors, the client handler fires when the server flips `IsOpen`, and a client-side `SetAttribute` is not visible to the server.

Related: [[Pattern - CollectionService tag components]], Guide - Client server boundary basics (planned), [[Reference - Instance lifecycle and lookup]]
