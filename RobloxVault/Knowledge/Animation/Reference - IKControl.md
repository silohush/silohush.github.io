---
title: Reference - IKControl
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/IKControl.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/IKControlType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/IKControlConstraintSupport.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/inverse-kinematics.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Workspace.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [ik, ikcontrol, foot-planting, look-at, brain/animation]
---
# Reference - IKControl

**Use when:** a hand, foot or head must reach or face a world point without a dedicated clip.

## Key facts
- An `IKControl` only works as a child of a `Humanoid` or `AnimationController` that has an `Animator`, and only once `Type`, `EndEffector`, `Target` and `ChainRoot` are all set.
- It overrides the animation on every part from `ChainRoot` to `EndEffector`.

| Property | Type | Default | Meaning |
|---|---|---|---|
| `Type` | Enum.IKControlType | Transform | Transform 0 (position and rotation), Position 1, Rotation 2, LookAt 3 (aims the end effector's forward axis at the target) |
| `EndEffector` | Instance | nil | last link: a BasePart with a joint, a Motor6D, a Bone, or an Attachment (to pick the exact point that reaches) |
| `ChainRoot` | Instance | nil | first link the solver may move. LeftUpperArm with LeftHand moves 3 parts. Do not use the rig root |
| `Target` | Instance | nil | anything with a world position; re-read every frame |
| `Pole` | Instance | nil | bend hint. Without it, arm chains (Hand with UpperArm) and leg chains (Foot with UpperLeg) bend like elbows and knees; other chains may bend oddly |
| `Offset` | CFrame | identity | added on top of the target CFrame; can be animated |
| `EndEffectorOffset` | CFrame | identity | offset in the end effector's local space |
| `Weight` | number | 1 | 0 to 1 blend against the animation. 0 does not fully disable (smoothing and pole still act) |
| `Enabled` | boolean | true | real on/off switch |
| `SmoothTime` | number | 0.05 | seconds; critically damped approach. 0 disables smoothing |
| `Priority` | number | 0 | higher values are solved later and can override earlier controls |

- Methods: `GetChainCount()` (segments; nodes = count + 1), `GetChainLength()` (studs, the maximum reach), `GetNodeWorldCFrame(i)`, `GetNodeLocalCFrame(i)` (1 = ChainRoot), `GetRawFinalTarget()`, `GetSmoothedFinalTarget()`.
- Physics constraints can limit joints for IK (HingeConstraint on an elbow, BallSocketConstraint with `UpperAngle` about 80 on a wrist). Their attachments must sit on the same parts and positions as the joint, and constraint and IKControl must share the same Model. `Workspace.IKControlConstraintSupport` defaults to Enabled.
- R15 rigs carry `<Joint>RigAttachment` pairs in both parts of each joint; parent constraint attachments to those.

## Code
LocalScript in StarterCharacterScripts: head look-at plus simple foot planting while standing. Values are starting values.
```lua
local RunService = game:GetService("RunService")

local character = script.Parent
local humanoid = character:WaitForChild("Humanoid") :: Humanoid

local function attachmentInWorld(name: string): Attachment
	local attachment = Instance.new("Attachment")
	attachment.Name = name
	attachment.Parent = workspace.Terrain
	return attachment
end

-- Look-at: head and upper torso turn toward a point
local lookTarget = attachmentInWorld("LookTarget")
local look = Instance.new("IKControl")
look.Name = "LookIK"
look.Type = Enum.IKControlType.LookAt
look.EndEffector = character:WaitForChild("Head")
look.ChainRoot = character:WaitForChild("UpperTorso")
look.Target = lookTarget
look.SmoothTime = 0.15
look.Weight = 0.7
look.Parent = humanoid

-- Feet: pull each foot to the ground under it
local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude
params.FilterDescendantsInstances = {character}

local feet = {}
for _, side in {"Left", "Right"} do
	local foot = character:WaitForChild(side .. "Foot") :: BasePart
	local target = attachmentInWorld(side .. "FootTarget")
	local ik = Instance.new("IKControl")
	ik.Name = side .. "FootIK"
	ik.Type = Enum.IKControlType.Position
	ik.EndEffector = foot
	ik.ChainRoot = character:WaitForChild(side .. "UpperLeg")
	ik.Target = target
	ik.SmoothTime = 0.08
	ik.Weight = 0
	ik.Parent = humanoid
	table.insert(feet, {ik = ik, foot = foot, target = target})
end

local standing = true
humanoid.Running:Connect(function(speed: number)
	standing = speed < 0.5
end)

RunService.PreSimulation:Connect(function()
	lookTarget.WorldCFrame = CFrame.new(workspace.CurrentCamera.Focus.Position) -- replace with a point of interest
	for _, entry in feet do
		local origin = entry.foot.Position + Vector3.new(0, 2, 0)
		local hit = workspace:Raycast(origin, Vector3.new(0, -4, 0), params)
		if standing and hit then
			entry.target.WorldCFrame = CFrame.new(hit.Position + Vector3.new(0, entry.foot.Size.Y / 2, 0))
			entry.ik.Weight = 1
		else
			entry.ik.Weight = 0
		end
	end
end)

character.Destroying:Connect(function()
	lookTarget:Destroy()
	for _, entry in feet do entry.target:Destroy() end
end)
```

## Pitfalls
- A target farther than `GetChainLength()` straightens the limb fully. Fade `Weight` by distance before that.
- Setting `Weight = 0` every frame is not "off"; use `Enabled = false` to stop solving.
- Controls created in a LocalScript exist only on that client. For others to see the pose, create the IKControl and its target on the server (the target then has to replicate its movement) or run the same script for every character on every client.
- Foot planting from the animated foot position feeds back on itself on slopes; production versions raycast from the hip and also lower the hips by the larger foot offset.
- Look-at with a target behind the character twists the neck. Clamp by angle: drop the weight when the target is more than about 100 degrees off forward.
- Without constraints, elbows and wrists can bend backwards on non-R15 chains. Add a `Pole` or hinge limits.

## Verify in Studio
Not run. Add the control by hand during a play test first (the docs' own test method), then check: solver timing relative to `PreSimulation`, feet on a ramp, behaviour at full reach, and what other clients see.

Related: [[Technique - Procedural joint animation in code]], [[Recipe - Tool and weapon holds]], [[Reference - R15 rig map and joint axes]], [[AnimationTrack and Animator - reference]]
