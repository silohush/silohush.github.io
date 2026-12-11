---
title: Reference - Luau iteration rules
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://luau.org/syntax/, https://luau.org/performance/, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/globals/LuaGlobals.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/control-structures.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [luau, iteration, loops, tables, brain/luau]
---
# Reference - Luau iteration rules

**Use when:** writing any loop over a table or Instance list, especially one that removes items while looping.

## Key facts
- Generalized iteration: `for key, value in t do`. No `pairs` or `ipairs` needed. luau.org recommends it as the default; its speed is comparable to `pairs`/`ipairs` and it skips one function call at loop start.
- Order guarantee for `for k, v in t`: indices `1..#t` first, in order, then all remaining keys in unspecified order. Every element is visited once.
- `ipairs(t)` walks `1, 2, 3...` and stops at the first `nil`. `for k, v in {1, 2, nil, 4}` visits 1, 2 and 4; `ipairs` visits 1 and 2 (checked in the Luau CLI).
- `pairs(t)` and `next, t` visit every key in unspecified order. `next(t)` returns the first key/value or `nil` for an empty table: `if next(t) == nil then` is the empty check.
- Numeric `for i = start, stop, step do`: bounds are evaluated once, `i` is a fresh local per iteration, step defaults to 1 and may be negative. `for i = 1, #t` is slightly slower than generalized iteration for reading elements.
- `__iter` metamethod: `for k, v in object do` calls `getmetatable(object).__iter(object)` once and iterates with the function it returns (plus state and initial value). It replaces Lua's `__pairs`/`__ipairs`, which Luau does not have.
- Iterating `nil` throws `attempt to iterate over a nil value`.
- Mutation during iteration: assigning to an existing key (including setting it to `nil`) is safe. Adding new keys is unspecified, with one exception: on a gap-free array, elements appended at `#t + 1` during the loop are visited in the same loop.
- `Instance:GetChildren()`, `GetDescendants()`, `Players:GetPlayers()` and `CollectionService:GetTagged()` return fresh arrays. Destroying or reparenting instances while looping over the returned array is safe. Their order is not guaranteed.
- `continue` skips to the next iteration; `break` exits. Both must be the last statement of their block.

## How to do it
Pure Luau; any script.
```lua
--!strict
local scores = { 50, 20, 90, 20, 10 }

-- Remove while iterating an array: walk backwards so shifts do not skip elements.
for index = #scores, 1, -1 do
	if scores[index] < 30 then
		table.remove(scores, index)
	end
end
print(table.concat(scores, ",")) --> 50,90

-- Or filter in one forward pass, in place, O(n), order kept.
local function filterInPlace<T>(list: { T }, keep: (T) -> boolean)
	local kept = 0
	for index = 1, #list do
		local value = list[index]
		if keep(value) then
			kept += 1
			list[kept] = value
		end
	end
	for index = #list, kept + 1, -1 do
		list[index] = nil
	end
end

-- Dictionary: clearing the current key is allowed.
local cooldowns: { [string]: number } = { dash = 1.5, heal = 0, blast = 0 }
for name, remaining in cooldowns do
	if remaining <= 0 then
		cooldowns[name] = nil
	end
end

-- Sorted traversal of a dictionary: collect keys, sort, then index.
local prices = { sword = 100, apple = 5, shield = 80 }
local names = {}
for name in prices do
	table.insert(names, name)
end
table.sort(names)
for _, name in names do
	print(name, prices[name]) --> apple 5, shield 80, sword 100
end

-- Custom container that iterates its items directly.
local Bag = {}
Bag.__index = Bag
Bag.__iter = function(self)
	return next, self._items
end

local bag = setmetatable({ _items = { "rope", "torch" } }, Bag)
for slot, item in bag do
	print(slot, item) --> 1 rope, 2 torch
end

-- Stateless closure iterator: pairs of neighbours.
local function adjacent<T>(list: { T }): () -> (T?, T?)
	local index = 0
	return function()
		index += 1
		if index >= #list then
			return nil, nil
		end
		return list[index], list[index + 1]
	end
end

for a, b in adjacent({ 1, 2, 3 }) do
	print(a, b) --> 1 2, then 2 3
end
```

## Pitfalls
- `table.remove(t, i)` inside a forward `for i, v in t` skips the element that slides into slot `i`. Go backwards or use the in-place filter.
- Inserting new keys into a dictionary while iterating it may skip or repeat entries. Collect additions in a second table and merge afterwards.
- Arrays with holes: `#t`, `ipairs` and numeric loops stop early or pick an arbitrary border. Never store `nil` in an array; use a sentinel such as `false`.
- Do not rely on dictionary order, not even between two runs of the same server. Sort keys when order matters (UI lists, saved data diffs).
- A handler that yields inside a loop over live state (`for _, player in Players:GetPlayers() do task.wait() ... end`) may act on players that have left. Re-check after each yield.
- Closures created in a loop capture that iteration's variables, which is usually what you want; capturing a variable declared outside the loop shares one value.

## Verify in Studio
The ordering, `ipairs` versus generalized iteration on holes, deletion during iteration, append-during-iteration and `__iter` behaviours were executed in the standalone Luau CLI, as was the block above. Nothing was run in Studio.

Related: [[Reference - Luau tables and the table library]], [[Checklist - Luau performance idioms]], [[Reference - Instance lifecycle and lookup]]
