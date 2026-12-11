---
title: Recipe - Jump, fall, land and dash
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/HumanoidStateType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/LinearVelocity.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [jump, fall, land, dash, airborne, brain/animation]
---
# Recipe - Jump, fall, land and dash

**Use when:** authoring airborne and dash clips and switching them from Humanoid state.

## Key facts
- Defaults: `Humanoid.JumpPower` 50 (used while `UseJumpPower` is true, the default), `JumpHeight` 7.2 studs, `Workspace.Gravity` 196.2 studs/s².
- Physics that follows from those numbers: launch speed 50 studs/s gives 0.255 s to the apex, **0.51 s total air time** on flat ground and a 6.4 stud apex. With JumpHeight 7.2: 53.2 studs/s, 0.27 s up, 0.54 s total.
- Falls: 10 studs takes 0.32 s and lands at 63 studs/s; 20 studs 0.45 s at 89; 40 studs 0.64 s at 125.
- State order on a jump: `Jumping` (brief) then `Freefall`, then `Landed` (brief) then `Running`. `Humanoid.StateChanged(old, new)` reports each. `Humanoid.Jumping(active)` fires true then false shortly after; the false is **not** the landing.
- The jump impulse happens immediately on input. Animation cannot delay it, so there is no room for a long anticipation.
- Pose angles and clip lengths below are starting values.

## Values
| Clip | Length | Priority, loop | Poses (vault axis convention) |
|---|---|---|---|
| Jump (launch) | 0.2 to 0.25 s | Movement or Action, no loop | frame 0 to 2: quick crouch (knees -40, root -0.2 studs); frame 3 to 6: full extension, arms swing up (+120 to +150), torso +5; then tuck knees -50 |
| Fall loop | 0.4 to 0.6 s | Movement, loop | legs slightly apart and bent (-25 and -40), arms out and up (Z 40 to 60), torso -8; hands and feet flutter 5 to 8 degrees |
| Land (soft, under 60 studs/s) | 0.2 to 0.25 s | Action, no loop | contact frame: knees -50, root -0.3 studs, torso -15; recover over 5 frames |
| Land (hard, over 90 studs/s) | 0.4 to 0.6 s | Action, no loop | knees -90, root -0.6, one hand to the ground, hold 3 to 4 frames, then rise |
| Dash | 0.2 to 0.35 s | Action2, no loop | 2 frame anticipation (lean +10 back), then torso -30, arms trailing (-40), legs split; last 0.1 s skid with knees -40 |

Dash travel: 12 to 18 studs, so 40 to 70 studs/s. Fade times: into jump 0.05, into fall 0.2, into land 0.05, out of land 0.2.

## How to do it
LocalScript in StarterCharacterScripts. The dash movement runs on the client because the client simulates its own character.
```lua
local character = script.Parent
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local root = character:WaitForChild("HumanoidRootPart") :: BasePart
local animator = humanoid:WaitForChild("Animator") :: Animator

local function load(id: string, priority: Enum.AnimationPriority, looped: boolean): AnimationTrack
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Priority = priority
	track.Looped = looped
	return track
end

local jump = load("rbxassetid://0", Enum.AnimationPriority.Action, false)
local fall = load("rbxassetid://0", Enum.AnimationPriority.Movement, true)
local landSoft = load("rbxassetid://0", Enum.AnimationPriority.Action, false)
local landHard = load("rbxassetid://0", Enum.AnimationPriority.Action, false)
local dash = load("rbxassetid://0", Enum.AnimationPriority.Action2, false)

local lastFallSpeed = 0

humanoid.StateChanged:Connect(function(_, new)
	if new == Enum.HumanoidStateType.Jumping then
		jump:Play(0.05)
	elseif new == Enum.HumanoidStateType.Freefall then
		fall:Play(0.2)
	elseif new == Enum.HumanoidStateType.Landed then
		fall:Stop(0.05)
		jump:Stop(0.05)
		if lastFallSpeed > 90 then
			landHard:Play(0.05)
		elseif lastFallSpeed > 25 then
			-- scale the squash with impact speed
			landSoft:Play(0.05, math.clamp(lastFallSpeed / 60, 0.4, 1))
		end
	elseif fall.IsPlaying then
		fall:Stop(0.15) -- swimming, climbing, seated and so on
	end
end)

game:GetService("RunService").PreSimulation:Connect(function()
	if humanoid:GetState() == Enum.HumanoidStateType.Freefall then
		lastFallSpeed = -root.AssemblyLinearVelocity.Y
	end
end)

local DASH_DISTANCE, DASH_TIME = 15, 0.25
local function doDash()
	local direction = humanoid.MoveDirection
	if direction.Magnitude < 0.1 then
		direction = root.CFrame.LookVector
	end
	local attachment = Instance.new("Attachment")
	attachment.Parent = root
	local push = Instance.new("LinearVelocity")
	push.Attachment0 = attachment
	push.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	push.VectorVelocity = direction.Unit * (DASH_DISTANCE / DASH_TIME)
	push.MaxForce = root.AssemblyMass * 3000
	push.Parent = root
	dash:Play(0.05)
	task.delay(DASH_TIME, function()
		push:Destroy()
		attachment:Destroy()
	end)
end
-- bind doDash to an input and add a cooldown; tell the server so it can validate distance and rate
```

## Pitfalls
- A jump clip longer than the air time (about 0.5 s) is still playing on the ground. Keep launch clips at 0.25 s or less and let the fall loop take over.
- Using `Jumping(false)` as the landing signal plays the land clip in mid air.
- Walking off a ledge enters `Freefall` without `Jumping`; the fall loop must work alone.
- Tiny drops (stairs) flicker fall and land. Ignore landings under about 25 studs/s as above, and delay the fall loop by 0.1 s if steps still flicker.
- A land clip at Action priority that keys the arms hides weapon holds for its length; key legs, hips and torso only.
- Client-side dashes must be checked on the server (cooldown, maximum displacement) or they are a speed exploit.
- The `Vector` mode of LinearVelocity also cancels gravity during the dash. That is usually wanted for 0.25 s; use `Plane` mode otherwise.

## Verify in Studio
Not run. Print state changes during a jump to confirm the order; time the air phase; test stairs and slopes for flicker; confirm the fall speed read in `PreSimulation` is the value just before impact.

Related: [[Recipe - Biped walk and run cycles]], Pattern - Animation controller module (planned), [[Reference - Animation priority, weight and blending]], [[Guide - Twelve animation principles in Roblox numbers]]
