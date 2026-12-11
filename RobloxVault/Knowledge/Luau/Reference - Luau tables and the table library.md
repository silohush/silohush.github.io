---
title: Reference - Luau tables and the table library
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/table.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/tables.md, https://luau.org/performance/, https://luau.org/syntax/]
tags: [luau, tables, arrays, library, brain/luau]
---
# Reference - Luau tables and the table library

**Use when:** choosing a data layout, or before calling a `table.*` function whose cost or edge cases you are not sure of.

## Key facts
- One type, two storage parts: an array part (keys `1..n`) and a hash part (everything else). Arrays are 1-based.
- `#t` returns a border: an index `n` where `t[n] ~= nil` and `t[n+1] == nil`. With holes any border may be returned, so `#` is only meaningful on gap-free arrays. Measured in the Luau CLI: `#{1, 2, nil, 4}` gives 4, and setting `t[2] = nil` in `{1, 2, 3}` still gives 3.
- `#t` is effectively constant time; Luau caches the length and keeps element `#t` in the array part.
- Dictionaries have no length. Count with a loop or keep a counter.
- Setting a key to `nil` removes it. `nil` cannot be stored as a value or used as a key. NaN cannot be a key.
- Tables are references: assignment and argument passing never copy.

| Function | Behaviour | Cost |
|---|---|---|
| `table.insert(t, v)` | append at `#t + 1` | O(1) |
| `table.insert(t, pos, v)` | shifts `pos..#t` up | O(n) |
| `table.remove(t)` | pops the last element, returns it | O(1) |
| `table.remove(t, pos)` | shifts later elements down, returns removed value | O(n) |
| `table.find(t, v, init?)` | linear search of the array part, returns index or `nil` | O(n) |
| `table.clone(t)` | shallow, unfrozen copy (nested tables are shared) | O(n) |
| `table.freeze(t)` | shallow read-only; writes throw `attempt to modify a readonly table`; returns `t` | O(1) |
| `table.isfrozen(t)` | boolean | O(1) |
| `table.create(n, v?)` | array pre-sized to `n`, optionally filled with `v` (the same reference in every slot) | O(n) |
| `table.clear(t)` | removes every key, keeps the allocated array capacity for reuse | O(n) |
| `table.move(src, a, b, t, dst?)` | copies `src[a..b]` to `dst[t..]`; `dst` defaults to `src`; ranges may overlap; returns `dst` | O(n) |
| `table.concat(t, sep?, i?, j?)` | joins strings and numbers; any other element type throws | O(n) |
| `table.sort(t, comp?)` | in place, not stable; `comp(a, b)` must return true only when `a` goes strictly before `b` | O(n log n) |
| `table.pack(...)` / `table.unpack(t, i?, j?)` | pack stores the count in field `n` | O(n) |
| `table.maxn(t)` | largest positive numeric key, ignores gaps | O(n) |

- Deprecated: `table.foreach`, `table.foreachi`, `table.getn`. Use a `for` loop and `#`.

## How to do it
Pure Luau, runs anywhere (shown as a ModuleScript in `ReplicatedStorage`):
```lua
--!strict
local TableUtil = {}

-- O(1) removal when order does not matter: move the last element into the hole.
function TableUtil.swapRemove<T>(list: { T }, index: number): T?
	local count = #list
	if index < 1 or index > count then
		return nil
	end
	local removed = list[index]
	list[index] = list[count]
	list[count] = nil
	return removed
end

-- Recursive copy for plain data (no cycles, no metatables).
function TableUtil.deepCopy(value: any): any
	if type(value) ~= "table" then
		return value
	end
	local copy = table.clone(value)
	for key, inner in copy do
		if type(inner) == "table" then
			copy[key] = TableUtil.deepCopy(inner)
		end
	end
	return copy
end

-- Read-only config: freeze every level.
function TableUtil.deepFreeze<T>(root: T): T
	for _, inner in root :: any do
		if type(inner) == "table" and not table.isfrozen(inner) then
			TableUtil.deepFreeze(inner)
		end
	end
	return table.freeze(root :: any)
end

function TableUtil.count(dictionary: { [any]: any }): number
	local total = 0
	for _ in dictionary do
		total += 1
	end
	return total
end

-- Append all of `extra` to `list` without a Luau-side loop.
function TableUtil.extend<T>(list: { T }, extra: { T }): { T }
	return table.move(extra, 1, #extra, #list + 1, list)
end

-- Sort descending by score, ties by name, never returns true for equal items.
function TableUtil.sortByScore(entries: { { name: string, score: number } })
	table.sort(entries, function(a, b)
		if a.score ~= b.score then
			return a.score > b.score
		end
		return a.name < b.name
	end)
end

return TableUtil
```

## Pitfalls
- `table.remove(t, 1)` in a loop is O(n²). For queues keep head and tail indices, or use `swapRemove` when order is free.
- A comparator using `<=` or `>=` breaks the strict ordering rule. The documented failure is the error `invalid order function for sorting`, but small arrays may sort silently into a wrong order instead.
- `table.insert(t, pos, v)` with `pos` beyond `#t + 1` does not throw; it writes `t[pos]` and leaves a hole (`#t` unchanged in the CLI test).
- `table.create(10, {})` puts one shared table in all ten slots.
- `table.freeze` is shallow and permanent. There is no unfreeze; clone to get a writable copy.
- Mixed tables (array part plus string keys) lose the string keys or the array order when sent through remotes, bindables or DataStores. Keep each table purely one kind.
- `table.find` only walks `1..#t`. It never finds values stored under string keys.

## Verify in Studio
The module was syntax- and type-checked with the standalone Luau tools and the listed `#`, `freeze`, `clone`, `insert` and `sort` behaviours were executed in the Luau CLI, not in Studio. Re-run the hole and comparator cases in the Studio command bar if a build depends on them.

Related: [[Reference - Luau iteration rules]], [[Checklist - Luau performance idioms]], [[Reference - Luau type annotations and strict mode]]
