---
title: Recipe - Simulator map structure
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/workspace/streaming/index.md]
tags: [simulator, hub, zones, layout, progression, brain/world]
---
# Recipe - Simulator map structure

**Use when:** laying out a collect-upgrade-unlock game (pet simulator, clicker, "grow a" style): hub, stations, gated zones, egg areas.

## Key facts
- Walking speed 16 studs/s sets the loop: the collect to sell to upgrade trip is repeated hundreds of times, so its length is the main layout number.
- With streaming on, content appears within `StreamingTargetRadius` (default 1024) and is prioritised within `StreamingMinRadius` (default 64). Zones farther apart than the target radius never show each other.
- Everything below is (starting value).

## Values
| Element | Number |
|---|---|
| Spawn hub | circle or square 100 to 140 studs across, flat, no hazards |
| Spawn to first collectable | 30 to 50 studs (2 to 3 s) |
| Collect area to sell station | 40 to 80 studs (3 to 5 s); never more than 10 s |
| Sell and upgrade stations | 16 to 24 studs apart, on the spawn sightline, each with a 10 x 10 pad and a sign 8 or more studs tall |
| Shop buildings | ring around hub centre at radius 40 to 60, doors facing centre |
| Zone size | first zone 150 x 150; later zones 200 to 300 square. Bigger zones need speed rewards |
| Zone gate | wall or barrier 10 to 14 wide across the only path, price on a BillboardGui readable from 60 studs |
| Gate price curve | each zone 8 to 12 x the previous; first gate reachable in 3 to 5 minutes |
| Preview | next zone's landmark visible over the gate from the hub side |
| Portals | pad 8 x 8 with a 12-tall frame; one cluster in the hub, 10 to 12 studs apart, ordered left to right by zone; a return portal within 30 studs of each zone entry |
| Egg area | 3 to 6 eggs on pedestals 12 to 16 apart in an arc facing the path; standing room 20 x 30 in front; one area per zone near its entry |
| Pet or reward display | behind eggs at 1.5 x scale, lit |
| Leaderboards | hub edge, facing spawn, 16 to 24 wide |
| Collectable density | 1 node per 12 to 16 studs; 40 to 80 nodes per zone; respawn 5 to 15 s |
| Safe margin | 12 studs clear around every station and portal |

Layout patterns:
- **Hub and spokes:** zones on 3 or 4 sides of the hub, each behind a gate. Short walks, all gates visible. Best for 4 to 6 zones.
- **Linear chain:** zone N+1 behind zone N, portals from hub. Strong sense of travel; needs portals early.
- **Stacked islands:** zones on floating islands 300 or more studs apart, portal-only. Cheapest per zone to render with streaming.

## Steps
1. Place hub at origin, SpawnLocation at centre facing the first collect area.
2. Put sell and upgrade pads in the first view from spawn (see [[Recipe - Lobby and spawn design]]).
3. Place zone 1 so its edge touches the hub; later zones along the chosen pattern.
4. Add gates as single models with attributes `Zone` and `Price`; one server script reads the attributes.
5. Give every zone one landmark 40 or more studs tall and a distinct palette ([[Recipe - Biome kits]]).
6. Walk the core loop with a stopwatch; adjust until one loop is 15 to 30 s.

## Code
```lua
-- Script in ServerScriptService: zone gates tagged "ZoneGate" with attributes Zone (number) and Price (number)
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local function onGate(gate: BasePart)
	gate.Touched:Connect(function(hit)
		local player = Players:GetPlayerFromCharacter(hit.Parent)
		if not player then return end
		local unlocked = player:GetAttribute("Zone") or 1
		if unlocked >= gate:GetAttribute("Zone") then
			-- already owned: let this player through with a collision group, see the organisation note
			return
		end
		-- purchase decisions belong to the server economy module; never trust the client
	end)
end
for _, gate in CollectionService:GetTagged("ZoneGate") do onGate(gate) end
CollectionService:GetInstanceAddedSignal("ZoneGate"):Connect(onGate)
```

## Pitfalls
- Per-player gates cannot use `CanCollide` on the server (it changes for everyone). Hide and disable the gate on the owning client, and keep the server check for anything behind it (rewards validated by zone).
- Zones separated by long empty walks lose players; use portals once travel exceeds 20 s.
- Hundreds of collectable models with scripts each: use one script and CollectionService tags.
- Egg areas placed deep in a zone are missed. Put them on the entry path.
- Mobile players need 10 x 10 pads at minimum; smaller pads are missed with a thumbstick.

## Verify in Studio
Not built or played. Time the loop, check gate price text at 60 studs on a phone, and confirm the next zone's landmark is visible from the hub.

Related: [[Recipe - Lobby and spawn design]], [[Recipe - Biome kits]], Guide - Interactive map elements (planned), Guide - Workspace organisation and naming (planned)
