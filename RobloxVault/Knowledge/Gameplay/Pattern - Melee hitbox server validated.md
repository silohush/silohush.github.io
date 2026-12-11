---
title: Pattern - Melee hitbox server validated
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/OverlapParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/security/security-tactics.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [combat, melee, hitbox, validation, brain/gameplay]
---
# Pattern - Melee hitbox server validated

**Use when:** building swords, punches or any short-range attack that must feel instant for the attacker and still be impossible to abuse.

## Key facts
- **Client predicts, server decides.** The attacker's client plays the swing at once, finds targets with its own overlap query (what the player actually saw) and reports them. The server re-checks every claim against positions it knows and applies damage itself.
- The client sends **targets only**: no damage, no position, no timestamp. The server reads the attacker position from the character it replicates.
- Server checks, in order: payload shape, cooldown on the server clock, attacker alive, then per target: is a living Humanoid, not the attacker, not already hit in this swing, inside the reach budget and inside the swing arc.
- **Reach budget:** the client and server disagree by up to the distance both characters can move during the latency window, so
  `maxReach = reach + slack + 2 x maxSpeed x (min(ping, 0.3) + 0.1)`.
  `Player:GetNetworkPing()` returns seconds. The cap stops a lag switch from buying range.
- De-duplication happens twice: per swing (a character has many parts) and per time (cooldown).
- `Humanoid:TakeDamage()` respects a ForceField; setting `Health` directly does not.

## Code

```lua
-- ModuleScript: ReplicatedStorage/Shared/MeleeRules   (pure maths, shared by client and server)
local MeleeRules = {}

MeleeRules.SWORD = { -- (starting values)
	reach = 7, -- studs in front of the root
	width = 6,
	halfAngleDeg = 70,
	maxHeight = 6, -- vertical tolerance
	slack = 2,
	maxSpeed = 16, -- fastest legal walk speed
	cooldown = 0.6,
	cooldownGrace = 0.1, -- network jitter allowance
	maxTargets = 3,
	damage = 20,
}

function MeleeRules.maxReach(cfg, pingSeconds: number): number
	local window = math.clamp(pingSeconds, 0, 0.3) + 0.1
	return cfg.reach + cfg.slack + 2 * cfg.maxSpeed * window
end

function MeleeRules.canHit(cfg, attackerPos: Vector3, attackerLook: Vector3, targetPos: Vector3, pingSeconds: number): boolean
	local offset = targetPos - attackerPos
	if math.abs(offset.Y) > cfg.maxHeight then
		return false
	end
	local flat = Vector3.new(offset.X, 0, offset.Z)
	local distance = flat.Magnitude
	if distance > MeleeRules.maxReach(cfg, pingSeconds) then
		return false
	end
	local look = Vector3.new(attackerLook.X, 0, attackerLook.Z)
	if distance < 2 or look.Magnitude < 1e-3 then
		return true -- overlapping bodies: the angle is meaningless
	end
	return look.Unit:Dot(flat.Unit) >= math.cos(math.rad(cfg.halfAngleDeg))
end

return MeleeRules
```

```lua
-- Script: ServerScriptService/MeleeServer   (expects a RemoteEvent ReplicatedStorage/Remotes/Swing)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local MeleeRules = require(ReplicatedStorage.Shared.MeleeRules)
local swing = ReplicatedStorage.Remotes.Swing
local cfg = MeleeRules.SWORD
local lastSwing: { [Player]: number } = {}

swing.OnServerEvent:Connect(function(player, targets)
	if typeof(targets) ~= "table" or #targets > cfg.maxTargets then
		return
	end
	local now = os.clock()
	if now - (lastSwing[player] or 0) < cfg.cooldown - cfg.cooldownGrace then
		return
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not (root and root:IsA("BasePart") and humanoid and humanoid.Health > 0) then
		return
	end
	lastSwing[player] = now

	local ping = player:GetNetworkPing()
	local seen = {}
	for index = 1, #targets do
		local model = targets[index]
		if typeof(model) == "Instance" and model:IsA("Model") and model ~= character and not seen[model] then
			seen[model] = true
			local victim = model:FindFirstChildOfClass("Humanoid")
			local victimRoot = model:FindFirstChild("HumanoidRootPart")
			if victim and victim.Health > 0 and victimRoot and victimRoot:IsA("BasePart")
				and MeleeRules.canHit(cfg, root.Position, root.CFrame.LookVector, victimRoot.Position, ping) then
				victim:TakeDamage(cfg.damage)
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(player)
	lastSwing[player] = nil
end)
```

```lua
-- LocalScript inside the Tool: predict, then report
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local MeleeRules = require(ReplicatedStorage.Shared.MeleeRules)
local swing = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Swing")
local tool = script.Parent
local cfg = MeleeRules.SWORD
local lastSwing = 0

tool.Activated:Connect(function()
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root or os.clock() - lastSwing < cfg.cooldown then
		return
	end
	lastSwing = os.clock()
	-- play the swing animation and sound here, before any network round trip

	local params = OverlapParams.new()
	params.ExcludeInstances = { character }
	local box = root.CFrame * CFrame.new(0, 0, -cfg.reach / 2)
	local targets, seen = {}, {}
	for _, part in workspace:GetPartBoundsInBox(box, Vector3.new(cfg.width, cfg.maxHeight, cfg.reach), params) do
		local model = part:FindFirstAncestorOfClass("Model")
		if model and not seen[model] and model:FindFirstChildOfClass("Humanoid") and #targets < cfg.maxTargets then
			seen[model] = true
			table.insert(targets, model)
		end
	end
	swing:FireServer(targets)
end)
```

## Pitfalls
- Using `Touched` on the blade for damage: a client can fire `Touched` for parts it owns at any range. Use queries plus server checks.
- Trusting a client-sent position or hit time to "be fair to laggy players" hands out teleport hits. Fairness comes from the bounded reach budget only.
- Setting `lastSwing` before validating the attacker lets a dead or loading player burn the cooldown harmlessly; setting it after applying damage lets one request slip through twice under load. Set it once the attacker is valid, before the loop.
- An exact cooldown comparison rejects honest swings that arrive a few milliseconds early because of jitter; keep a small grace.
- NPC models must be valid targets too: do not require `Players:GetPlayerFromCharacter`.
- Raise `maxSpeed` in the config whenever a speed boost exists, or boosted players will see misses.

## Verify in Studio
Not run in Studio. `MeleeRules` was run in standalone Luau (not Roblox) with a stand-in Vector3: in-range front hit accepted, behind rejected, out of budget rejected, height rejected, ping capped at 0.3 s. In Studio, test two clients with simulated latency (Studio network settings) and confirm hits register at the edge of reach and a fired remote with a far target does nothing.

Related: [[Reference - Spatial queries and collision groups]], Checklist - Anti-exploit sanity checks by system (planned), [[Pattern - Typed remote layer with validation and rate limits]]
