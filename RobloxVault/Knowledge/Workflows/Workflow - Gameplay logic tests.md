---
title: Workflow - Gameplay logic tests
type: workflow
region: gameplay
status: implemented, logic tested off-engine
verified: 2026-12-11
tags: [workflow, gameplay, brain/gameplay]
---
# Workflow - Gameplay logic tests

**Status:** implemented, logic tested off-engine

## Produces
Session-locked data with retries and migrations, and a validated purchase remote with rate limiting; both with test suites.

## Needs
Python 3 and lupa (Lua 5.x).

## Run
```
python3 Tools/lua_test.py Examples/Gameplay --json Examples/Gameplay/evidence.json
```

## Expected inputs
Modules take injected services: a store with `UpdateAsync`, `clock()`, `wait()`, `jobId`.

## Accepted defaults
Lock timeout 1800 s, five attempts with exponential backoff from 1 s, rate bucket 5 tokens refilling 1 per second, max count 20.

## Editable output
`SessionData.lua`, `PurchaseRemote.lua` are plain Luau-compatible source.

## Import or install into the target tool
Copy into ModuleScripts, and wrap with a thin Roblox adapter that passes `DataStoreService:GetDataStore(...)`, `os.time`, `task.wait`, `game.JobId` and connects `OnServerEvent`. The adapter is not written yet (gap).

## Validation steps (what actually ran, and what did not)
RAN: 17 tests pass under Lua 5.x (lupa). Covered: defaults, migration, retries, retry exhaustion, lock refusal, stale takeover, release, lost lock, rejection of NaN, infinity, negative, fractional and oversized counts, extra fields, unknown items, rate limit, per-user buckets.
DID NOT RUN: Luau, Roblox, DataStoreService behavior, BindToClose, real latency, multiple servers.

## Known-good example
`Examples/Gameplay/DataSession/` and `Examples/Gameplay/SecureRemote/`.

## Recovery
A Luau-only syntax (`+=`, type annotations, `continue`) breaks the Lua runner: write portable syntax in tested logic modules and keep Luau-only code in adapters.

## Related
[[Secure remotes checklist]], [[DataStore safety checklist]], [[Capability Index]]
