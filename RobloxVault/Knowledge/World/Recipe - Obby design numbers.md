---
title: Recipe - Obby design numbers
type: recipe
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SpawnLocation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ForceField.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml]
tags: [obby, jumps, checkpoints, difficulty, platformer, brain/world]
---
# Recipe - Obby design numbers

**Use when:** generating or reviewing obstacle-course stages: gap sizes, platform sizes, checkpoints, kill parts, difficulty curve.

## Key facts
- Default jump (JumpPower 50, gravity 196.2, WalkSpeed 16): apex 6.37 studs, flat centre travel 8.15 studs, 0.51 s in the air. With JumpHeight 7.2 mode: 8.67 studs. See [[Reference - Scale and metrics in studs]] for the formula and for landing higher or lower.
- `SpawnLocation.Duration` default 10 s creates a ForceField on spawn; set 0 for obby checkpoints. ForceField only blocks `Humanoid:TakeDamage()`; setting `Humanoid.Health = 0` kills regardless.
- `Player.RespawnLocation` must be a SpawnLocation under Workspace that is `Neutral` or matches the player's TeamColor.
- `Players.RespawnTime` default 5 s; obbies usually lower it to 1 to 2 s.
- Gap and size numbers below are (starting value), expressed as a share of computed centre travel `T` (8.15 at defaults). Recompute `T` if speed or jump settings change.

## Values
| Difficulty | Gap, edge to edge | Share of T | Landing platform | Height change |
|---|---|---|---|---|
| Tutorial | 3 to 4 | under 50% | 8 x 8 or larger | 0 to +2 |
| Easy | 4 to 5 | 50 to 60% | 6 x 6 | up to +3 |
| Medium | 5.5 to 6.5 | 65 to 80% | 4 x 4 | up to +4, moving parts slow |
| Hard | 7 to 7.5 | 85 to 92% | 3 x 3 or 2 x 4 | up to +5 |
| Expert | 8 to 9 | 98% and over, relies on edge overhang | 2 x 2 | precise timing |

- Upward jump limit: a ledge higher than 5 studs is unreliable (apex 6.37 minus margin). Landing 4 higher cuts travel to 6.6 studs.
- Downward jumps add reach: 4 lower gives 9.3, 10 lower 10.6.
- Narrow beams: 2 wide easy, 1 wide medium, 0.5 hard. Minimum run-up before a long jump: 6 studs.
- Moving platforms: speed 8 studs/s or less for medium; wait time at ends 1 s.
- Checkpoints: every 3 to 5 obstacles or 20 to 40 s of play; always after a hard obstacle; platform 10 x 10.
- Difficulty curve: stages 1 to 5 tutorial and easy; one new mechanic per stage; after each spike, one easier stage. Target first-try pass rates: easy 80%, medium 50%, hard 25%.
- Kill parts: bright red or the map's single danger colour, Neon, never the same colour as safe platforms. Kill floor under the whole course 30 to 60 studs below.
- Stage length 60 to 120 studs. Spacing between parallel paths 20 studs so players cannot skip sideways.

## Code
```lua
-- Script in ServerScriptService. Checkpoints: SpawnLocations tagged "Checkpoint" with attribute Stage.
-- Kill parts: tagged "KillPart".
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local function onCheckpoint(spawn: SpawnLocation)
	spawn.Duration = 0
	spawn.Neutral = true
	spawn.Touched:Connect(function(hit)
		local player = Players:GetPlayerFromCharacter(hit.Parent)
		if not player then return end
		local stage = spawn:GetAttribute("Stage") :: number
		if stage == (player:GetAttribute("Stage") or 0) + 1 then  -- no skipping
			player:SetAttribute("Stage", stage)
			player.RespawnLocation = spawn
		end
	end)
end

local function onKillPart(part: BasePart)
	part.Touched:Connect(function(hit)
		local humanoid = hit.Parent and hit.Parent:FindFirstChildOfClass("Humanoid")
		if humanoid and humanoid.Health > 0 then
			humanoid.Health = 0
		end
	end)
end

for _, s in CollectionService:GetTagged("Checkpoint") do onCheckpoint(s) end
for _, k in CollectionService:GetTagged("KillPart") do onKillPart(k) end
CollectionService:GetInstanceAddedSignal("KillPart"):Connect(onKillPart)
Players.RespawnTime = 1.5
```

## Pitfalls
- Gaps tuned for default speed break when a speed coil or gamepass exists: at WalkSpeed 24 travel is 12.2 studs. Either tune for the fastest state or cap speed in obby zones.
- Accessories and limbs trigger `Touched` on kill parts; wide avatars die on beams a slim avatar passes. Leave 1 stud of visual margin around kill parts or use a smaller invisible kill volume.
- Stage stored only in an attribute resets on rejoin; persist it (see [[DataStore safety checklist]]).
- The first SpawnLocation needs `Stage` 0 handling: set `RespawnLocation` on join or the engine picks any neutral spawn at random.
- Checkpoints with ForceField left at 10 s let players walk through damage-based hazards.

## Verify in Studio
Not run. Jump every gap in the table with a default R15 avatar on a phone and record pass rates; confirm the real maximum clearable gap (centre travel plus foot overhang) before using the Expert row.

Related: [[Reference - Scale and metrics in studs]], Guide - Interactive map elements (planned), [[Recipe - Lobby and spawn design]], Checklist - Map QA (planned)
