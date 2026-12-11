---
title: Reference - Studio testing modes
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/testing-modes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/studio/playtest-modes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/device-simulator.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/controller-emulator.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/network-simulator.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [testing, playtest, studio, emulator, network, brain/studio]
---
# Reference - Studio testing modes

**Use when:** choosing how to run a place in Studio and knowing what each mode does and does not prove.

## Key facts
The docs now call the modes **Test**, **Test Here** and **Run**. Older tutorials and menus say Play, Play Here and Run; they are the same things.

| Mode | Shortcut | What happens | What it proves | What it does not |
|---|---|---|---|---|
| Test | F5 | server and one client on your machine, avatar at a SpawnLocation | scripts, UI and the core loop work for one player | nothing about a second player, real latency or other devices |
| Test Here | none listed | same, avatar spawns at the camera position | a far-away area quickly | that the route from spawn works |
| Run | F8 | simulation with no avatar | physics, server scripts, NPC logic | anything that needs a player or LocalScripts |
| Server and Clients | F7 | one server window and up to 8 client windows | replication, remotes, two players interacting, late join | real network conditions unless simulated |
| Team Test | via Team Create | collaborators join one shared test session | group play with real people | live server scale |

- Stop is Shift+F5. During Test, the Client/Server toggle switches the view: blue border is client, green border is server. Properties you inspect are those of the side you are viewing.
- Pause and Step Forward advance 1/60 s. Pausing stops physics and animation steps; scripts keep running and `Heartbeat` keeps firing.
- **Device Simulator** (new version is a beta feature): device categories Phone, Desktop, Console, Headset; phone tiers Flagship, Mid-range, Entry level; scaling modes Physical size, Actual resolution, Fit to window. It emulates screen size and input, not memory or GPU speed.
- **Controller Emulator**: Generic Gamepad, PS4, PS5, Xbox, Generic Handheld, TV Remote and Quest controllers, with analogue sticks and triggers.
- **Network Simulator** (same beta): presets as latency / jitter / loss, inbound then outbound.

| Preset | Inbound | Outbound |
|---|---|---|
| Ideal Fiber (default) | 8 ms / 0 / 0 | 8 ms / 0 / 0 |
| Wired Broadband | 25 / 3 / 0 | 25 / 3 / 0 |
| Home Wi-Fi | 30 / 12 / 0.20% | 30 / 15 / 0.30% |
| Standard Mobile (4G/LTE) | 45 / 20 / 0.40% | 55 / 30 / 0.50% |
| Bad Connection (3G) | 150 / 70 / 0.50% | 180 / 90 / 0.50% |

Custom ranges: latency and jitter 0 to 1000 ms, loss 0 to 0.50%. Changes are staged until Apply. The same values are `NetworkSettings` properties (`InboundNetworkMinDelayMs`, `OutboundNetworkMinDelayMs`, `InboundNetworkJitterMs`, `OutboundNetworkJitterMs`, `InboundNetworkLossPercent`, `OutboundNetworkLossPercent`), plugin security.
- **Player Emulator**: locale, pseudolocalisation, text elongation and region (drives `PolicyService` results).
- Scripted testing services: `StudioTestService`, `StudioDeviceSimulatorService`, and `UserInputService:CreateVirtualInput()`.

## Steps: minimum test pass before a publish
1. Test (F5): complete the core loop once; Output has no red lines.
2. Client/Server toggle: check that currency and inventory values exist on the server, not only on the client.
3. Server and Clients with 2 clients: second player sees the first player's actions; join one client late.
4. Device Simulator: an entry-level phone in landscape; every button reachable with thumbs ([[Guide - Mobile-first UI rules]]).
5. Controller Emulator: menu can be driven with a gamepad ([[Reference - Gamepad and keyboard UI navigation]]).
6. Network Simulator on Bad Connection (3G): remotes still feel responsive, no double purchases from repeated clicks.
7. Run (F8) for 2 minutes: nothing unanchored falls, NPCs do not error.

## Pitfalls
- Studio tests run on your machine: the "server" has your CPU and zero real latency. Always add simulated latency before judging feel.
- Data stores in Studio hit live data when API access is enabled; use a separate test place or a mock.
- Some services behave differently in Studio: analytics events are not logged, and purchase prompts are test purchases that charge nothing (recall).
- The default network preset is 8 ms, not zero.
- VR testing is Windows only.

## Verify in Studio
Nothing here has been run. Menu labels differ between Studio versions; confirm the names and shortcuts in the Test tab on first use.

Related: [[Guide - Testing Roblox code]], [[Reference - Developer Console and performance tools]], Guide - Playtesting protocol, bug triage and scope control (planned)
