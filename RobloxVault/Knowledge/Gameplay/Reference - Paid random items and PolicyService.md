---
title: Reference - Paid random items and PolicyService
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/paid-random-items.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PolicyService.yaml]
tags: [monetization, policy, loot, odds, compliance, brain/gameplay]
---
# Reference - Paid random items and PolicyService

**Use when:** a game has eggs, crates, spins, gacha, luck boosts, pity, or random upgrades that can be reached with Robux, directly or through any currency that Robux can buy.

## Key facts
- "Paid random item" covers: capsule items (egg, chest, wheel), enhancement items with a random result, combination items with a chance, and **probability modifiers** (luck boosts, pity systems, rate-up items).
- Indirect payment counts: Robux to gems to keys to crate is still paid.
- **Odds disclosure is mandatory** before purchase: every possible outcome with its numerical odds.
  - Shown as probability percentages; all final outcomes must sum to exactly 100%.
  - Long decimals may be rounded to four or more decimal places below the first non-zero digit, with a disclaimer such as "Probabilities are rounded; total of displayed individual probabilities may not equal 100%."
  - Too many outcomes for the 3D view: a pop-up opened by a visible control labelled "Info" or "Details". A bare (i) icon is not enough.
  - Many items with equal odds: one line "Odds for each item listed below: X%" is acceptable.
  - If an outcome can only be obtained once per user, the remaining odds shown to that user must be updated.
  - A paid luck item must state its numerical effect before purchase, and while it is active the displayed odds must be the user's **real current odds**.
- Random rewards earned without Robux or Robux-buyable currency (a key found in the world) need no disclosure.
- `PolicyService:GetPolicyInfoForPlayerAsync(player)` (yields, can throw; server for any player, client for the local player only) returns a dictionary including:
  - `ArePaidRandomItemsRestricted: boolean` - when true the player must not interact with paid random item generators.
  - `IsPaidItemTradingAllowed: boolean` - when false the player must not trade paid items or their outcomes.
  - also `AreAdsAllowed`, `IsEligibleToPurchaseSubscription`, `IsContentSharingAllowed`, `IsSubjectToChinaPolicies` and others.
- Accepted treatments for restricted players: an unpaid earnable path; a fixed, disclosed, non-random order of outcomes; direct purchase of the specific outcome at an expected-value price (a 5% item in a 10 Robux box sells for 200 Robux); hiding or removing the feature; blocking the purchase with a message; moving the player away from the area.

## Code

```lua
-- ModuleScript: ServerScriptService/Policy
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")

local Policy = {}
local cache: { [Player]: { [string]: any } } = {}

-- Fails closed: when the lookup fails the player is treated as restricted.
function Policy.get(player: Player): { [string]: any }?
	if cache[player] then
		return cache[player]
	end
	for attempt = 1, 3 do
		local ok, info = pcall(function()
			return PolicyService:GetPolicyInfoForPlayerAsync(player)
		end)
		if ok and type(info) == "table" then
			cache[player] = info
			return info
		end
		task.wait(attempt)
	end
	return nil
end

function Policy.canUsePaidRandom(player: Player): boolean
	local info = Policy.get(player)
	return info ~= nil and info.ArePaidRandomItemsRestricted == false
end

function Policy.canTradePaidItems(player: Player): boolean
	local info = Policy.get(player)
	return info ~= nil and info.IsPaidItemTradingAllowed == true
end

Players.PlayerAdded:Connect(function(player)
	local allowed = Policy.canUsePaidRandom(player)
	player:SetAttribute("PaidRandomAllowed", allowed) -- lets the client hide egg UI; the server still enforces
end)
Players.PlayerRemoving:Connect(function(player)
	cache[player] = nil
end)

return Policy
```

```lua
-- ModuleScript: ReplicatedStorage/Shared/OddsText   (pure, client and server)
local OddsText = {}

-- probability 0..1 -> "12.5%" with at least four digits below the first non-zero digit
function OddsText.percent(probability: number): string
	local pct = probability * 100
	if pct <= 0 then
		return "0%"
	end
	local exponent = math.floor(math.log10(pct)) -- 12.5 -> 1, 0.5 -> -1, 0.00012 -> -4
	local decimals = math.clamp(4 - exponent, 2, 12)
	local text = string.format("%." .. decimals .. "f", pct)
	text = string.gsub(text, "0+$", "")
	text = string.gsub(text, "%.$", "")
	return text .. "%"
end

-- odds: { [itemId]: probability } -> sorted display rows
function OddsText.rows(odds: { [string]: number }): { { id: string, text: string } }
	local rows = {}
	for id, p in odds do
		table.insert(rows, { id = id, p = p, text = OddsText.percent(p) })
	end
	table.sort(rows, function(a, b)
		if a.p == b.p then
			return a.id < b.id
		end
		return a.p > b.p
	end)
	return rows
end

OddsText.DISCLAIMER = "Probabilities are rounded; total of displayed individual probabilities may not equal 100%."
return OddsText
```

## Pitfalls
- Displaying base odds while a luck boost or pity counter changes the real ones. Compute the display from the same function and inputs the server rolls with: see [[Pattern - Weighted random with luck and pity]].
- Checking the policy flag only on the client. The server refuses the roll for restricted players; the attribute is only for hiding UI.
- Treating a failed policy call as "allowed".
- A "free" spin ticket that can also be bought with Robux makes the wheel paid.
- Trading: check `IsPaidItemTradingAllowed` for **both** players before opening a trade that includes paid outcomes.
- This note summarises platform policy as fetched on the verified date; it is not legal advice and the policy changes. Re-read the source page before shipping a monetised random system.

## Verify in Studio
Not run in Studio. `OddsText.percent` was run in standalone Luau (50%, 12.5%, 0.5%, 0.00012% cases). In Studio, print the policy table for your own account and confirm the keys.

Related: [[Pattern - Weighted random with luck and pity]], [[Reference - Developer products and ProcessReceipt]], [[Reference - Game passes and subscriptions]]
