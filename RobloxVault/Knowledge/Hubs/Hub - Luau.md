---
title: Hub - Luau
type: hub
region: luau
status: generated
verified: 2026-12-11
tags: [hub, luau, brain/luau]
---
# Hub - Luau

The language and scripting craft: types, modules, tasks, events, memory, performance. **20 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `/make` routes script work through `gameplay-build`.
- Tests off-engine: `python3 Tools/lua_test.py <dir>` (plain Lua, not Luau).
- Search: `python3 Tools/find.py "<words>" --hub luau`

## References
- [[Reference - Attributes vs ValueObjects vs tables]] `docs-read` - deciding where a piece of state lives: on an instance, in a value object, or in a Luau table.
- [[Reference - Instance lifecycle and lookup]] `docs-read` - creating, cloning, finding or removing instances from code.
- [[Reference - Luau coroutines]] `docs-read` - writing generators, step-by-step producers, or code that parks a thread and resumes it later (signals, promises).
- [[Reference - Luau iteration rules]] `docs-read` - writing any loop over a table or Instance list, especially one that removes items while looping.
- [[Reference - Luau math Random and vector]] `docs-read` - clamping, remapping, rounding, rolling loot, generating noise, or doing vector maths in hot code.
- [[Reference - Luau strings patterns and formatting]] `docs-read` - parsing or building text: UI labels, keys, commands, timers, number displays.
- [[Reference - Luau tables and the table library]] `docs-read` - choosing a data layout, or before calling a `table.*` function whose cost or edge cases you are not sure of.
- [[Reference - Luau type annotations and strict mode]] `docs-read` - writing any ModuleScript API, or when Script Analysis shows a type warning you do not understand.
- [[Reference - task library scheduling]] `docs-read` - anything needs to run later, run alongside, or wait.

## Guides
- [[Guide - ModuleScript structure and require rules]] `docs-read` - creating a module, deciding where it lives, or chasing a `require` that hangs or errors.

## Patterns (code)
- [[Pattern - CollectionService tag components]] `docs-read` - many instances share one behaviour (lava, doors, pickups, spinners, NPC spawners). One module binds the behaviour to every tagged instance instead 
- [[Pattern - Events connections and a cleaner module]] `docs-read` - connecting to any event whose listener should stop at some point: per player, per character, per UI screen, per round.
- [[Pattern - Luau error handling pcall and retry]] `docs-read` - calling anything that can fail for reasons outside the code: DataStores, HTTP, MessagingService, MarketplaceService, teleports, JSON decoding, user
- [[Pattern - Luau metatable classes with typed methods]] `docs-read` - many objects share behaviour and each owns state (weapons, NPC brains, UI widgets). Not for one-of-a-kind systems.
- [[Pattern - Promise-style async in Luau]] `docs-read` - an operation yields and may fail, and callers need a timeout, cancellation, or to wait for several operations together. For a single call that just
- [[Pattern - Pure Luau Signal module]] `docs-read` - modules on the same side (server or client) need to announce things to each other: "round ended", "coins changed", "item equipped".

## Recipes
- [[Recipe - CFrame and Vector3 cookbook]] `docs-read` - positioning, aiming, orbiting, offsetting or interpolating parts, models and cameras.

## Techniques
- [[Technique - buffer and string.pack for compact payloads]] `docs-read` - a remote fires many times per second (projectiles, hit reports, position snapshots) or a payload must stay under the 1,000 byte `UnreliableRemoteEv

## Checklists
- [[Checklist - Luau performance idioms]] `docs-read` - writing code that runs every frame, per entity, or over thousands of elements. Measure first; most scripts never need any of this.

## Pitfalls
- [[Pitfalls - Memory leaks in Roblox Luau]] `docs-read` - writing anything per player, per character, per round or per spawned object on a server that stays up for days, or when LuaHeap keeps climbing.

Back to [[Hubs Index]] and [[Home]].
