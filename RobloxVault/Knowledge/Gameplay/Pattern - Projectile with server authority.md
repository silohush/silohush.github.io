---
title: Pattern - Projectile with server authority
type: pattern
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RaycastParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [combat, projectile, raycast, lag-compensation, brain/gameplay]
---
# Pattern - Projectile with server authority

**Use when:** building arrows, fireballs, grenades or slow bullets where travel time and gravity matter.

## Key facts
- **No physics part on the server.** A projectile is a table `{pos, vel, age}` advanced every `RunService.Heartbeat`. Each step casts a ray along the segment travelled, so a fast projectile cannot tunnel through a wall.
- **Step with gravity:** `newPos = pos + vel*dt + 0.5*g*dt^2`, `newVel = vel + g*dt`. With constant gravity this equals the closed form `origin + v0*t + 0.5*g*t^2` at any step size, so server and clients agree without syncing positions.
- **Visuals are client-side.** The server broadcasts `(id, origin, velocity, startTime)` once; every client moves a cosmetic part along the closed form using `workspace:GetServerTimeNow()`. The shooter draws its own visual immediately and ignores the echo.
- **The client sends only an aim direction.** The server takes the origin from the character it replicates, normalises the direction, applies speed and cooldown itself.
- **Lag compensation, and its limit:** the server may advance a new projectile by `min(ping, 0.2)` seconds so it is where the shooter already sees it. It does not rewind targets: the engine offers no built-in hitbox history (recall, unchecked), and a home-made one must be capped the same way. Above the cap the shooter has to lead the target.
- `Workspace.Gravity` defaults to 196.2 studs/s^2; a projectile may use its own smaller value.
- A ray has no thickness. For a thick projectile use `workspace:Spherecast(pos, radius, step, params)` (1,024 studs per cast is far more than one step).

## Code

```lua
-- ModuleScript: ReplicatedStorage/Shared/Ballistics   (pure)
local Ballistics = {}

function Ballistics.step(pos: Vector3, vel: Vector3, gravity: Vector3, dt: number): (Vector3, Vector3)
	return pos + vel * dt + gravity * (0.5 * dt * dt), vel + gravity * dt
end

function Ballistics.positionAt(origin: Vector3, v0: Vector3, gravity: Vector3, t: number): Vector3
	return origin + v0 * t + gravity * (0.5 * t * t)
end

return Ballistics
```

```lua
-- Script: ServerScriptService/ProjectileServer
-- expects RemoteEvents ReplicatedStorage/Remotes/Fire (client to server) and /Fired (server to clients)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Ballistics = require(ReplicatedStorage.Shared.Ballistics)
local fire, fired = ReplicatedStorage.Remotes.Fire, ReplicatedStorage.Remotes.Fired

local SPEED, LIFETIME, COOLDOWN, DAMAGE = 120, 4, 0.5, 25 -- (starting values)
local GRAVITY = Vector3.new(0, -60, 0) -- (starting value) flatter than world gravity
local MAX_FORWARD = 0.2 -- seconds of lag compensation at most

type Shot = { id: number, owner: Player, pos: Vector3, vel: Vector3, age: number, params: RaycastParams }
local active: { Shot } = {}
local lastFire: { [Player]: number } = {}
local nextId = 0

local function onHit(shot: Shot, result: RaycastResult)
	local model = result.Instance:FindFirstAncestorOfClass("Model")
	local humanoid = model and model:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		humanoid:TakeDamage(DAMAGE)
	end
end

-- Advances one shot by dt. Returns true when it is finished.
local function advance(shot: Shot, dt: number): boolean
	local newPos, newVel = Ballistics.step(shot.pos, shot.vel, GRAVITY, dt)
	local result = workspace:Raycast(shot.pos, newPos - shot.pos, shot.params)
	if result then
		onHit(shot, result)
		return true
	end
	shot.pos, shot.vel, shot.age = newPos, newVel, shot.age + dt
	return shot.age >= LIFETIME
end

fire.OnServerEvent:Connect(function(player, aim)
	if typeof(aim) ~= "Vector3" or aim ~= aim or aim.Magnitude < 0.5 or aim.Magnitude > 2 then
		return
	end
	local now = os.clock()
	if now - (lastFire[player] or 0) < COOLDOWN - 0.05 then
		return
	end
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not (head and head:IsA("BasePart") and humanoid and humanoid.Health > 0) then
		return
	end
	lastFire[player] = now

	local params = RaycastParams.new()
	params.ExcludeInstances = { character }
	nextId += 1
	local origin, velocity = head.Position, aim.Unit * SPEED
	local shot: Shot = { id = nextId, owner = player, pos = origin, vel = velocity, age = 0, params = params }
	fired:FireAllClients(nextId, player.UserId, origin, velocity, workspace:GetServerTimeNow())

	local forward = math.clamp(player:GetNetworkPing(), 0, MAX_FORWARD)
	if forward <= 0 or not advance(shot, forward) then
		table.insert(active, shot)
	end
end)

RunService.Heartbeat:Connect(function(dt)
	for index = #active, 1, -1 do
		if advance(active[index], dt) then
			active[index] = active[#active] -- swap-remove
			active[#active] = nil
		end
	end
end)
```

```lua
-- LocalScript: cosmetic projectiles for every shot
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Ballistics = require(ReplicatedStorage.Shared.Ballistics)
local fired = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Fired")
local GRAVITY, LIFETIME = Vector3.new(0, -60, 0), 4 -- must match the server

fired.OnClientEvent:Connect(function(_id, _ownerUserId, origin, velocity, startTime)
	local part = Instance.new("Part")
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Shape, part.Size = Enum.PartType.Ball, Vector3.new(0.6, 0.6, 0.6)
	part.Parent = workspace
	local connection
	connection = RunService.PreRender:Connect(function()
		local t = workspace:GetServerTimeNow() - startTime
		if t > LIFETIME then
			connection:Disconnect()
			part:Destroy()
		else
			part.Position = Ballistics.positionAt(origin, velocity, GRAVITY, t)
		end
	end)
end)
```

## Pitfalls
- The cosmetic part flies through walls until its lifetime ends. Raycast along its path on the client too, or have the server send a small "ended" event with the id.
- Accepting an origin from the client lets a player shoot from anywhere. If muzzle accuracy matters, accept an origin only within a few studs of the server-side head.
- `aim ~= aim` catches NaN; without it a NaN direction poisons every later calculation.
- Removing from an array while iterating forwards skips entries. Iterate backwards and swap-remove.
- Using an unanchored part with a velocity for the real projectile brings network ownership, replication cost and tunnelling.
- Friendly fire and self-hits: the shooter is excluded by `ExcludeInstances`; team checks belong in `onHit`.

## Verify in Studio
Not run in Studio. `Ballistics` was run in standalone Luau (not Roblox) with a stand-in Vector3: 240 steps of 1/60 s and 7 uneven steps both matched `positionAt` to within 1e-6 studs. In Studio, confirm the visual and the server hit agree on a long arc and with simulated latency.

Related: [[Reference - Spatial queries and collision groups]], [[Pattern - Melee hitbox server validated]], Checklist - Anti-exploit sanity checks by system (planned)
