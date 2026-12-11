---
title: Reference - KeyframeSequence, Keyframe and Pose API
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeSequence.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Keyframe.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Pose.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PoseBase.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/NumberPose.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeMarker.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeSequenceProvider.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationClipProvider.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PoseEasingStyle.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/PoseEasingDirection.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationPriority.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [keyframesequence, pose, keyframe, easing, anim-pose-tool, brain/animation]
---
# Reference - KeyframeSequence, Keyframe and Pose API

**Use when:** building a clip from code (the vault's `Tools/anim_pose.py` output), or reading a downloaded clip.

## Key facts
- `KeyframeSequence` (inherits `AnimationClip`): `Loop: boolean`, `Priority: Enum.AnimationPriority`, read-only `Length` (seconds, 0 until loaded). Methods `AddKeyframe(kf)`, `RemoveKeyframe(kf)`, `GetKeyframes()`. Length is the highest `Keyframe.Time`. Hidden plugin-only `AuthoredHipHeight` (docs say default 1.35, the API dump says 2).
- `Keyframe`: `Time: number` in seconds (default 0). `AddPose`, `RemovePose`, `GetPoses`, `AddMarker`, `RemoveMarker`, `GetMarkers`. The Add methods only set Parent and do not type-check.
- `Pose` (inherits `PoseBase`): `CFrame` (default identity), `AddSubPose`, `RemoveSubPose`, `GetSubPoses`. From PoseBase: `EasingStyle`, `EasingDirection`, `Weight`. `Pose.MaskWeight` is deprecated. The docs also flag `Weight` as deprecated (use `AnimationTrack:AdjustWeight`); the API dump does not tag it.
- Pose **Name = part name**. Poses nest in joint order: `HumanoidRootPart > LowerTorso > UpperTorso > ...`. The pose CFrame is written to the `Transform` of the joint between that part and its parent pose's part; C0 and C1 are untouched. Part names must be unique in the rig.
- Easing describes the move from this pose **to the next** pose of the same part.
- `Enum.PoseEasingStyle`: Linear 0, Constant 1, Elastic 2, Cubic 3 (**deprecated**: direction is reversed between editor and runtime), Bounce 4, **CubicV2 5** (use this). Default Linear.
- `Enum.PoseEasingDirection`: In 0, Out 1, InOut 2. The enum page says In and Out are **backwards** compared with TweenService; the editor page describes In as slow start. Treat InOut as the only unambiguous choice until checked in Studio.
- `Enum.AnimationPriority`: Idle 0, Movement 1, Action 2, Action2 3, Action3 4, Action4 5, Core 1000 (lowest).
- `KeyframeMarker`: `Name` is the event name, `Value: string` is passed to `GetMarkerReachedSignal` listeners. Parent it to a Keyframe.
- `NumberPose` (`Value: number`, clamped 0 to 1 at playback): facial control. All NumberPoses sit in a Folder named `FaceControls` under the Head pose.
- Preview id: `AnimationClipProvider:RegisterAnimationClip(clip)` returns a temporary hash ContentId; `RegisterActiveAnimationClip` returns an `active://` URL. **Studio only**, not usable in a live game. `KeyframeSequenceProvider` (with `RegisterKeyframeSequence`) still exists but the whole service is deprecated.

## Code
Command bar, rig selected in Workspace. `Animator:LoadAnimation` errors if the Animator is not in Workspace.
```lua
local Selection = game:GetService("Selection")
local AnimationClipProvider = game:GetService("AnimationClipProvider")

local rig = Selection:Get()[1]
local humanoid = rig:FindFirstChildOfClass("Humanoid")
local animator = humanoid:FindFirstChildOfClass("Animator")
if not animator then
	animator = Instance.new("Animator")
	animator.Parent = humanoid
end

local PARENT = {LowerTorso = "HumanoidRootPart", UpperTorso = "LowerTorso", Head = "UpperTorso",
	RightUpperArm = "UpperTorso", RightLowerArm = "RightUpperArm", RightHand = "RightLowerArm"}
local ORDER = {"LowerTorso", "UpperTorso", "Head", "RightUpperArm", "RightLowerArm", "RightHand"}

local function keyframe(t: number, angles: {[string]: Vector3}, marker: string?): Keyframe
	local kf = Instance.new("Keyframe")
	kf.Time = t
	local poses: {[string]: Pose} = {}
	local rootPose = Instance.new("Pose")
	rootPose.Name = "HumanoidRootPart"
	kf:AddPose(rootPose)
	poses.HumanoidRootPart = rootPose
	for _, name in ORDER do
		local a = angles[name] or Vector3.zero
		local pose = Instance.new("Pose")
		pose.Name = name
		pose.CFrame = CFrame.Angles(math.rad(a.X), math.rad(a.Y), math.rad(a.Z))
		pose.EasingStyle = Enum.PoseEasingStyle.CubicV2
		pose.EasingDirection = Enum.PoseEasingDirection.InOut
		poses[PARENT[name]]:AddSubPose(pose)
		poses[name] = pose
	end
	if marker then
		local m = Instance.new("KeyframeMarker")
		m.Name = marker
		m.Value = ""
		kf:AddMarker(m)
	end
	return kf
end

local seq = Instance.new("KeyframeSequence")
seq.Name = "Wave"
seq.Loop = false
seq.Priority = Enum.AnimationPriority.Action
seq:AddKeyframe(keyframe(0, {}))
seq:AddKeyframe(keyframe(0.3, {RightUpperArm = Vector3.new(0, 0, 150), RightLowerArm = Vector3.new(30, 0, 0)}, "Peak"))
seq:AddKeyframe(keyframe(0.8, {}))
seq.Parent = rig

local animation = Instance.new("Animation")
animation.AnimationId = AnimationClipProvider:RegisterAnimationClip(seq)
local track = animator:LoadAnimation(animation)
track:Play(0)
-- Edit mode does not step animations by itself:
local elapsed = 0
while elapsed < 0.9 do
	local dt = task.wait()
	animator:StepAnimations(dt) -- command bar / plugin security only
	elapsed += dt
end
track:Stop(0)
```

## Corrections for Tools/anim_pose.py
1. `Enum.PoseEasingStyle.Cubic` -> `Enum.PoseEasingStyle.CubicV2` (Cubic is the deprecated, direction-bugged alias).
2. `KeyframeSequenceProvider:RegisterKeyframeSequence(seq)` exists and returns a ContentId, but the service is deprecated. Use `game:GetService("AnimationClipProvider"):RegisterAnimationClip(seq)`. The tool's comment "works only in this Studio session" is right in spirit: the docs say Studio only.
3. `rootPose.Weight = 0`: `Weight` is flagged deprecated in the docs. The HumanoidRootPart pose has no joint to drive, so delete the line.
4. "Run in the command bar" then `track:Play()`: in Edit mode nothing advances. Add the `Animator:StepAnimations(dt)` loop above, or run during a Play test. After stepping, the docs say joints must be reset by hand (set each joint `Transform` back to identity).
5. `track.Length` is printed right after loading and can be 0; print it after the first step.
6. The tool writes a pose for **all 15 parts** in every keyframe, so the clip overrides every joint at its priority. For upper-body clips, emit only the keyed parts and their ancestors (see pitfall below).
7. `Instance.new('Animator', humanoid)`: works; prefer setting Parent after creation.
8. Correct as written: `seq.Loop`, `seq.Priority`, `kf.Time`, `kf:AddPose`, `pose:AddSubPose`, `kf:AddMarker`, `seq:AddKeyframe`, `pose.CFrame`, `pose.EasingDirection`, pose names, the root-first hierarchy, translation on the LowerTorso pose, `Animation.AnimationId = id`.

## Pitfalls
- Ancestor poses that exist only to reach a child still key their joint at identity. The Animation Editor is believed to write such pass-through poses with `Weight = 0` (recall); whether a clip may skip ancestors is unchecked. A `CurveAnimation` documents partial hierarchies and is the safe route.
- Temporary ids die with the Studio session; publish to get a real asset id.
- Markers with the same name all fire.

## Verify in Studio
Not run. Check: the preview plays in Edit mode with `StepAnimations`; CubicV2 with In vs Out (which end is slow); whether a pose with Weight 0 lets a lower-priority track show through.

Related: [[Workflow - R15 pose animation]], [[Reference - R15 rig map and joint axes]], [[Reference - CurveAnimation and curve instances]], [[Reference - AnimationClipProvider and runtime clips]]
