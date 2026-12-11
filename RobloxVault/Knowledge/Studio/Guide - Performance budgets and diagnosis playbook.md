---
title: Guide - Performance budgets and diagnosis playbook
type: guide
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/identify.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/test-on-hardware.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/monitor.md]
tags: [performance, budgets, mobile, diagnosis, brain/studio]
---
# Guide - Performance budgets and diagnosis playbook

**Use when:** setting limits before building, or a place runs badly and you need an ordered way to find why.

## Key facts (from the docs)
- Frame time targets: 60 FPS is 16.67 ms per frame, 30 FPS is 33.33 ms, 120 is 8.33 ms. The client targets 60 by default; users can raise the cap up to 240 on Windows. The server heartbeat is capped at 60.
- Server memory limit: 6.25 GiB + 100 MiB per player at the server's peak player count (30 players is about 9.18 GiB). The docs advise staying under half of it. `game.ServerLowMemoryWarning` fires when the server runs low.
- Investigate when the client crash rate rises above 2 to 3 %.
- Audience hardware in the docs: Android is roughly 65 % of a typical player base; about 60 % of those devices have 2 to 4 GB of RAM, 35 % have 4 to 8 GB.
- The docs' worked example of a device budget is 1,000 draw calls and 1,000,000 triangles for a baseline device. It is an illustration, not a platform limit.
- At the lowest graphics quality the draw distance is at least 500 studs.
- Run a thermal test of 10 to 15 minutes on a real phone: throttling appears after the device warms up.
- Join size can be printed with Studio Settings, Network, "Print Join Size Breakdown".

## Values: my budgets for a mobile-first game
All "(starting value)": tune after measuring on a low-end phone.
| Item | Budget |
|---|---|
| Client frame time on the weakest supported phone | 33 ms (30 FPS) worst case, 16.7 ms on mid-range (starting value) |
| Draw calls in the busiest view | 500 (starting value); docs example ceiling 1,000 |
| Triangles in the busiest view | 500,000 (starting value); docs example ceiling 1,000,000 |
| Client memory | 1.2 GB total on a 2 to 4 GB phone (starting value) |
| Server heartbeat | 60 per second steady; act below 55 (starting value) |
| Server memory | under 50 % of the limit (docs) |
| Scripts with per-frame work | 5 or fewer connections to frame events on the client (starting value) |
| Moving unanchored parts in view | 200 (starting value) |
| Particles alive in view | see [[Particle performance rules]] |
| Remote traffic per player | under 20 events per second sustained (starting value) |
| Time from join to playable | under 15 s on mobile data (starting value) |

## Steps: diagnosis playbook
1. **Reproduce and name the symptom**: low FPS everywhere, spikes, slow join, memory growth, rubber-banding, or input delay. Each has a different cause.
2. **Decide client or server.** Developer Console, Server Jobs: if Heartbeat is under 60 the server is the problem. If the server is fine and the client is slow, stay on the client.
3. **Client, steady low FPS:** MicroProfiler bar colour. Blue or red means rendering: check `SceneDrawcallCount`, `SceneTriangleCount`, transparent overlap, shadows, particle counts. Orange means scripts or physics: open the Script Profiler, then look at physics labels.
4. **Spikes:** pause the MicroProfiler on a tall bar. Usual causes: creating many instances in one frame, a large `GetDescendants` or `table.sort`, garbage from per-frame table creation, a streaming burst.
5. **Memory growth:** Memory tab over 10 minutes. If `LuaHeap` grows, take two LuauHeap snapshots and compare. If `Instances` or `Signals` grows, look for objects never destroyed and connections never disconnected. If `GraphicsTexture` is large, reduce texture count and size.
6. **Server slow:** Script Profiler on the server. Usual causes: loops over all parts each Heartbeat, physics on many unanchored assemblies, per-player loops that scale with players squared, pathfinding every frame.
7. **Network:** Shift+F3 stats. High send rate means too many remotes or too many replicated property changes. Move cosmetic effects to the client.
8. **Fix one thing, measure again, write the before and after numbers down.**

## Cheap wins the docs name
- Set `CanCollide`, `CanTouch` and `CanQuery` to false on parts that never need them; use `CollisionFidelity` Box where shape does not matter.
- Anchor everything that does not move.
- Avoid large areas of partial transparency.
- Turn on instance streaming for large maps.
- Disable unused humanoid states on NPCs with `Humanoid:SetStateEnabled`.
- Prefer events over per-frame polling; do not keep everything in ReplicatedStorage, since every client loads all of it.

## Pitfalls
- Optimising from Studio numbers on a desktop. The budget is defined by the weakest phone.
- Reading quality level in scripts to switch effects: the docs advise against relying on the saved quality setting.
- Fixing the wrong side: a client fix cannot repair a 30 Hz server.
- Treating the docs' example budget as a rule; it is a sample for one baseline device.

## Verify in Studio
Nothing here has been run or measured. The starting values are estimates; replace them with measured numbers from the first device test.

Related: [[Reference - Developer Console and performance tools]], [[Roblox mesh, rig and texture limits - reference]], [[Particle performance rules]], [[Guide - Mobile-first UI rules]]
