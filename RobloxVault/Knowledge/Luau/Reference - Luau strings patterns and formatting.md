---
title: Reference - Luau strings patterns and formatting
type: reference
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/string.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/utf8.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/luau/strings.md, https://luau.org/performance/]
tags: [luau, strings, patterns, format, utf8, brain/luau]
---
# Reference - Luau strings patterns and formatting

**Use when:** parsing or building text: UI labels, keys, commands, timers, number displays.

## Key facts
- Strings are immutable byte sequences. `#s` and every `string.*` index count bytes, not characters. Indices are 1-based; negative indices count from the end.
- Interpolation: `` `Hello {name}, you have {coins + 1} coins` `` inserts `tostring` of each expression. Escape with `` \` `` and `\{`. An interpolated string cannot be used as a bare call argument without parentheses.
- `string.split(s, sep?)`: separator default `","`, matched literally (not a pattern). Empty pieces are kept: `"a,b,,c"` gives 4 parts; an empty input gives one empty string; an empty separator splits into single bytes.
- `string.find(s, pattern, init?, plain?)` returns start and end indices, then captures. `plain = true` turns patterns off and requires passing `init`.
- `string.match` returns captures (or the whole match). `string.gmatch` iterates matches. `string.gsub(s, pattern, repl, n?)` returns the new string and the number of replacements; `repl` may be a string (`%1`, `%0`), a table or a function.
- `string.rep(s, n)`, `string.sub(s, i, j)`, `string.byte(s, i?, j?)`, `string.char(...)`, `string.lower`, `string.upper`, `string.reverse`, `string.len`.
- Calling the library function (`string.byte(s)`) is faster than the method form (`s:byte()`) because built-in fast calls do not apply to method calls.

Patterns are not regex:
| Feature | Luau pattern |
|---|---|
| Classes | `%a` letters, `%d` digits, `%l` `%u` lower/upper, `%s` whitespace, `%w` alphanumeric, `%p` punctuation, `%x` hex, `.` any byte. Uppercase negates (`%D`). |
| Escape | `%` not backslash: `%.` `%-` `%(` `%%`. Magic characters: `^$()%.[]*+-?` |
| Quantifiers | `*` `+` greedy, `-` lazy, `?` optional. They apply to one character class only. |
| Missing | No alternation `a|b`, no `{n,m}`, no quantified groups `(ab)+`, no lookaround. |
| Extras | `%b()` balanced pair, `%f[set]` frontier (word boundary), `()` position capture, `^` and `$` anchors. |

`string.format` specifiers: `%d`/`%i` integer (a fractional number is truncated, `"%d"` of 3.5 gives `3`), `%u`, `%f` (`%.2f`), `%e`, `%g` shortest, `%x`/`%X` hex, `%o` octal, `%c` byte, `%s` string (a non-string argument throws; use `tostring` or `%*`), `%q` quoted Luau literal, `%*` any value via `tostring`, `%%` percent. Flags: `-` left-justify, `+` force sign, space, `#`, `0` zero-pad. Width then `.precision`: `%05d`, `%-8s`, `%8.3f`, `%.3s` (truncate string).

utf8: `utf8.len(s)` code points (returns `nil` plus the byte position on invalid data), `utf8.char(codepoints...)`, `utf8.codepoint(s, i?, j?)`, `utf8.codes(s)` iterator of byte position and code point, `utf8.offset(s, n, i?)` byte position of the n-th code point, `utf8.graphemes(s, i?, j?)` iterator of grapheme cluster byte ranges, `utf8.nfcnormalize`, `utf8.nfdnormalize`, `utf8.charpattern`.

## How to do it
Pure Luau ModuleScript, `ReplicatedStorage/Shared/Text`:
```lua
--!strict
local Text = {}

function Text.trim(s: string): string
	return (string.match(s, "^%s*(.-)%s*$")) :: string
end

-- 1234567 -> "1,234,567"
function Text.commas(n: number): string
	local digits = string.format("%d", math.abs(n))
	local grouped = string.reverse((string.gsub(string.reverse(digits), "(%d%d%d)", "%1,")))
	grouped = (string.gsub(grouped, "^,", ""))
	return if n < 0 then "-" .. grouped else grouped
end

-- 1532 -> "1.53K", 2500000 -> "2.5M"
local SUFFIXES = { "", "K", "M", "B", "T" }
function Text.abbreviate(n: number): string
	local tier = 1
	local value = math.abs(n)
	while value >= 1000 and tier < #SUFFIXES do
		value /= 1000
		tier += 1
	end
	local text = string.format("%.2f", value)
	text = (string.gsub(text, "%.?0+$", "")) -- drop trailing zeros
	return (if n < 0 then "-" else "") .. text .. SUFFIXES[tier]
end

-- 75 -> "01:15", 3671 -> "1:01:11"
function Text.clock(totalSeconds: number): string
	local seconds = math.max(0, math.floor(totalSeconds))
	local h, m, s = seconds // 3600, seconds % 3600 // 60, seconds % 60
	if h > 0 then
		return string.format("%d:%02d:%02d", h, m, s)
	end
	return string.format("%02d:%02d", m, s)
end

-- "/give Bob 50" -> "give", {"Bob", "50"}
function Text.parseCommand(message: string): (string?, { string })
	local name, rest = string.match(message, "^/(%a+)%s*(.*)$")
	if not name then
		return nil, {}
	end
	local args = {}
	for word in string.gmatch(rest :: string, "%S+") do
		table.insert(args, word)
	end
	return string.lower(name), args
end

-- "speed=16;jump=50" -> { speed = "16", jump = "50" }
function Text.parsePairs(s: string): { [string]: string }
	local result: { [string]: string } = {}
	for key, value in string.gmatch(s, "([%w_]+)=([^;]*)") do
		result[key] = value
	end
	return result
end

-- Literal search with no pattern surprises
function Text.contains(haystack: string, needle: string): boolean
	return string.find(haystack, needle, 1, true) ~= nil
end

-- Cut to at most maxChars code points without splitting a multi-byte character
function Text.truncate(s: string, maxChars: number): string
	local count = utf8.len(s)
	if not count or count <= maxChars then
		return s
	end
	local cut = utf8.offset(s, maxChars + 1) :: number
	return string.sub(s, 1, cut - 1) .. "..."
end

return Text
```

## Pitfalls
- A user string used as a pattern breaks on `.`, `-`, `%`, `(`. Use `plain = true` in `find`, or escape with `string.gsub(s, "%p", "%%%0")`.
- `gsub` returns two values; `table.insert(t, s:gsub(...))` passes the count as a third argument. Wrap in parentheses to keep only the string.
- `-` is lazy-zero-or-more in patterns: `"a-b"` matches `b`, `ab`, `aab`. Escape it for a literal dash.
- `string.sub` on UTF-8 text can cut a character in half and produce invalid text; cut at `utf8.offset` positions.
- Building a long string with `..` in a loop is O(n²). Collect pieces in a table and `table.concat`.
- `tostring(0.1 + 0.2)` prints `0.30000000000000004`. Format numbers for display with `%.2f` or `%d`.
- `string.format("%d", "12")` works (the string is converted), `string.format("%s", true)` throws.

## Verify in Studio
Format specifiers, `split` edge cases, the pattern examples and the utf8 calls were executed in the standalone Luau CLI; the `Text` module is checked there as well. Nothing was run in Studio. `utf8.graphemes` and the normalize functions are Roblox additions and were not exercised.

Related: [[Technique - buffer and string.pack for compact payloads]], [[Checklist - Luau performance idioms]], [[Reference - Luau tables and the table library]]
