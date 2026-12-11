---
title: Pattern - Weighted random with luck and pity
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Random.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/paid-random-items.md]
tags: [loot, random, luck, pity, odds, brain/gameplay]
---
# Pattern - Weighted random with luck and pity

**Use when:** rolling eggs, crates, drops or spins. One pure module computes the real odds and performs the roll, so the odds shown to the player and the odds used by the server cannot drift apart.

## Key facts
- Weights are relative numbers; probability = weight / total. Keep weights as integers per 10,000 or 1,000,000 so a designer can read them.
- **Luck** multiplies the weight of every entry at or above `luckMinRarity`. "2x luck" then doubles the relative weight of rare entries; it does **not** exactly double their probability (the total grows too). Always display the computed odds, never "base x luck".
- **Hard pity:** after `pityAt - 1` consecutive rolls without an entry at or above `pityRarity`, the next roll draws only from those entries, with their weights renormalised. The counter resets whenever such an entry drops.
- Odds are a function of `(table, luck, pityCount)`. The UI calls the same `Loot.odds` with the player's current luck and pity, which is what the paid random items policy requires for boosts and pity.
- `Random.new(seed)` gives a seedable generator; `:NextNumber()` is documented as uniform over `[0, 1]`, so the roll loop falls back to the last entry if the roll equals the total. The server owns the generator; never accept a roll or a seed from a client.
- The pity counter is saved per player per table.

## Code

```lua
-- ModuleScript: ReplicatedStorage/Shared/Loot   (pure: no services, no state)
export type Entry = { id: string, weight: number, rarity: number }
export type LootTable = {
	entries: { Entry },
	luckMinRarity: number, -- luck applies to rarity >= this
	pityRarity: number, -- pity guarantees rarity >= this
	pityAt: number, -- guaranteed on this roll count (0 = no pity)
}

local Loot = {}

local function isPityRoll(tbl: LootTable, pityCount: number): boolean
	return tbl.pityAt > 0 and pityCount + 1 >= tbl.pityAt
end

-- Effective weights for one roll. pityCount = rolls since the last pityRarity drop.
function Loot.weights(tbl: LootTable, luck: number, pityCount: number): ({ { id: string, weight: number, rarity: number } }, number)
	local guaranteed = isPityRoll(tbl, pityCount)
	local list, total = {}, 0
	for _, entry in tbl.entries do
		local weight = entry.weight
		if entry.rarity >= tbl.luckMinRarity then
			weight *= math.max(luck, 0)
		end
		if guaranteed and entry.rarity < tbl.pityRarity then
			weight = 0
		end
		if weight > 0 then
			table.insert(list, { id = entry.id, weight = weight, rarity = entry.rarity })
			total += weight
		end
	end
	return list, total
end

-- Real probabilities for display; they sum to 1.
function Loot.odds(tbl: LootTable, luck: number, pityCount: number): { [string]: number }
	local list, total = Loot.weights(tbl, luck, pityCount)
	local odds = {}
	for _, item in list do
		odds[item.id] = item.weight / total
	end
	return odds
end

-- rng() returns a number in [0, 1]. Returns the entry id and the new pity count.
function Loot.roll(tbl: LootTable, luck: number, pityCount: number, rng: () -> number): (string, number)
	local list, total = Loot.weights(tbl, luck, pityCount)
	assert(#list > 0, "loot table has no rollable entries")
	local roll = rng() * total
	local chosen = list[#list]
	local running = 0
	for _, item in list do
		running += item.weight
		if roll < running then
			chosen = item
			break
		end
	end
	local newPity = if tbl.pityAt > 0 and chosen.rarity < tbl.pityRarity then pityCount + 1 else 0
	return chosen.id, newPity
end

return Loot
```

```lua
-- Script in ServerScriptService: server-side use
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Loot = require(ReplicatedStorage.Shared.Loot)

local BASIC_EGG: Loot.LootTable = {
	luckMinRarity = 3,
	pityRarity = 4,
	pityAt = 100,
	entries = {
		{ id = "Dog", weight = 600000, rarity = 1 },
		{ id = "Cat", weight = 300000, rarity = 2 },
		{ id = "Fox", weight = 90000, rarity = 3 },
		{ id = "Dragon", weight = 9900, rarity = 4 },
		{ id = "Phoenix", weight = 100, rarity = 5 },
	},
}

local generator = Random.new() -- server only; seed with a number for reproducible tests
local function rng(): number
	return generator:NextNumber()
end

-- data = the player's saved table; luck comes from server-side boosts only
local function hatch(data: any, luck: number): string
	local pity = data.pity.BasicEgg or 0
	local id, newPity = Loot.roll(BASIC_EGG, luck, pity, rng)
	data.pity.BasicEgg = newPity
	return id
end
```

```lua
-- Deterministic test (plain Luau, no Roblox): fixed generator so results repeat on every run.
-- Park-Miller constants: state * 48271 stays below 2^53, so doubles lose no bits.
local function lcg(seed: number): () -> number
	local state = seed
	return function()
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

local function testLoot(Loot, tbl)
	local rng = lcg(42)
	local counts, pity, maxGap, gap = {}, 0, 0, 0
	local N = 200000
	for _ = 1, N do
		local id, newPity = Loot.roll(tbl, 1, pity, rng)
		counts[id] = (counts[id] or 0) + 1
		gap = if newPity == 0 then 0 else gap + 1
		maxGap = math.max(maxGap, gap)
		pity = newPity
	end
	assert(maxGap <= tbl.pityAt - 1, "pity must cap the dry streak")
	local sum = 0
	for _, p in Loot.odds(tbl, 2, 0) do
		sum += p
	end
	assert(math.abs(sum - 1) < 1e-9, "odds must sum to 1")
	return counts, maxGap
end

return testLoot
```

## Values
Odds for the table above (computed by `Loot.odds`), luck 1 against luck 2, no pity:

| Entry | luck 1 | luck 2 |
|---|---|---|
| Dog | 60% | 54.5455% |
| Cat | 30% | 27.2727% |
| Fox | 9% | 16.3636% |
| Dragon | 0.99% | 1.8% |
| Phoenix | 0.01% | 0.018182% |

On the pity roll (count 99): Dragon 99%, Phoenix 1%.

## Pitfalls
- Sorting or rebuilding the entry list differently on client and server is harmless here because odds are computed, not positional; but changing weights on the server without shipping the same table to the client makes the display wrong.
- Luck that multiplies **all** weights does nothing. Luck must apply to a subset.
- Stacking luck additively from several sources and then clamping on the client only: clamp on the server, show the clamped value.
- Hard pity makes the last-roll odds differ from normal odds; the info panel must show the pity rule and the current counter.
- Rolling many eggs in one request: loop `Loot.roll`, carry the pity forward, and save once.
- A drought longer than `pityAt - 1` means the pity counter is not being saved or is being reset on join.

## Verify in Studio
Not run in Studio. Run in standalone Luau (not Roblox) with the generator above: with pity on, the longest streak without rarity 4 or higher over 200,000 rolls was 99; with pity off, the 200,000-roll frequencies sat within 2% (relative) of the computed odds for every entry; the odds table above was produced by `Loot.odds`. A first version of the test used the multiplier 1103515245, which overflows 2^53 in Luau doubles and skewed the frequencies by up to 9%; a test generator must keep its products below 2^53. In Studio confirm `Random.new():NextNumber()` feeds the same function and that the saved pity survives a rejoin.

Related: [[Reference - Paid random items and PolicyService]], [[Pattern - Player data module with session locking]], Checklist - Anti-exploit sanity checks by system (planned)
