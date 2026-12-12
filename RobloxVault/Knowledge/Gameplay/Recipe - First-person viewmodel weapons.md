---
title: Recipe - First-person viewmodel weapons
type: recipe
region: gameplay
status: assumption
verified: 2026-12-12
tags: [gameplay, weapon, camera, viewmodel, brain/gameplay]
---
# Recipe - First-person viewmodel weapons

**Use when:** a weapon should be seen from the first-person camera with its own arms, inspect and equip motion (clip 13639 in [[Intake log - batch 5]]: blocky white arms, a rifle with runes, a vine and a chain, sunset bloom). Luau below passes `Tools/api.py check`; it was not run in Studio.

## Design
- **Viewmodel** is a separate Model (arms plus weapon) cloned into the camera every frame; the real character stays hidden or at third-person pose for others. Other players see the normal Tool.
- **Parts:** `Anchored = true`, `CanCollide = false`, `CanQuery = false`, `CastShadow = false` so it never blocks hits or shows odd shadows.
- **Pose:** the model's CFrame is `camera.CFrame * offset * sway`. Offset is the hand position (about right 1, down 1, forward 1.6 studs, starting values (mine)).
- **Animations:** play on an `Animator` inside the viewmodel (an `AnimationController` or a Humanoid-less rig). Equip, idle, fire, reload, inspect are clips; inspect is triggered by a key.
- **Update order:** bind after the camera has updated, otherwise the weapon lags one frame.

## Code (client, LocalScript)
```lua
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local camera = workspace.CurrentCamera

local Viewmodel = {}
Viewmodel.__index = Viewmodel

local OFFSET = CFrame.new(1, -1, -1.6)

function Viewmodel.new(template: Model)
	local self = setmetatable({}, Viewmodel)
	self.model = template:Clone()
	self.model.Parent = camera
	for _, d in self.model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CastShadow = false
		end
	end
	self.sway = CFrame.identity
	self.lastLook = camera.CFrame.LookVector
	self.name = "Viewmodel_" .. template.Name
	RunService:BindToRenderStep(self.name, Enum.RenderPriority.Camera.Value + 1, function(dt)
		self:update(dt)
	end)
	return self
end

function Viewmodel:update(dt: number)
	local look = camera.CFrame.LookVector
	local delta = camera.CFrame:VectorToObjectSpace(look - self.lastLook)
	self.lastLook = look
	local target = CFrame.Angles(-delta.Y * 2, -delta.X * 2, 0)
	self.sway = self.sway:Lerp(target, 1 - math.exp(-12 * dt))
	self.model:PivotTo(camera.CFrame * OFFSET * self.sway)
end

function Viewmodel:destroy()
	RunService:UnbindFromRenderStep(self.name)
	self.model:Destroy()
end

return Viewmodel
```
Inspect on a key, with a cached track:
```lua
local function bindInspect(animator: Animator, animation: Animation)
	local track = animator:LoadAnimation(animation)
	track.Priority = Enum.AnimationPriority.Action
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed then return end
		if input.KeyCode == Enum.KeyCode.F and not track.IsPlaying then
			track:Play()
		end
	end)
end
```

## Living details
Vine, chain and runes are separate meshes: sway them with [[Technique - Secondary motion with delayed sine chains]]; pulse runes with [[Technique - Pulsing glow]]; add [[Technique - Camera shake and hit-stop]] on fire. Hold poses for third-person: [[Recipe - Tool and weapon holds]]. Hit validation stays on the server ([[Pattern - Melee hitbox server validated]], [[Pattern - Projectile with server authority]]).

## Pitfalls
- Viewmodel parts in `camera` are not replicated; that is intended. Do not put Scripts inside.
- Near clipping: keep weapon at least 1 stud from the camera or it clips into walls; do not raise `NearPlaneZ` (not settable). Render the viewmodel in a ViewportFrame only if wall clipping is a problem and the cost is acceptable ([[Reference - ViewportFrame and 3D item previews]]).
- Hide the real Tool's handle for the local player (LocalTransparencyModifier).
