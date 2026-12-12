---
title: Hub - Gameplay
type: hub
region: gameplay
status: generated
verified: 2026-12-11
tags: [hub, gameplay, brain/gameplay]
---
# Hub - Gameplay

Systems, networking, data, combat, NPCs, economy code. **21 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `gameplay-build`.
- Read [[Secure remotes checklist]] and [[DataStore safety checklist]] before any remote or save code.
- Search: `python3 Tools/find.py "<words>" --hub gameplay`

## Workflows (tools that run)
- [[Workflow - Gameplay logic tests]]

## References
- [[Reference - DataStore limits and budgets]] `docs-read` - sizing save data, choosing an autosave interval, or reading a throttle error.
- [[Reference - Developer products and ProcessReceipt]] `docs-read` - selling anything repeatable for Robux (currency packs, boosts, skips).
- [[Reference - Game passes and subscriptions]] `docs-read` - selling a permanent perk (pass) or a monthly benefit (subscription).
- [[Reference - MemoryStoreService structures and limits]] `docs-read` - servers must share fast-changing, short-lived state: matchmaking queues, cross-server cooldowns, live event counters, server lists, auction bids. N
- [[Reference - MessagingService and cross-server announcements]] `docs-read` - one server must tell all other servers of the same game something now: "X hatched a secret pet", an admin broadcast, "a boss spawned", a soft-shutd
- [[Reference - OrderedDataStore and global leaderboard]] `docs-read` - showing a top-N board across all servers.
- [[Reference - Paid random items and PolicyService]] `docs-read` - a game has eggs, crates, spins, gacha, luck boosts, pity, or random upgrades that can be reached with Robux, directly or through any currency that 
- [[Reference - Remote and bindable events]] `docs-read` - choosing a remote type, or debugging an argument that arrives as `nil`, a dropped message or a stuck invoke.
- [[Reference - Spatial queries and collision groups]] `docs-read` - you need to know what a ray, a swept shape or a volume touches: weapons, ground checks, line of sight, area damage, placement.
- [[Reference - TeleportService and reserved servers]] `docs-read` - moving players between places, into a private match server, or to a specific server.

## Patterns (code)
- [[Pattern - Melee hitbox server validated]] `docs-read` - building swords, punches or any short-range attack that must feel instant for the attacker and still be impossible to abuse.
- [[Pattern - Player data module with session locking]] `docs-read` - a game saves anything per player. This is the full module behind DataStore safety checklist.
- [[Pattern - Projectile with server authority]] `docs-read` - building arrows, fireballs, grenades or slow bullets where travel time and gravity matter.
- [[Pattern - Round state machine with replicated timer]] `docs-read` - a game runs in rounds (Intermission, Loading, Playing, Ending) and every client, including one that joins mid-round, must show the same phase and c
- [[Pattern - Typed remote layer with validation and rate limits]] `docs-read` - a game has more than two remotes. One module owns every remote, so no script creates or looks up remotes by hand, and no server handler runs before
- [[Pattern - Weighted random with luck and pity]] `docs-read` - rolling eggs, crates, drops or spins. One pure module computes the real odds and performs the roll, so the odds shown to the player and the odds us

## Recipes
- [[Recipe - First-person viewmodel weapons]] `assumption` - a weapon should be seen from the first-person camera with its own arms, inspect and equip motion (clip 13639 in Intake log - batch 5: blocky white 

## Checklists
- [[DataStore safety checklist]] `assumption`
- [[Secure remotes checklist]] `assumption`

## Examples (with evidence)
- [[Example - Gameplay logic]]

Back to [[Hubs Index]] and [[Home]].
