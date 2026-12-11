---
title: Reference - Luau type annotations and strict mode
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://luau.org/types/, https://luau.org/types/basic-types/, https://luau.org/types/generics/, https://luau.org/types/object-oriented-programs/, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/type-checking.md]
tags: [luau, types, strict, modules, brain/luau]
---
# Reference - Luau type annotations and strict mode

**Use when:** writing any ModuleScript API, or when Script Analysis shows a type warning you do not understand.

## Key facts
- Mode comment on the first line: `--!nocheck` (no analysis), `--!nonstrict` (default; unknown things become `any`), `--!strict` (everything inferred and checked). Unknown directives are silently ignored, so a typo such as `--!nostrict` does nothing.
- Types are erased at runtime. They never validate data. Arguments arriving over a RemoteEvent still need `typeof` checks.
- Annotation forms: `local n: number`, `function f(a: string, b: number?): boolean`, arrays `{T}`, dictionaries `{[K]: V}`, shapes `{id: string, hp: number}`, functions `(number, string) -> boolean`, variadics `...number`, multiple returns `(boolean, string)`.
- `T?` is `T | nil`. Unions use `|`, intersections `&`. String and boolean literals are types: `"Idle" | "Run"`, `true`.
- `any` turns checking off for that value. `unknown` accepts everything but must be refined before use. `never` has no values.
- Generics: `function first<T>(list: {T}): T?`, `type Result<T> = ...`. Functions cannot give generics default values; type aliases can (`type Box<T = number>`).
- `typeof(expr)` in a type position gives the inferred type of an expression: `type Config = typeof(DEFAULTS)`.
- Cast with `value :: Type`. The two types must be related (one a subtype of the other) or one must be `any`. On a multi-return call a cast keeps only the first value.
- Refinement narrows a type inside a branch: truthiness (`if x then`), `type(x) == "string"`, `typeof(x) == "Vector3"`, `inst:IsA("BasePart")`, `assert(x)`.
- Every Roblox class and datatype is a type by name (`Part`, `Player`, `RaycastResult`, `Enum.Material`). A subclass passes where a parent class is expected.
- `export type Name = ...` in a ModuleScript makes the type reachable as `Module.Name` in a script that did `local Module = require(...)`.

## Code
ModuleScript `ReplicatedStorage/Shared/Inventory`:
```lua
--!strict
export type Rarity = "Common" | "Rare" | "Epic"
export type Item = {
	id: string,
	name: string,
	rarity: Rarity,
	stack: number,
	expiresAt: number?, -- optional field
}
export type Result<T> = { ok: true, value: T } | { ok: false, error: string }

local Inventory = {}

local RARITY_WEIGHT: { [Rarity]: number } = { Common = 1, Rare = 5, Epic = 20 }

function Inventory.find(items: { Item }, id: string): Item?
	for _, item in items do
		if item.id == id then
			return item
		end
	end
	return nil
end

function Inventory.add(items: { Item }, item: Item): Result<number>
	if item.stack <= 0 then
		return { ok = false, error = "stack must be positive" }
	end
	table.insert(items, item)
	return { ok = true, value = #items }
end

function Inventory.totalWeight(items: { Item }): number
	local total = 0
	for _, item in items do
		total += RARITY_WEIGHT[item.rarity] * item.stack
	end
	return total
end

return Inventory
```
Script in `ServerScriptService` that consumes it:
```lua
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Inventory = require(ReplicatedStorage.Shared.Inventory)
type Item = Inventory.Item

local DEFAULTS = { maxSlots = 20, allowTrade = false }
type Settings = typeof(DEFAULTS)

local bag: { Item } = {}
local sword: Item = { id = "sword_01", name = "Sword", rarity = "Rare", stack = 1 }

local result = Inventory.add(bag, sword)
if result.ok then
	print("slot", result.value) -- narrowed to the success shape
else
	warn(result.error)
end

local found = Inventory.find(bag, "sword_01")
if found then
	print(found.name) -- Item, not Item?
end

-- FindFirstChild returns Instance?; refine before touching Part members
local door = Workspace:FindFirstChild("Door")
if door and door:IsA("BasePart") then
	door.Transparency = 0.5
end

local function applySettings(settings: Settings)
	print(settings.maxSlots)
end
applySettings(DEFAULTS)
```

## Pitfalls
- `local part = thing :: BasePart` silences the checker but does nothing at runtime. Prefer `IsA` when the value comes from the data model.
- Adding fields to a table after it was created is where strict mode complains most. Declare the full shape in an annotation (optional fields with `?`) instead of growing the table later.
- An un-annotated `local list = {}` gets its element type from how it is used first. Annotate empty containers: `local list: {Item} = {}`.
- Module cycles break type inference as well as `require`. Luau's documented escape is `require(Module) :: any`, which also throws the types away.
- Do not trust a `Player`-typed parameter on a remote handler beyond the first argument: the engine supplies the player, the client supplies everything else.

## Verify in Studio
Both blocks pass `luau-analyze --mode=strict` in the standalone Luau tools with the Roblox globals stubbed out; they have not been opened in Studio. On first use, check the Script Analysis window is clean and hover `result.value` to confirm the narrowing.

Related: [[Pattern - Luau metatable classes with typed methods]], [[Guide - ModuleScript structure and require rules]], Guide - Luau style guide (planned), [[Secure remotes checklist]]
