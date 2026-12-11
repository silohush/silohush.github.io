---
title: Guide - Core loop design and one-page concept
type: guide
region: design
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/game-design/core-loops.md]
tags: [design, core-loop, concept, genre, brain/design]
---
# Guide - Core loop design and one-page concept

**Use when:** starting a game, before any building. If the loop cannot be written in one line, nothing else is ready to build.

## Key facts
- Roblox's design docs describe a core loop as the set of actions a player repeats most, tied to a progression engine that makes the next repeat slightly different. That framing is doc-backed; everything else here is my judgement.
- A loop has four beats: **Act** (the verb), **Reward** (what comes out), **Spend** (what the reward buys), **Change** (how the next Act is faster, bigger or new).
- Three time scales must each have an answer:

| Scale | Length (starting value) | Question |
|---|---|---|
| Moment | 2 to 10 s | Is the verb pleasant to do with no reward at all? |
| Session | 5 to 20 min | What visible goal can be finished today? |
| Long term | days to weeks | What is the player still short of after ten sessions? |

- One verb carries the game. A second verb is added only when the first one works alone.

## Values: loops by genre
| Genre | Act | Reward | Spend | Change |
|---|---|---|---|---|
| Simulator | click or collect in a zone | coins, pets | better tool, eggs, next zone | higher yield per action, new area |
| Tycoon | wait for droppers, collect cash | cash | next button on the plot | plot grows, income rises |
| Obby | jump a stage | checkpoint, stage number | nothing, or skips and cosmetics | harder stage, new mechanic |
| RNG | roll | an item of some rarity | luck upgrades, auto roll | better odds, bigger collection |
| Tower defence | place and upgrade towers during a wave | wave cash, then account currency | new towers, permanent upgrades | harder maps and modes |
| Survival | gather, craft, defend through a night | resources | tools, base pieces | survive longer, reach new biome |
| Horror | explore, solve, evade | story progress, keys | none or revives | new chapter, new threat |
| Fighting | fight a player or NPC | win, rank points, currency | moves, characters, cosmetics | better opponents, mastery |

Read each row as a sentence: "I **Act** to get **Reward**, which buys **Spend**, so that **Change**."

## How to do it: the one-page concept
Fill every line. A blank line is an open design problem, not a detail.
```text
TITLE (working):
ONE LINE: You <verb> to <goal> so that <fantasy>.
AUDIENCE AND RATING TARGET: age band, maturity rating aimed for.
PLATFORM PRIORITY: phone first / desktop first. Session length target.
CORE LOOP: Act -> Reward -> Spend -> Change (one line each).
FIRST 60 SECONDS: what the player does, sees and earns, second by second.
SESSION GOAL: what a player finishes in one sitting.
LONG GOAL: what takes two weeks.
SOCIAL REASON: why another player in the server makes it better.
SYSTEMS (max 6 for first release): e.g. data, currency, shop, zones, pets, leaderboard.
CONTENT COUNT FOR RELEASE: zones, items, enemies, stages (numbers).
MONETISATION: 2 passes and 3 products at most, each named with its benefit.
WHAT IT IS NOT: three features deliberately left out.
RISK: the one thing most likely to make it not fun, and the cheapest test of it.
BUILD ORDER: 10 steps, playable after step 3.
```

## Tests for a loop before building
1. **Toy test**: with rewards switched off, is the verb fun for 30 seconds? If not, fix feel first (Guide - Combat and game feel design (planned)).
2. **Third repeat test**: describe repeats 1, 3 and 20. If they read the same, there is no Change beat.
3. **Sink test**: name what stops currency piling up ([[Guide - Economy design maths]]).
4. **Two-player test**: does a second player help, compete, or at least show off? If none, discovery through friends will be weak.
5. **Phone test**: can the verb be done with one thumb?

## Pitfalls
- Designing systems (pets, trading, quests) before the verb is fun.
- A loop whose Spend does not feed back into Act: the shop sells things that do not change play.
- Copying a top game's content volume. A first release needs one loop and 20 to 40 minutes of content (starting value), not 30 zones.
- Two currencies before the first one has a sink.
- No "what it is not" list: scope grows until nothing ships (Guide - Playtesting protocol, bug triage and scope control (planned)).

## Verify in Studio
Nothing here has been built or played. The time scales and counts are starting values; replace them with what a first playtest shows.

Related: [[Guide - Progression and pacing]], [[Guide - First five minutes and onboarding funnels]], [[Guide - Economy design maths]], [[Process - Make loop]]
