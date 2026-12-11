---
title: Technique - Procedural joint animation in code
type: technique
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Motor6D.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/JointInstance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Bone.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TweenService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [procedural, transform, motor6d, look-at, lean, spring, brain/animation]
---
# Technique - Procedural joint animation in code

**Use when:** adding head look-at, lean, aim offsets or recoil on top of playing animation tracks.

## Key facts
- `Motor6D.Transform`, `AnimationConstraint.Transform` and `Bone.Transform` are the animation offset of a joint. The Animator writes them every frame, **after `RunService.PreAnimation` and before `RunService.PreSimulation`**. They are applied to parts as one batch after `PreSimulation`, just before physics.
- So: write procedural offsets in **`PreSimulation`**, multiplying into the value the Animator just wrote: `joint.Transform = offset * joint.Transform`. A write at any other time is overwritten before it is used.
- `Animator.EvaluationThrottled` (read-only): true when the Animator skipped evaluation this frame and kept the previous pose. Skip your multiply on those frames or the offset is applied twice.
- `Transform` is not replicated (Motor6D's is also hidden). Each client must compute it. Send only the intent (look target, aim pitch) through an attribute or an `UnreliableRemoteEvent`.
- `C0` / `C1`: applied immediately and replicated like normal properties, not touched by the Animator. The docs recommend `Transform` instead. On `AnimationConstraint` they are read-only, deprecated aliases, so C0 tricks **do not work on upgraded avatars**.
- Upgraded avatars (Avatar Joint Upgrade) use `AnimationConstraint`; legacy rigs use `Motor6D`. Look joints up by name and accept both classes.
- `TweenService:SmoothDamp(current, target, velocity, smoothTime, maxSpeed?, dt?)` returns `(newValue, newVelocity)`; critically damped, works on number, Vector2, Vector3, CFrame. Feed the returned velocity back in.
- Axis signs: see [[Reference - R15 rig map and joint axes]]. Pre-multiplying applies the offset in the parent's joint frame.

## Code
LocalScript in StarterCharacterScripts. Limits and gains are starting values.
```lua
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local character = script.Parent
local humanoid = character:WaitForChild("Humanoid") :: Humanoid
local animator = humanoid:WaitForChild("Animator") :: Animator
local root = character:WaitForChild("HumanoidRootPart") :: BasePart
local upperTorso = character:WaitForChild("UpperTorso") :: BasePart

local function findJoint(name: string): (Motor6D | AnimationConstraint)?
	for _, item in character:GetDescendants() do
		if item.Name == name and (item:IsA("Motor6D") or item:IsA("AnimationConstraint")) then
			return item
		end
	end
	return nil
end

local neck = findJoint("Neck")
local rootJoint = findJoint("Root")

local MAX_YAW, MAX_PITCH, MAX_LEAN = math.rad(70), math.rad(35), math.rad(12)
local yaw, yawVelocity = 0, 0
local pitch, pitchVelocity = 0, 0
local lean, leanVelocity = 0, 0

local function lookPoint(): Vector3?
	local value = character:GetAttribute("LookAt") -- Vector3 set by gameplay code, nil for none
	return if typeof(value) == "Vector3" then value else nil
end

RunService.PreSimulation:Connect(function(dt: number)
	if animator.EvaluationThrottled then return end

	-- head look-at, measured in upper torso space (forward is -Z)
	local targetYaw, targetPitch = 0, 0
	local point = lookPoint()
	if point then
		local l = upperTorso.CFrame:PointToObjectSpace(point)
		targetYaw = math.clamp(math.atan2(-l.X, -l.Z), -MAX_YAW, MAX_YAW)
		targetPitch = math.clamp(math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z)), -MAX_PITCH, MAX_PITCH)
	end
	yaw, yawVelocity = TweenService:SmoothDamp(yaw, targetYaw, yawVelocity, 0.12, nil, dt)
	pitch, pitchVelocity = TweenService:SmoothDamp(pitch, targetPitch, pitchVelocity, 0.12, nil, dt)
	if neck then
		neck.Transform = CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0) * neck.Transform
	end

	-- lean into turns: +Z tips the body to its left, positive Y angular velocity is a left turn
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	local targetLean = math.clamp(root.AssemblyAngularVelocity.Y * speed * 0.004, -MAX_LEAN, MAX_LEAN)
	lean, leanVelocity = TweenService:SmoothDamp(lean, targetLean, leanVelocity, 0.2, nil, dt)
	if rootJoint then
		rootJoint.Transform = CFrame.Angles(0, 0, lean) * rootJoint.Transform
	end
end)
```
Frame-rate independent lerp, when a spring is not needed: `value += (target - value) * (1 - math.exp(-rate * dt))` with `rate` 8 to 15 per second.

## Pitfalls
- `offset * joint.Transform` assumes the Animator rewrote the joint this frame. On a joint that no Animator drives, the same line accumulates forever. There, assign the absolute value: `joint.Transform = offset`.
- Writing in `RenderStepped` or `Heartbeat` looks like it works in a still pose and breaks as soon as a track plays.
- Plain `Lerp(target, 0.1)` per frame changes feel with frame rate; use `SmoothDamp` or the exponential form.
- Leaning the Root joint moves the visual body, not the collision box. Keep it under about 15 degrees.
- The head tracking and an `IKControl` LookAt on the same chain fight. Use one.
- Other players do not see local Transform writes. Replicate the look point (throttled to about 10 Hz) and run the same code for every visible character.
- Setting `C0` from the server every frame for animation floods replication and stutters at network rate.

## Verify in Studio
Not run. Confirm: the write survives while a walk track plays; the yaw sign (target on the left turns the head left); behaviour when `EvaluationThrottled` is true on distant characters; that `SmoothDamp` accepts `nil` for `maxSpeed`.

Related: [[Reference - IKControl]], [[Technique - Secondary motion with delayed sine chains]], [[Reference - R15 rig map and joint axes]], [[TweenService and easing - reference]]
