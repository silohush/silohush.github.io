---
title: Pattern - Currency abbreviation and income rate
type: pattern
region: ui
status: docs-read
verified: 2026-12-12
tags: [ui, currency, number-format, simulator, brain/ui]
---
# Pattern - Currency abbreviation and income rate

**Use when:** a simulator shows large numbers (clip 13078 in [[Intake log - batch 5]]: money `$245T`, income `+460B/s`). Function below was run against a Lua 5.5 interpreter (not Luau) with these cases: 0, 999, 1000 -> 1K, 1234 -> 1.23K, 245e12 -> 245T, 999999 -> 999.99K, 1e6 -> 1M, -1500 -> -1.5K, 2.5e36 -> 2.50e+36, inf -> MAX. Luau compound assignments (`/=`, `+=`) are used and are valid Luau.

```lua
local SUFFIXES = { "", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc" }

local function abbreviate(n: number): string
	if n ~= n or n == math.huge then return "MAX" end
	local sign = n < 0 and "-" or ""
	n = math.abs(n)
	if n < 1000 then
		return sign .. tostring(math.floor(n))
	end
	if n >= 1e36 then
		return sign .. string.format("%.2e", n)
	end
	local tier, scaled = 0, n
	while scaled >= 1000 and tier < #SUFFIXES - 1 do
		scaled /= 1000
		tier += 1
	end
	local text = string.format("%.2f", math.floor(scaled * 100 + 1e-6) / 100)
	text = string.gsub(text, "%.?0+$", "")
	return sign .. text .. SUFFIXES[tier + 1]
end

return abbreviate
```

## Rules
- A loop beats `math.log10`: `log(1000)/log(10)` is 2.9999999999999996 and picks the wrong tier.
- Round **down** (floor), so a player never sees more than they own.
- Doubles lose integer exactness above 2^53 (about 9e15). For currencies that reach `T` and beyond, store as a double on purpose and treat counts as approximate, or keep mantissa and exponent as two numbers. DataStore accepts numbers, but check [[Reference - DataStore limits and budgets]].
- Income line: `"+" .. abbreviate(rate) .. "/s"`, smaller font under the balance, recomputed when the rate changes, not each frame.
- Tween the displayed number toward the real one (0.25 s) instead of snapping; see [[Pattern - UI motion library]].
- Text patterns and format: [[Reference - Luau strings patterns and formatting]].
