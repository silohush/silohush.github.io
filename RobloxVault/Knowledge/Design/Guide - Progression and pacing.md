---
title: Guide - Progression and pacing
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/game-design/onboarding.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnalyticsService.yaml]
tags: [design, progression, pacing, prestige, unlocks, brain/design]
---
# Guide - Progression and pacing

**Use when:** deciding how fast a player levels, when things unlock, and how prestige (rebirth) resets work. All numbers are starting values of mine unless a line says the docs state it.

## Key facts
- Roblox's onboarding doc advises low early thresholds so the first levels come quickly, and visible short, mid and long-term goals. That is the doc-backed part.
- Every moment of play should sit inside three goals at once: one reachable in under 2 minutes, one this session, one this week. If any of the three is missing, players leave at that gap.
- Pacing is controlled by one number: **time to next reward**. Design that curve first and derive costs from it, not the other way round ([[Guide - Economy design maths]]).
- Progression events can be logged with `AnalyticsService:LogProgressionStartEvent`, `LogProgressionCompleteEvent` and `LogProgressionFailEvent(player, progressionPathName, level, levelName)` to see where players stall (server only, live game only).

## Values: goal ladder
| Horizon | Reward gap (starting value) | Examples |
|---|---|---|
| Moment | 2 to 10 s | coin pop, hit, stage cleared |
| Short | 30 s to 3 min | upgrade bought, level up, wave won |
| Session | 10 to 20 min | new zone, new tower, boss, 10 stages |
| Multi-session | 1 to 3 days | rebirth, rare pet, chapter end |
| Long | 1 to 4 weeks | collection complete, top rank, season track end |

## Values: unlock cadence for the first hour
| Minute | Unlock | Why now |
|---|---|---|
| 0 | the verb | nothing else on screen |
| 1 to 2 | first upgrade | proves Spend changes Act |
| 3 to 5 | second system (pet, tower type, mechanic) | variety before boredom |
| 8 to 10 | first gate opens (zone 2, map 2) | first session goal reached |
| 12 to 15 | a choice between two upgrades or builds | ownership |
| 20 | social or competitive hook (leaderboard, trade, party) | reason to stay with others |
| 30 | first look at the prestige or long goal | reason to return tomorrow |
| 45 to 60 | first prestige possible, or zone 3 | closes the first full loop |

One new system per 3 to 5 minutes at most in the first quarter hour, then one per session.

## Values: level curve
A curve that is fast early and never impossible: `xpToNext(level) = 100 * level ^ 1.5`.

| Level | XP to next |
|---|---|
| 1 | 100 |
| 5 | 1,118 |
| 10 | 3,162 |
| 20 | 8,944 |
| 30 | 16,432 |
| 50 | 35,355 |

If XP per minute also grows with level, the time per level is `xpToNext(level) / xpPerMinute(level)`. Plot that, and keep it between 1 and 15 minutes for the main track.

## How to do it: prestige (rebirth)
Prestige trades current progress for a permanent multiplier, so content is replayed faster.
```lua
-- ModuleScript in ReplicatedStorage (pure rules; safe to share and to unit test).
local Prestige = {}

Prestige.BASE_REQUIREMENT = 1_000_000 -- coins for the first rebirth (starting value)
Prestige.REQUIREMENT_GROWTH = 2.5     -- each rebirth costs 2.5x the last (starting value)
Prestige.BONUS_PER_REBIRTH = 0.5      -- +50% income each (starting value)

function Prestige.requirement(rebirths: number): number
	return math.floor(Prestige.BASE_REQUIREMENT * Prestige.REQUIREMENT_GROWTH ^ rebirths)
end

function Prestige.multiplier(rebirths: number): number
	return 1 + Prestige.BONUS_PER_REBIRTH * rebirths
end

-- Returns the new state, or nil when not affordable. The server calls this and saves the result.
function Prestige.apply(coins: number, rebirths: number): { coins: number, rebirths: number }?
	if coins < Prestige.requirement(rebirths) then
		return nil
	end
	return { coins = 0, rebirths = rebirths + 1 }
end

return Prestige
```
Checks for a prestige design:
- Run after rebirth N should take 60 to 80 % of the time of run N-1 despite the higher requirement. With a linear +50 % bonus and a 2.5x requirement it gets slower quickly; add new content or a second multiplier source by rebirth 3 to 5.
- Say exactly what resets and what stays (pets, passes, cosmetics stay; coins and zone unlocks reset) on the confirm screen.
- First rebirth reachable in the first or second session (45 to 90 minutes).
- Never reset anything bought with Robux.

## Pitfalls
- A flat curve (same wait every level) feels like a treadmill; a curve steeper than about 1.15x time per step hits a wall within 20 steps.
- Unlocking five systems at minute one: none is learned.
- A long goal that is only "more of the number". Give it a visible object: a collection page, a final zone, a title.
- Prestige that removes content the player enjoyed without giving something new on the next run.
- Pacing tuned with developer knowledge: watch a new player; they are 2 to 3 times slower.

## Verify in Studio
Nothing here has been run or playtested. Time a fresh player through the first hour and replace this table with the measured minutes.

Related: [[Guide - Economy design maths]], [[Guide - Core loop design and one-page concept]], Guide - Retention systems and their costs (planned), Guide - Difficulty and balance (planned)
