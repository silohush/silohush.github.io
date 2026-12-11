---
title: Reference - CurveAnimation and curve instances
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CurveAnimation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EulerRotationCurve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Vector3Curve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/FloatCurve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RotationCurve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarkerCurve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/FloatCurveKey.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/RotationCurveKey.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/KeyInterpolationMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/curve-editor.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [curveanimation, floatcurve, curves, tangents, brain/animation]
---
# Reference - CurveAnimation and curve instances

**Use when:** a clip needs per-axis curves with tangents, only some joints, or facial channels; or when reading a clip the Curve Editor produced.

## Key facts
- `CurveAnimation` inherits `AnimationClip` (`Loop`, `Priority`, read-only `Length`). It has no members of its own; the data is its descendants.
- Layout: under the clip, a tree of `Folder`s named after the animated parts or bones, nested like the joints. Inside a folder: an instance named `Position` (`Vector3Curve`) and one named `Rotation` (`EulerRotationCurve` or `RotationCurve`).
- **Partial hierarchies are allowed**: missing joints are simply not animated, and the top folder may start anywhere (for example `UpperTorso`); the engine matches it to the rig. This is the documented way to key only part of a body.
- Facial channels: a folder named after the rig's `FaceControls` instance holding `FloatCurve`s named after FaceControls properties.
- `FloatCurve`: `Length` is the key count. `InsertKey(key)`, `SetKeys(keys)`, `GetKeys()`, `GetKeyAtIndex(i)`, `GetKeyIndicesAtTime(t)`, `GetValueAtTime(t)`, `RemoveKeyAtIndex(start, count)`.
- `FloatCurveKey.new(time, value, interpolation)`; fields `Time`, `Value`, `Interpolation`, `LeftTangent`, `RightTangent`.
- `Vector3Curve`: `:X()`, `:Y()`, `:Z()` return the child FloatCurve of that name (created if missing); `GetValueAtTime(t)`.
- `EulerRotationCurve`: `RotationOrder: Enum.RotationOrder` (default XYZ), `:X()`, `:Y()`, `:Z()`, `GetAnglesAtTime(t)`, `GetRotationAtTime(t)` (CFrame).
- `RotationCurve` (quaternion style): keys are `RotationCurveKey.new(time, cframe, interpolation)`; same key methods as FloatCurve; `GetValueAtTime(t)` returns a CFrame.
- `Enum.KeyInterpolationMode`: Constant 0, Linear 1, Cubic 2. The mode on a key shapes the segment that **starts** at it. Only Cubic uses tangents.
- `MarkerCurve`: `InsertMarkerAtTime(time, marker)`, `GetMarkers()`, `GetMarkerAtIndex(i)`, `RemoveMarkerAtIndex(start, count)`, `Length`. Marker strings: 64 printable characters maximum.
- When it appears: opening the **Curve Editor** converts the clip from KeyframeSequence to CurveAnimation. Quaternion tracks converted to Euler cannot be converted back, and in-between poses can change slightly. Facial animation also uses curves.
- Preview and download exactly like a KeyframeSequence: `AnimationClipProvider:RegisterAnimationClip(clip)` (Studio only) and `GetAnimationClipAsync(id)`.

## Code
Command bar. Builds a 2 second breathing loop that touches only UpperTorso.
```lua
local AnimationClipProvider = game:GetService("AnimationClipProvider")

local clip = Instance.new("CurveAnimation")
clip.Name = "TorsoBreathe"
clip.Loop = true
clip.Priority = Enum.AnimationPriority.Idle

local torso = Instance.new("Folder")
torso.Name = "UpperTorso" -- partial hierarchy: starts at the part we animate
torso.Parent = clip

local rotation = Instance.new("EulerRotationCurve")
rotation.Name = "Rotation"
rotation.RotationOrder = Enum.RotationOrder.XYZ
rotation.Parent = torso

local x = rotation:X()
local CUBIC = Enum.KeyInterpolationMode.Cubic
x:InsertKey(FloatCurveKey.new(0, 0, CUBIC))
x:InsertKey(FloatCurveKey.new(1, math.rad(-3), CUBIC)) -- lean forward 3 degrees (angle unit: recall)
x:InsertKey(FloatCurveKey.new(2, 0, CUBIC))

clip.Parent = workspace
local id = AnimationClipProvider:RegisterAnimationClip(clip)
print("temporary id", id, "keys", x.Length)
```

## Pitfalls
- A FloatCurve's `Length` is a key count; the clip's `Length` is seconds.
- Euler curves can flip when an angle passes 180 degrees or when two axes line up; keep large spins on one axis or use `RotationCurve`.
- Where a `MarkerCurve` sits in the clip and how its name maps to `GetMarkerReachedSignal` is not stated on the pages read (recall: the curve's Name is the event name and each marker string is the parameter).
- Curve instances are heavier to author by hand than poses. For simple pose-to-pose clips stay with KeyframeSequence.

## Verify in Studio
Not run. Confirm: Euler key values are radians; a clip whose top folder is `UpperTorso` plays on an R15 rig; unset tangents on Cubic keys give a smooth ease.

Related: [[Reference - KeyframeSequence, Keyframe and Pose API]], [[Reference - AnimationClipProvider and runtime clips]], Reference - Facial animation and FaceControls (planned), [[Animation Editor and publishing - reference]]
