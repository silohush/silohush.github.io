---
title: Recipe - Hit reactions, knockback and ragdoll hand-off
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Motor6D.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BallSocketConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/LinearVelocity.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/HumanoidStateType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/physics/network-ownership.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [hit-reaction, knockback, ragdoll, death, physics, brain/animation]
---
# Recipe - Hit reactions, knockback and ragdoll hand-off

**Use when:** a character takes a hit, gets pushed, staggers, or dies into physics.

## Key facts
- Two rig generations exist. Legacy: `Motor6D` joints. Avatar Joint Upgrade (`StarterPlayer.AvatarJointUpgrade`, default on for new experiences): `AnimationConstraint` joints **plus `BallSocketConstraint`s already present** between limbs.
- `AnimationConstraint.IsKinematic`: true follows the animation exactly; false follows it with forces capped by `MaxForce` and `MaxTorque` (API defaults 10000 each; `AngularStrength`, `LinearStrength`, dampings default 1). The docs call true the default for avatars while a newly created instance defaults to false: always set it explicitly.
- `Animator:ApplyJointVelocities(joints)` gives each joint's Part1 the velocity implied by the playing tracks. The joints must be **disabled or removed first**, or nothing is applied.
- `Humanoid.BreakJointsOnDeath` (default true) breaks joints on death; `Humanoid.RequiresNeck` (default true) kills when the neck disconnects. Both must be false before a ragdoll.
- `Enum.HumanoidStateType.Physics`: the Humanoid applies no forces and never leaves the state by itself. `Ragdoll` is marked deprecated.
- `BallSocketConstraint`: `LimitsEnabled` (false), `UpperAngle` (45), `TwistLimitsEnabled` (false), `TwistLowerAngle` (-45), `TwistUpperAngle` (45), `MaxFrictionTorque` (0).
- A player's character is simulated by that player's client (network ownership). Humanoid state changes for players belong on the client; `SetStateEnabled` on the server does not replicate.
- `LinearVelocity`: `Attachment0`, `VectorVelocity`, `RelativeTo` (default World), `MaxForce` (default 1000, `ForceLimitsEnabled` true).

## Values (starting values)
| Reaction | Clip | Movement |
|---|---|---|
| Flinch (light hit) | 0.2 to 0.35 s, upper body only, `Action2`: torso +10 to +15 away from the hit, head lags 2 frames, return | none; hit-stop 0.03 to 0.07 s |
| Knockback | 0.4 to 0.6 s full body, feet skid | 20 to 35 studs/s for 0.15 to 0.25 s, small upward part |
| Stagger | 0.6 to 1.0 s, 2 to 3 stumble steps | WalkSpeed 0 for the clip, 2 to 4 studs of travel |
| Launch / knockdown | fall loop then get-up 0.8 to 1.2 s | 40 to 60 studs/s with +20 to +30 up; ragdoll while airborne |
| Death | 0.3 to 0.5 s of animation, then ragdoll | carry velocities over |

Pick the flinch direction from where the attacker is, in the victim's space (forward is -Z).

## Code
ModuleScript in ReplicatedStorage. Call `knockback` from the server (constraints replicate and the owning client simulates them). Call `ragdoll` on the server for NPCs; for players fire the owning client and call it there too.
```lua
local Reactions = {}

function Reactions.direction(victimRoot: BasePart, attackerPosition: Vector3): string
	local flat = (attackerPosition - victimRoot.Position) * Vector3.new(1, 0, 1)
	if flat.Magnitude < 0.01 then return "HitFront" end
	local l = victimRoot.CFrame:VectorToObjectSpace(flat.Unit)
	if math.abs(l.Z) >= math.abs(l.X) then
		return if l.Z < 0 then "HitFront" else "HitBack"
	end
	return if l.X > 0 then "HitRight" else "HitLeft"
end

function Reactions.knockback(root: BasePart, direction: Vector3, speed: number, duration: number)
	local attachment = Instance.new("Attachment")
	attachment.Parent = root
	local push = Instance.new("LinearVelocity")
	push.Attachment0 = attachment
	push.RelativeTo = Enum.ActuatorRelativeTo.World
	push.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	push.VectorVelocity = direction.Unit * speed
	push.MaxForce = root.AssemblyMass * 2000
	push.Parent = root
	task.delay(duration, function()
		push:Destroy()
		attachment:Destroy()
	end)
end

function Reactions.ragdoll(character: Model)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then return end
	local animator = humanoid:FindFirstChildOfClass("Animator")
	humanoid.BreakJointsOnDeath = false
	humanoid.RequiresNeck = false
	humanoid.AutoRotate = false
	humanoid:ChangeState(Enum.HumanoidStateType.Physics)

	local released = {}
	for _, joint in character:GetDescendants() do
		if joint:IsA("AnimationConstraint") then
			-- upgraded rig: ball sockets already hold the limbs
			joint.IsKinematic = false
			joint.MaxTorque = 0
			joint.MaxForce = 0
		elseif joint:IsA("Motor6D") and joint.Part0 and joint.Part1
			and joint.Part0.Name ~= "HumanoidRootPart" then
			local a0 = joint.Part0:FindFirstChild(joint.Name .. "RigAttachment")
			local a1 = joint.Part1:FindFirstChild(joint.Name .. "RigAttachment")
			if a0 and a1 then
				local socket = Instance.new("BallSocketConstraint")
				socket.Name = "Ragdoll" .. joint.Name
				socket.Attachment0 = a0
				socket.Attachment1 = a1
				socket.LimitsEnabled = true
				socket.UpperAngle = if joint.Name == "Neck" then 30 else 60
				socket.TwistLimitsEnabled = true
				socket.TwistLowerAngle = -30
				socket.TwistUpperAngle = 30
				socket.Parent = joint.Part1

				local noCollide = Instance.new("NoCollisionConstraint")
				noCollide.Part0 = joint.Part0
				noCollide.Part1 = joint.Part1
				noCollide.Parent = joint.Part1

				joint.Enabled = false
				table.insert(released, joint)
			end
		end
	end
	if animator then
		if #released > 0 then
			animator:ApplyJointVelocities(released) -- joints are disabled first, as the docs require
		end
		for _, track in animator:GetPlayingAnimationTracks() do
			track:Stop(0)
		end
	end
end

return Reactions
```

## Pitfalls
- Set `BreakJointsOnDeath = false` when the character spawns. Setting it after death is too late.
- `ApplyImpulse` or velocity writes from the server on a player's character are unreliable because the client owns the physics; use a replicated constraint as above or ask the client to do it.
- Limp limbs pass through the floor if their `CanCollide` is false; in Physics state set the limbs you need collidable yourself.
- Elbows and knees bend both ways with ball sockets. Use `HingeConstraint` there for a cleaner ragdoll.
- Getting up: re-enable joints (`Enabled = true`, or `IsKinematic = true` with the old limits), `ChangeState(Enum.HumanoidStateType.GettingUp)`, and blend from a pose captured from the limbs, otherwise the body snaps.
- Zeroing `MaxTorque` and `MaxForce` on AnimationConstraints is this note's reading of the docs, not a documented recipe.
- A flinch that keys the legs cancels the walk under it; key spine, head and arms only.

## Verify in Studio
Not run. Test both rig generations: an NPC with Motor6Ds and a spawned player with AvatarJointUpgrade enabled. Check that ball sockets really exist on the upgraded rig, that limbs collide, that velocities carry over from a running clip, and that the body does not explode at the first frame.

Related: [[Recipe - Melee attack timing]], [[Recipe - Paired attacker and victim with hit marker]], [[Reference - R15 rig map and joint axes]], Technique - Tween vs animation vs physics (planned)
