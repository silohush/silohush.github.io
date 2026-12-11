---
title: Guide - Custom rigs, AnimationController and skinned meshes
type: guide
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Motor6D.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationController.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Bone.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Keyframe.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/physics/assemblies.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/rigging.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/rig-a-simple-mesh.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/characters/adaptive-animation.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [rig, motor6d, bones, skinned-mesh, animationcontroller, brain/animation]
---
# Guide - Custom rigs, AnimationController and skinned meshes

**Use when:** a creature, prop, door, turret or non-R15 character needs to play animation clips.

## Key facts
- Two rig kinds. **Part rig**: BaseParts joined by `Motor6D` (still the right joint for non-avatar rigs; `AnimationConstraint` replaces it only on avatars). **Skinned mesh**: one or more MeshParts deformed by `Bone` instances created by the importer.
- Clips address parts and bones **by name**. Names must be unique inside the rig; renaming a part after animating breaks its tracks.
- The part that stays still when joints animate is `BasePart.AssemblyRootPart`. You cannot set it directly; `Model.PrimaryPart` does not set it. Selection order: an Anchored part always wins; then parts with `Massless` false; then higher `RootPriority`; then size (with bonuses for seats, parts named HumanoidRootPart, then Torso).
- Without a Humanoid, add an `AnimationController` with an `Animator` child and call `Animator:LoadAnimation`. `AnimationController:LoadAnimation` is deprecated. Create the Animator in Studio or on the server so playback replicates.
- A Humanoid adds walking, states, health and name tags, and a cost per character. Use it for things that walk with Humanoid physics; use AnimationController for everything else.
- Motor6D: `Part0` is the parent part, `Part1` the child. Joint frame at world CFrame `J`: `C0 = Part0.CFrame:ToObjectSpace(J)`, `C1 = Part1.CFrame:ToObjectSpace(J)`.
- Bones: `Bone` inherits Attachment; `Bone.CFrame` is the rest position, `Bone.Transform` the animated offset, `TransformedWorldCFrame` the animated world result. Bones nest under bones. They do not move collision geometry. Limit: 4 influences per vertex (see [[Roblox mesh, rig and texture limits - reference]]).
- Rig size names: R1 is a single skinned mesh, R15 the avatar standard; any count is allowed.
- Importer: FBX or glTF with rig data; **Rig Type** is R15, Custom or No Rig. View bones in Studio with Show Constraint Details or in the Animation Editor.
- Adaptive Animation (Avatar tab): a custom humanoid imported as Custom can get a `HumanoidRigDescription` (and `DigitsRigDescription` per hand) mapping at least 15 of its joints to the R15 skeleton, so it can play R15 clips and its clips can retarget to avatars.

## Steps
Part rig in Studio:
1. Build the parts, unanchored except (optionally) the root. Name each uniquely.
2. Create one Motor6D per child part, parented to the child part (convention), `Part0` = parent, `Part1` = child, pivot at the hinge point.
3. Make sure the intended root is the assembly root: anchor it for static props, or raise its `RootPriority` for moving creatures.
4. Add AnimationController and Animator. Select the model in the Animation Editor (Avatar tab, Clip Editor) and animate.

Skinned creature from Blender:
1. Armature with one root bone at the origin, no influences on it; bones named for what they move; apply transforms (scale 1, rotation 0).
2. Parent mesh to armature (automatic weights), fix weights, test in Pose mode.
3. Export FBX (see [[Guide - Importing animation from Blender and FBX]]), import with Rig Type Custom.
4. Add AnimationController and Animator under the model; add a simple invisible collision part if the mesh shape matters for physics.

Script that builds a small part rig (Script in ServerScriptService):
```lua
local function part(name: string, size: Vector3, cframe: CFrame, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Parent = parent
	return p
end

local function joint(name: string, parentPart: BasePart, childPart: BasePart, worldPivot: CFrame): Motor6D
	local motor = Instance.new("Motor6D")
	motor.Name = name
	motor.Part0 = parentPart
	motor.Part1 = childPart
	motor.C0 = parentPart.CFrame:ToObjectSpace(worldPivot)
	motor.C1 = childPart.CFrame:ToObjectSpace(worldPivot)
	motor.Parent = childPart
	return motor
end

local model = Instance.new("Model")
model.Name = "Turret"
local base = part("Base", Vector3.new(4, 1, 4), CFrame.new(0, 0.5, 0), model)
base.Anchored = true -- anchored part is always the assembly root
local head = part("TurretHead", Vector3.new(2, 2, 2), CFrame.new(0, 2, 0), model)
local barrel = part("Barrel", Vector3.new(0.6, 0.6, 3), CFrame.new(0, 2, -2.5), model)

joint("Swivel", base, head, CFrame.new(0, 1, 0))      -- yaw pivot on top of the base
joint("Elevation", head, barrel, CFrame.new(0, 2, -1)) -- pitch pivot at the head's front face

local controller = Instance.new("AnimationController")
controller.Parent = model
local animator = Instance.new("Animator")
animator.Parent = controller
model.PrimaryPart = base
model.Parent = workspace
```

## Pitfalls
- Wrong assembly root: the whole body swings around a foot while the foot stays still. Check `part.AssemblyRootPart` before animating.
- Two parts with the same name: only one animates.
- Anchoring any non-root part of a Motor6D rig freezes that joint.
- Welds or WeldConstraints mixed into the chain do not animate; only Motor6D (or bones) do.
- Bones are not replicated or serialized as animated state; hitboxes do not follow them. Attach hit parts with code that reads `TransformedWorldCFrame`, or use a part rig for gameplay-critical limbs.
- Non-uniform scale or unapplied rotation on bones in the DCC file gives twisted results after import.
- A Humanoid on a custom rig also needs a HumanoidRootPart and a sensible `HipHeight`; without them it sinks or floats.

## Verify in Studio
Not run. For each new rig: print `AssemblyRootPart`, open it in the Animation Editor and rotate every joint once, play a clip on server and watch on a client, and test collisions against the animated shape.

Related: [[Reference - R15 rig map and joint axes]], [[Guide - Importing animation from Blender and FBX]], [[Roblox mesh, rig and texture limits - reference]], [[Pipeline - Blender to Roblox animation]], [[Reference - Animation replication and asset ownership]]
