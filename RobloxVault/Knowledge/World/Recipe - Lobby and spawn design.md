---
title: Recipe - Lobby and spawn design
type: recipe
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SpawnLocation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ForceField.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Players.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Team.yaml]
tags: [lobby, spawn, spawnlocation, forcefield, first-view, brain/world]
---
# Recipe - Lobby and spawn design

**Use when:** building the place players land in: spawn points, spawn protection, queue pads, leaderboards, shops and what the first camera view shows.

## Key facts
`SpawnLocation` (a Part subclass):
- `Enabled` (default true): disabled spawns are never chosen and team change on touch stops.
- `Neutral` (default true): any player may spawn. When false, only players whose `TeamColor` equals the spawn's `TeamColor`.
- `TeamColor` (BrickColor), `AllowTeamChangeOnTouch` (default false): touching sets the player's team colour and neutrality to the spawn's.
- `Duration` (default 10): seconds of ForceField after spawning here. 0 creates no ForceField.
- `ForceField` blocks `Humanoid:TakeDamage()` and explosion joint breaks only. Scripts that set `Health` directly bypass it. `ForceField.Visible = false` hides the default effect.
- `Player.RespawnLocation`: forces a specific spawn (must be under Workspace and neutral or team-matched).
- `Players.RespawnTime` default 5 s. `Players.CharacterAutoLoads` false means the game calls `Player:LoadCharacterAsync()` itself (`LoadCharacter()` is deprecated).
- `Team.AutoAssignable`: whether joining players are auto-placed on that team.

## Values (starting value)
| Element | Number |
|---|---|
| Spawn pads | 1 per 4 expected players, minimum 4; each 6 x 1 x 6, 8 studs apart, all facing the same way |
| Spawn area | flat 40 x 40, nothing collidable within 8 studs of any pad, ceiling 16 or open |
| Spawn protection | lobby: `Duration = 0`; PvP map: 3 to 5 s, end early when the player attacks |
| Lobby size | 120 x 120 for 12 players, 200 x 200 for 30 or more |
| First view | spawn facing the main goal (play portal or queue); goal 40 to 80 studs away, centred, tallest lit object in frame |
| Queue pads | 10 x 10 per pad for solo, 16 x 16 for 4 players, 12 studs between pads, countdown BillboardGui 6 studs above, readable at 60 studs |
| Shop stalls | left and right of the spawn-to-goal line, 30 to 50 studs from spawn, fronts angled toward spawn |
| Leaderboards | 16 to 24 wide SurfaceGui boards, behind or beside the goal, bottom edge 6 studs up |
| Daily reward, codes | within 30 studs of spawn, on the route to the goal |
| AFK or social area | off the main line, 60 or more studs from spawn |
| Paths | 16 wide main line; nothing the player must use is behind the spawn |

First-view composition: on spawn the default camera sits behind the character, so the character's facing sets the view. `SpawnLocation` orientation sets character facing (front face, -Z of the pad) (recall). Place the goal at screen centre, shops in the left and right thirds, and keep the lower third (thumbstick area on phones) free of things to read.

## Code
```lua
-- ModuleScript in ServerScriptService, required by the round script.
-- Lobby spawns on between rounds, off during a round; players are moved without a respawn.
local Workspace = game:GetService("Workspace")

local Spawns = {}
local lobbySpawns = Workspace:WaitForChild("Lobby"):WaitForChild("Spawns")

function Spawns.setLobbyEnabled(enabled: boolean)
	for _, spawn in lobbySpawns:GetChildren() do
		if spawn:IsA("SpawnLocation") then
			spawn.Enabled = enabled
			spawn.Neutral = true
			spawn.Duration = 0
		end
	end
end

function Spawns.send(player: Player, spawn: SpawnLocation)
	player.RespawnLocation = spawn  -- where they come back after dying
	local character = player.Character
	if character then
		character:PivotTo(spawn.CFrame + Vector3.new(0, 4, 0))  -- move now
	end
end

return Spawns
```

## Pitfalls
- With several enabled neutral spawns the engine chooses among them; players do not all land on the "first" pad. Disable lobby spawns during a round or set `RespawnLocation`.
- A SpawnLocation inside a map stored in ServerStorage does nothing until the map is in Workspace.
- Spawn pads on top of each other or under low ceilings stack players and trigger the camera zoom.
- ForceField does not stop kill bricks that set Health to 0; spawn protection needs a server flag checked by damage code.
- Characters spawn a few studs above the pad; a decorative arch lower than 10 studs over the pad traps tall avatars.
- Moving a character with `PivotTo` on the server is correct; setting only `HumanoidRootPart.Position` breaks the assembly offset.

## Verify in Studio
Not run. Check what the camera shows in the first second on a phone aspect ratio, that every pad is clear, and that spawn selection behaves as expected with lobby spawns disabled.

Related: [[Recipe - Arena and PvP map layout]], Guide - Map loading and swapping at runtime (planned), Guide - Guiding the player without UI (planned), [[Recipe - Simulator map structure]]
