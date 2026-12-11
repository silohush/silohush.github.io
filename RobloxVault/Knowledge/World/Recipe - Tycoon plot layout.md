---
title: Recipe - Tycoon plot layout
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BasePart.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Model.yaml]
tags: [tycoon, plot, layout, conveyor, buttons, brain/world]
---
# Recipe - Tycoon plot layout

**Use when:** building tycoon plots: plot footprint, the dropper to conveyor to collector line, button pads, claim door, and how plots sit on the map.

## Key facts
- A plot is one Model cloned per slot. Build it once around its pivot, then place copies with `Model:PivotTo`. Mirroring is done by rotating 180° about Y, not by negative scale.
- A conveyor is an anchored Part with `AssemblyLinearVelocity` set; the part stays still and pushes what rests on it (see Guide - Interactive map elements (planned)).
- Dropped items are unanchored physics parts: every one costs simulation and replication. Cap live drops per plot.
- All sizes below are (starting value).

## Values
| Element | Number |
|---|---|
| Plot footprint | 96 x 128 studs for a single-floor starter; 128 x 160 with later wings. Grid 4 studs |
| Plot spacing | 24 to 40 studs of neutral ground between plots |
| Plots per server | 4 to 8, in a ring facing a central plaza 80 to 120 studs across, or two rows across a street 40 wide |
| Claim door | on the plaza-facing edge, opening 10 wide x 12 tall, owner name sign above at 14 studs |
| First button | 8 to 12 studs inside the door, in the entry sightline |
| Button pad | 5 x 5 x 1, top 0.5 above floor, 2 studs clear on every side; price label 4 studs above, readable at 40 studs |
| Button spacing | 8 studs centre to centre minimum, placed where the purchased object will appear |
| Dropper | outlet 8 to 10 studs above the belt; droppers 10 to 12 apart along the belt |
| Conveyor | 6 wide, side rails 1.5 tall, speed 8 to 12 studs/s, slope 0 |
| Line length | 40 to 60 studs for the starter line (4 to 6 s of travel); upgraders 8 apart |
| Collector | bin 8 x 8 at the belt end, visible from the door; cash pad 6 x 6 within 12 studs of the door |
| Live drops cap | 40 to 60 parts per plot; lifetime 20 s |
| Floors | 16 studs floor to floor, stair run 2 per 1 rise, or a truss |
| Walls | 12 tall, 1 thick, built by buttons in an order that keeps the door view open |

Line order from the door: cash pad, first dropper button, belt running away from the door toward the collector at the back wall. The player's first three purchases should all be visible without turning more than 90°.

Symmetry for teams or fairness:
- Ring: rotate each plot by `360 / n` degrees about the plaza centre. Every plot has the same walk to the centre.
- Two rows: plots on opposite sides are 180° rotations of each other, so the door-to-plaza distance is equal.
- Shared resources (plaza shop, raid target) at the exact centre; distance from every door within 5%.

## Code
```lua
-- Script in ServerScriptService: place n plot copies in a ring.
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")

local template = ServerStorage:WaitForChild("PlotTemplate") :: Model  -- pivot at door centre, door faces -Z
local folder = Instance.new("Folder")
folder.Name = "Plots"

local COUNT, RADIUS = 6, 150  -- studs from plaza centre to plot door
for i = 1, COUNT do
	local angle = (i - 1) / COUNT * 2 * math.pi
	local doorPos = Vector3.new(math.sin(angle) * RADIUS, 0, math.cos(angle) * RADIUS)
	local plot = template:Clone()
	plot.Name = "Plot" .. i
	plot:SetAttribute("Slot", i)
	plot:PivotTo(CFrame.lookAt(doorPos, Vector3.zero))  -- -Z (door) faces the centre
	plot.Parent = folder
end
folder.Parent = Workspace
```

## Pitfalls
- Building objects in place and hiding them wastes parts: keep purchasable models in ServerStorage and clone them in when bought.
- Buttons placed in a tight grid get stepped on by accident; keep 8 studs and require the price check on the server.
- Unanchored drops piling at a blocked collector tank physics. Destroy on collector touch and on lifetime (`Debris:AddItem(part, 20)`).
- Plot models rotated by arbitrary angles put parts off the 4-stud grid; that is fine for anchored parts but breaks axis-aligned assumptions in scripts. Use the plot's own CFrame for relative positions.
- Conveyor rails lower than 1 stud let cube drops bounce out.

## Verify in Studio
Not built. Check the three-purchase sightline from the door, drop behaviour on the belt at the chosen speed, and equal door-to-plaza distances after placement.

Related: Guide - Interactive map elements (planned), [[Guide - Modular building kits with Parts]], [[Recipe - Simulator map structure]], [[Technique - Fast building in code]]
