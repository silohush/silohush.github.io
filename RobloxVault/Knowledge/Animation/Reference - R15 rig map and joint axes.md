---
title: Reference - R15 rig map and joint axes
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Pose.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Motor6D.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/HumanoidRigDescription.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/inverse-kinematics.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [r15, rig, joints, axes, motor6d, brain/animation]
---
# Reference - R15 rig map and joint axes

**Use when:** posing an R15 character by numbers, writing a pose builder, or finding a joint in code.

## Key facts
- 15 body parts plus the invisible `HumanoidRootPart` (16 BaseParts). Documented hierarchy: HumanoidRootPart > LowerTorso > UpperTorso > (Head, LeftUpperArm > LeftLowerArm > LeftHand, same on the right); LowerTorso > LeftUpperLeg > LeftLowerLeg > LeftFoot, same on the right.
- A pose is named after the **child part**; it drives the joint whose Part1 is that part. The docs give one joint name outright: `Root` joins HumanoidRootPart to LowerTorso.
- The 15 joint names match the `HumanoidRigDescription` joint properties: Root, Waist, Neck, and Left/Right Shoulder, Elbow, Wrist, Hip, Knee, Ankle.
- Each joint has a pair of attachments named `<Joint>RigAttachment`, one in each part (for example `LeftElbowRigAttachment` in LeftUpperArm and LeftLowerArm). `Humanoid:BuildRigFromAttachments()` builds Motor6Ds from these pairs.
- **Joint class is no longer always Motor6D.** With `StarterPlayer.AvatarJointUpgrade` enabled (default for new experiences; the property is not scriptable, set it in Studio) characters spawn with `AnimationConstraint` joints plus `BallSocketConstraint`s. `joint:IsA("Motor6D")` is then false. On AnimationConstraint, `C0`, `C1`, `Part0`, `Part1` are hidden, read-only and deprecated aliases of `Attachment0.CFrame`, `Attachment1.CFrame`, `Attachment0.Parent`, `Attachment1.Parent`.
- Standing height of the root: `0.5 * RootPart.Size.Y + HipHeight` for R15.

## Values
| Pose / Part1 | Joint | Part0 | Lives in (recall) |
|---|---|---|---|
| LowerTorso | Root | HumanoidRootPart | LowerTorso |
| UpperTorso | Waist | LowerTorso | UpperTorso |
| Head | Neck | UpperTorso | Head |
| LeftUpperArm / RightUpperArm | LeftShoulder / RightShoulder | UpperTorso | the upper arm |
| LeftLowerArm / RightLowerArm | LeftElbow / RightElbow | upper arm | the lower arm |
| LeftHand / RightHand | LeftWrist / RightWrist | lower arm | the hand |
| LeftUpperLeg / RightUpperLeg | LeftHip / RightHip | LowerTorso | the upper leg |
| LeftLowerLeg / RightLowerLeg | LeftKnee / RightKnee | upper leg | the lower leg |
| LeftFoot / RightFoot | LeftAnkle / RightAnkle | lower leg | the foot |

Block rig sizes in studs (all recall, measure with the script below): HumanoidRootPart 2 x 2 x 1; UpperTorso 2 x 1.6 x 1; LowerTorso 2 x 0.4 x 1; Head about 1.2 cube; upper arm about 1 x 1.2 x 1; lower arm about 1 x 1.05 x 1; hand and foot 1 x 0.3 x 1; upper and lower leg about 1 x 1.2 x 1. Shoulders sit about 1.5 studs either side of centre, hips 0.5; hip joint about 2 studs above the sole; total height about 5 studs. The docs only publish limits: whole body 1 x 4 x 0.5 minimum to 8 x 10 x 4 maximum.

### Axis convention (vault standard, derived from CFrame maths)
Roblox forward is **-Z**, right is +X, up is +Y. `CFrame.Angles(rx, ry, rz)` equals `fromEulerAnglesXYZ`. A positive rotation about X carries +Y toward +Z, so with rig joints whose C0/C1 carry no rotation (recall for standard R15):

| Axis | Positive angle does this |
|---|---|
| X on a hanging limb (arm, leg) | swings it **forward**. Elbow bends with **+X**, knee with **-X** |
| X on an upright part (torso, head) | leans or looks **back/up**. Lean forward, look down: **-X** |
| Y | turns to the character's **left** |
| Z | hanging limb tip moves to the character's right (right arm lifts outward with +Z, left arm with -Z); an upright part tips its top to the left |

Composition: `Part1.CFrame = Part0.CFrame * C0 * Transform * C1:Inverse()` (recall).

## Code
Run in the command bar with the rig selected name, or in a Script. Works for both joint classes.
```lua
local rig = workspace:WaitForChild("Rig")

for _, joint in rig:GetDescendants() do
	local p0: BasePart?, p1: BasePart?, c0: CFrame?, c1: CFrame?
	if joint:IsA("Motor6D") then
		p0, p1, c0, c1 = joint.Part0, joint.Part1, joint.C0, joint.C1
	elseif joint:IsA("AnimationConstraint") then
		local a0, a1 = joint.Attachment0, joint.Attachment1
		if a0 and a1 then
			p0, p1, c0, c1 = a0.Parent :: BasePart, a1.Parent :: BasePart, a0.CFrame, a1.CFrame
		end
	end
	if p0 and p1 and c0 and c1 then
		print(joint.ClassName, joint.Name, p0.Name, "->", p1.Name,
			"C0", c0.Position, "C1", c1.Position, "size", p1.Size)
	end
end
```

## Pitfalls
- Code that searches for `Motor6D` finds nothing on upgraded avatars. Accept both classes.
- Do not edit `RigAttachment.CFrame` on upgraded rigs; the docs say it breaks retargeting.
- Scaled avatars (Rthro, HumanoidDescription scales) change every offset. Never hard-code joint positions; read them.
- Removing the Neck kills the character while `Humanoid.RequiresNeck` is true (default).

## Verify in Studio
Nothing here was run. Print the table once for a Rig Builder block rig and for a spawned player; confirm joint names, which part holds each joint, the sizes marked recall, and that +X on LeftLowerArm bends the elbow forward.

Related: [[Reference - KeyframeSequence, Keyframe and Pose API]], [[Technique - Procedural joint animation in code]], [[Workflow - R15 pose animation]], [[AnimationTrack and Animator - reference]]
