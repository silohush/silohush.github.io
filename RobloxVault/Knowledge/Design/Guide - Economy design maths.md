---
title: Guide - Economy design maths
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/game-design/balance-virtual-economies.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnalyticsService.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [design, economy, balance, formulas, simulation, brain/design]
---
# Guide - Economy design maths

**Use when:** setting prices, income and rewards for any game with a currency. Formulas are standard; the constants are starting values.

## Key facts
- **Source**: anything that creates currency (clicks, drops, quests, daily rewards, purchases). **Sink**: anything that removes it (upgrades, eggs, repairs, fees, cosmetics). Per player per hour, sinks available must be at least equal to sources, or balances grow without limit and prices stop meaning anything.
- Roblox's economy doc recommends valuing random rewards by expected value and using limited-time event currency with its own shop as a low-risk sink. Its fishing example comes to 14 gold per attempt (70 % x 10 + 20 % x 20 + 10 % x 30).
- Sources and sinks can be logged with `AnalyticsService:LogEconomyEvent(player, Enum.AnalyticsEconomyFlowType.Source or .Sink, currencyType, amount, endingBalance, transactionType, itemSku?)` (server, live game only) and read on the dashboard's economy page.

## Values: the three formulas
```text
income(n)   = I0 * gi ^ (n - 1)        currency per minute at level n
cost(n)     = C0 * gc ^ (n - 1)        price of going from level n to n + 1
minutes(n)  = cost(n) / income(n) = (C0 / I0) * (gc / gi) ^ (n - 1)
```
- `gc / gi` is the pacing ratio. Equal to 1: every upgrade takes the same time (flat). 1.05 to 1.15: gently lengthening (healthy). Above 1.2: a wall inside 15 levels.
- `C0 / I0` is the first wait in minutes. Keep it at 1 or less.
- Expected value of a random reward: `EV = sum(probability_i * value_i)`. Price a roll at or above its EV in the same currency, or it is a source.

## Worked example: 20 levels
`I0 = 60`, `gi = 1.25`, `C0 = 60`, `gc = 1.40`, so the ratio is 1.12.

| Level | Income / min | Cost of next | Minutes | Cumulative min |
|---|---|---|---|---|
| 1 | 60 | 60 | 1.00 | 1.0 |
| 2 | 75 | 84 | 1.12 | 2.1 |
| 3 | 94 | 118 | 1.25 | 3.4 |
| 4 | 117 | 165 | 1.40 | 4.8 |
| 5 | 146 | 230 | 1.57 | 6.4 |
| 6 | 183 | 323 | 1.76 | 8.1 |
| 7 | 229 | 452 | 1.97 | 10.1 |
| 8 | 286 | 632 | 2.21 | 12.3 |
| 9 | 358 | 885 | 2.48 | 14.8 |
| 10 | 447 | 1,240 | 2.77 | 17.5 |
| 11 | 559 | 1,736 | 3.11 | 20.7 |
| 12 | 698 | 2,430 | 3.48 | 24.1 |
| 13 | 873 | 3,402 | 3.90 | 28.0 |
| 14 | 1,091 | 4,762 | 4.36 | 32.4 |
| 15 | 1,364 | 6,667 | 4.89 | 37.3 |
| 16 | 1,705 | 9,334 | 5.47 | 42.8 |
| 17 | 2,132 | 13,068 | 6.13 | 48.9 |
| 18 | 2,665 | 18,295 | 6.87 | 55.7 |
| 19 | 3,331 | 25,613 | 7.69 | 63.4 |
| 20 | 4,163 | end | | |

Twenty levels in about 63 minutes of active play, first upgrade after 1 minute, last after 7.7. To make it a two-session track, raise `gc` to 1.45 (ratio 1.16).

Egg example: common 70 % worth 10, rare 25 % worth 40, epic 4.5 % worth 200, legendary 0.5 % worth 2,000. EV = 7 + 10 + 9 + 10 = 36. At 0.5 % the chance of no legendary in 200 rolls is 37 %; half of players have one by roll 139; 5 % still have none at roll 598. That tail is why a pity counter exists.

## Code
Plain Luau; runs in Lune, in the vault's Lua test runner, or the Studio command bar.
```lua
-- Simulate one player: buys the next level as soon as it is affordable.
local function simulate(config, minutesToRun: number)
	local level, balance, earned, spent = 1, 0, 0, 0
	local log = {}
	for minute = 1, minutesToRun do
		local income = config.I0 * config.gi ^ (level - 1) * config.multiplier
		balance += income
		earned += income
		local cost = config.C0 * config.gc ^ (level - 1)
		while level < config.maxLevel and balance >= cost do
			balance -= cost
			spent += cost
			level += 1
			table.insert(log, { minute = minute, level = level })
			cost = config.C0 * config.gc ^ (level - 1)
		end
	end
	return { level = level, balance = balance, earned = earned, spent = spent, log = log }
end

local result = simulate({ I0 = 60, gi = 1.25, C0 = 60, gc = 1.40, maxLevel = 20, multiplier = 1 }, 120)
print("level", result.level, "sink share", result.spent / result.earned)
for _, row in result.log do
	print(row.minute, row.level)
end
```
Run it again with `multiplier = 2` (a 2x pass) and with `multiplier = 0.5` (a casual player). The pass buyer should finish in roughly half the time, not a tenth; the casual player should still finish.

## Inflation checks
1. **Sink share**: `spent / earned` over a session. Under 0.7 means currency piles up.
2. **End-of-content balance**: after the last level, income continues and nothing costs anything. Add an endless sink (prestige, cosmetics, rerolls) before launch.
3. **Stacked multipliers**: list every multiplier (pass, pet, rebirth, event, friend boost) and multiply the maximums. If the product exceeds about 50x the base, top players will outrun the content.
4. **Trading**: any tradable item gets an implicit price. Faucets of tradable items need caps per day.
5. **Free sources**: daily rewards and codes should total less than 20 % of an active session's income (starting value).
6. **Large numbers**: doubles lose integer precision above 2^53 (about 9e15). Past that, store a mantissa and exponent, or prestige before reaching it.

## Pitfalls
- Tuning by feel without the table: the wall shows up at level 14 after launch.
- A new feature that adds a source with no sink.
- Prices hard-coded in several scripts. Keep one config module, shared by server and UI.
- Showing rounded prices in the UI but charging unrounded ones. Round once, in the config.
- Client-side balance changes: all arithmetic on the server.

## Verify in Studio
Nothing here was run in Studio. The table was computed from the formulas; the simulation code has not been executed in a Roblox environment.

Related: [[Guide - Progression and pacing]], Guide - Monetisation design within Roblox rules (planned), Guide - Difficulty and balance (planned), [[Pattern - Themed shop template]]
