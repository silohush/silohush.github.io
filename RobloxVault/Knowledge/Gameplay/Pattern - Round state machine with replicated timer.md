---
title: Pattern - Round state machine with replicated timer
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [rounds, state-machine, timer, attributes, brain/gameplay]
---
# Pattern - Round state machine with replicated timer

**Use when:** a game runs in rounds (Intermission, Loading, Playing, Ending) and every client, including one that joins mid-round, must show the same phase and countdown.

## Key facts
- The server owns the phase. It publishes three attributes on one Folder in ReplicatedStorage: `Phase`, `PhaseEndsAt` and `Round`. Attributes replicate with the instance, so a late joiner receives the current values with no remote and no request.
- Publish the **end timestamp**, not the seconds left. `Workspace:GetServerTimeNow()` returns a Unix time that is synchronised between server and clients, so each client computes `PhaseEndsAt - workspace:GetServerTimeNow()` locally. One attribute write per phase replaces one remote per second.
- Transitions live in a pure function `next(phase, ctx)`. The driver loop only gathers facts (players ready, players alive, time up) and performs side effects when the phase changes.
- Late joiners are not participants. Only players captured at Loading are in the round; everyone else stays in the lobby until the next Loading.
- `Player:LoadCharacterAsync()` replaces the deprecated `LoadCharacter()` and yields; call it inside `task.spawn` per player.

## Code

```lua
-- ModuleScript: ServerScriptService/RoundMachine   (pure: no services)
local RoundMachine = {}

RoundMachine.MIN_PLAYERS = 2 -- (starting value)
RoundMachine.DURATION = { Intermission = 20, Loading = 5, Playing = 180, Ending = 8 } -- seconds (starting values)

export type Ctx = { ready: number, alive: number, timeUp: boolean }

-- Returns the phase to enter, or nil to stay. Returning the same phase restarts its timer.
function RoundMachine.next(phase: string, ctx: Ctx): string?
	local min = RoundMachine.MIN_PLAYERS
	if phase == "Intermission" then
		if ctx.timeUp then
			return if ctx.ready >= min then "Loading" else "Intermission"
		end
	elseif phase == "Loading" then
		if ctx.ready < min then
			return "Intermission"
		elseif ctx.timeUp then
			return "Playing"
		end
	elseif phase == "Playing" then
		local lastStanding = if min > 1 then 1 else 0
		if ctx.timeUp or ctx.alive <= lastStanding then
			return "Ending"
		end
	elseif phase == "Ending" then
		if ctx.timeUp then
			return "Intermission"
		end
	end
	return nil
end

return RoundMachine
```

```lua
-- Script: ServerScriptService/RoundServer
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RoundMachine = require(script.Parent.RoundMachine)

local state = Instance.new("Folder")
state.Name = "MatchState"
state:SetAttribute("Phase", "Intermission")
state:SetAttribute("PhaseEndsAt", workspace:GetServerTimeNow() + RoundMachine.DURATION.Intermission)
state:SetAttribute("Round", 0)
state.Parent = ReplicatedStorage

local alive: { [Player]: boolean } = {}

local function countAlive(): number
	local n = 0
	for _ in alive do
		n += 1
	end
	return n
end

local function enter(phase: string)
	if phase == "Loading" then
		table.clear(alive)
		for _, player in Players:GetPlayers() do
			local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			if humanoid and humanoid.Health > 0 then
				alive[player] = true
				humanoid.Died:Once(function()
					alive[player] = nil
				end)
				-- move the character to the arena here, for example character:PivotTo(spawnCFrame)
			end
		end
		state:SetAttribute("Round", state:GetAttribute("Round") + 1)
	elseif phase == "Ending" then
		local winner = next(alive)
		state:SetAttribute("Winner", if winner and countAlive() == 1 then winner.UserId else 0)
	elseif phase == "Intermission" then
		for player in alive do
			task.spawn(function()
				if player.Parent then
					player:LoadCharacterAsync() -- back to the lobby spawn
				end
			end)
		end
		table.clear(alive)
	end
	-- end time first, phase second: a client listening to Phase reads a fresh end time
	state:SetAttribute("PhaseEndsAt", workspace:GetServerTimeNow() + RoundMachine.DURATION[phase])
	state:SetAttribute("Phase", phase)
end

Players.PlayerRemoving:Connect(function(player)
	alive[player] = nil
end)

while true do
	task.wait(0.25)
	local phase = state:GetAttribute("Phase")
	local nextPhase = RoundMachine.next(phase, {
		ready = if phase == "Loading" then countAlive() else #Players:GetPlayers(),
		alive = countAlive(),
		timeUp = workspace:GetServerTimeNow() >= state:GetAttribute("PhaseEndsAt"),
	})
	if nextPhase then
		enter(nextPhase)
	end
end
```

```lua
-- LocalScript under a TextLabel: countdown that is correct for late joiners
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local label = script.Parent
local state = ReplicatedStorage:WaitForChild("MatchState")

while true do
	local left = math.max(0, math.ceil(state:GetAttribute("PhaseEndsAt") - workspace:GetServerTimeNow()))
	label.Text = string.format("%s  %d:%02d", state:GetAttribute("Phase"), left // 60, left % 60)
	task.wait(0.2)
end
```

## Pitfalls
- Counting down with `task.wait(1)` and a remote per second drifts and floods late joiners with nothing useful. Publish the end time.
- Using `os.time()` or `tick()` on the client for the countdown: the device clock can be wrong. Use `GetServerTimeNow()` on both sides.
- Treating everyone in `Players:GetPlayers()` as a participant: a player who joined during Playing would count as alive and block the win check.
- Putting gameplay side effects inside the transition function makes it untestable. Keep `next` pure, do effects in `enter`.
- A player who dies and respawns during Playing is back in the lobby but no longer in `alive`; never re-add on `CharacterAdded`.
- With `MIN_PLAYERS = 1` for solo testing the round ends when nobody is alive or time runs out; ship with 2 or more.

## Verify in Studio
Not run in Studio. The `next` function was run in standalone Luau (not Roblox) through every transition, including the under-populated Loading fallback. In Studio, start a 2-player local server test, join a third client during Playing and confirm it shows the right phase and remaining time and is not counted as alive.

Related: Reference - Humanoid essentials (planned), [[Reference - Remote and bindable events]], Pattern - Soft shutdown and server updates (planned)
