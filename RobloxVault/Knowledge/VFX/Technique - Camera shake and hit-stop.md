---
title: Technique - Camera shake and hit-stop
type: technique
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RunService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Camera.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/math.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/accessibility.md]
tags: [vfx, camera, shake, hitstop, accessibility, brain/vfx]
---
# Technique - Camera shake and hit-stop

**Use when:** hits, explosions and reveals need weight: camera shake, a short animation freeze, a screen flash and an FOV punch, all respecting accessibility settings.

## Key facts
- Trauma model: keep one number `trauma` in 0 to 1. Events add to it, it decays linearly, and the shake amount is `trauma^2`, so small hits barely move the camera and big ones kick. Offsets come from `math.noise`, which is smooth (no single-frame teleports) and returns about -0.9 to 0.9.
- Apply shake after the default camera update: `RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, fn)`. Camera is 200, Character 300, Last 2000. Client only.
- Rotation shake reads at any distance; translation shake only reads near objects. Roll is the strongest axis. Starting amplitudes at shake 1: pitch 1.2, yaw 1.2, roll 2.5 degrees; offset 0.35 studs on X and Y; 22 noise samples per second; decay 1.6 per second.
- `GuiService.ReducedMotionEnabled` (read-only, client) is true when the player turned on Reduce Motion. Treat it as "no shake, no flash, no FOV punch". Also expose a 0 to 1 intensity setting.
- Hit-stop: `AnimationTrack:AdjustSpeed(0)` pauses a track; restore the previous `track.Speed` (read-only property) after 0.05 to 0.12 s. `ParticleEmitter.TimeScale` (0 to 1) can freeze particles the same way.
- `Camera.FieldOfView` is clamped to 1 to 120, default 70. Punch by 3 to 8 degrees: out in 0.05 s, back in 0.2 s.
- Trauma guide (starting values): light hit 0.2, heavy hit 0.4, explosion nearby 0.8, boss slam 1.0.

## Code
ModuleScript `CameraFx` in ReplicatedStorage, required by client scripts only.

```lua
--!strict
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local CameraFx = {}
CameraFx.intensity = 1 -- player setting, 0 (off) to 1

local DECAY = 1.6 -- trauma per second
local FREQUENCY = 22 -- noise samples per second
local MAX_ANGLE = Vector3.new(1.2, 1.2, 2.5) -- degrees: pitch, yaw, roll
local MAX_OFFSET = Vector2.new(0.35, 0.35) -- studs: x, y

local trauma = 0
local seed = math.random() * 100 + 0.5

local function motionScale(): number
	return if GuiService.ReducedMotionEnabled then 0 else CameraFx.intensity
end

function CameraFx.shake(amount: number)
	trauma = math.clamp(trauma + amount, 0, 1)
end

-- Distance falloff: full trauma at the source, none at `radius` studs.
function CameraFx.shakeFrom(position: Vector3, maxTrauma: number, radius: number)
	local distance = (Workspace.CurrentCamera.CFrame.Position - position).Magnitude
	local falloff = math.clamp(1 - distance / radius, 0, 1)
	CameraFx.shake(maxTrauma * falloff * falloff)
end

RunService:BindToRenderStep("CameraFxShake", Enum.RenderPriority.Camera.Value + 1, function(dt: number)
	if trauma <= 0 then
		return
	end
	trauma = math.max(trauma - DECAY * dt, 0)
	local scale = motionScale()
	if scale <= 0 then
		return
	end
	local shake = trauma * trauma * scale
	local t = os.clock() * FREQUENCY
	local function n(channel: number): number
		return math.noise(t, seed + channel * 17.3)
	end
	local camera = Workspace.CurrentCamera
	camera.CFrame *= CFrame.new(MAX_OFFSET.X * shake * n(1), MAX_OFFSET.Y * shake * n(2), 0)
		* CFrame.Angles(
			math.rad(MAX_ANGLE.X * shake * n(3)),
			math.rad(MAX_ANGLE.Y * shake * n(4)),
			math.rad(MAX_ANGLE.Z * shake * n(5))
		)
end)

local baseFov: number? = nil
function CameraFx.fovPunch(delta: number, outTime: number, backTime: number)
	local scale = motionScale()
	if scale <= 0 then
		return
	end
	local camera = Workspace.CurrentCamera
	local base = baseFov or camera.FieldOfView
	baseFov = base
	local out = TweenService:Create(camera, TweenInfo.new(outTime, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ FieldOfView = math.clamp(base + delta * scale, 1, 120) })
	out.Completed:Once(function(state)
		if state ~= Enum.PlaybackState.Completed then
			return -- a newer punch took over
		end
		local back = TweenService:Create(camera,
			TweenInfo.new(backTime, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { FieldOfView = base })
		back.Completed:Once(function(backState)
			if backState == Enum.PlaybackState.Completed then
				baseFov = nil
			end
		end)
		back:Play()
	end)
	out:Play()
end

local flashFrame: Frame? = nil
local lastFlashes: { number } = {}
function CameraFx.flash(color: Color3, alpha: number, seconds: number)
	if motionScale() <= 0 then
		return
	end
	local now = os.clock()
	for i = #lastFlashes, 1, -1 do
		if now - lastFlashes[i] > 1 then
			table.remove(lastFlashes, i)
		end
	end
	if #lastFlashes >= 3 then
		return -- never more than 3 flashes in any second
	end
	table.insert(lastFlashes, now)
	if not flashFrame then
		local gui = Instance.new("ScreenGui")
		gui.Name = "CameraFxFlash"
		gui.IgnoreGuiInset = true
		gui.ResetOnSpawn = false
		gui.DisplayOrder = 50
		local frame = Instance.new("Frame")
		frame.Size = UDim2.fromScale(1, 1)
		frame.BorderSizePixel = 0
		frame.BackgroundTransparency = 1
		frame.Interactable = false
		frame.Parent = gui
		gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
		flashFrame = frame
	end
	local frame = flashFrame :: Frame
	frame.BackgroundColor3 = color
	frame.BackgroundTransparency = 1 - math.clamp(alpha * CameraFx.intensity, 0, 0.6)
	TweenService:Create(frame, TweenInfo.new(seconds), { BackgroundTransparency = 1 }):Play()
end

-- Freeze the animations of the attacker and victim for a few frames.
function CameraFx.hitStop(animators: { Animator }, seconds: number)
	local frozen: { { any } } = {}
	for _, animator in animators do
		for _, track in animator:GetPlayingAnimationTracks() do
			if track.Speed ~= 0 then
				table.insert(frozen, { track, track.Speed })
				track:AdjustSpeed(0)
			end
		end
	end
	task.delay(seconds, function()
		for _, entry in frozen do
			local track: AnimationTrack = entry[1]
			if track.IsPlaying then
				track:AdjustSpeed(entry[2])
			end
		end
	end)
end

return CameraFx
```
Typical hit: `CameraFx.hitStop({ attackerAnimator, victimAnimator }, 0.07)`, `CameraFx.shake(0.3)`, `CameraFx.fovPunch(4, 0.05, 0.2)`, plus [[Recipe - Impact stack]] at 0 ms. Start the shake when the hit-stop ends for a stronger release.

## Pitfalls
- Shake applied before the camera scripts run is overwritten. The priority must be above `Camera.Value`.
- Multiplying `camera.CFrame` relies on the default camera recomputing its CFrame every frame; with a `Scriptable` camera that you set once, the shake accumulates. In that case store the unshaken CFrame and reapply it each frame.
- Additive trauma without the clamp turns a crowd fight into constant maximum shake. Keep the clamp and the squared response.
- Hit-stop longer than about 0.12 s reads as lag. Never yield gameplay code for it; only animations pause.
- Whether a client-side `AdjustSpeed(0)` on the local character replicates to others is not confirmed; each client should run its own hit-stop from the replicated hit event.
- The 3 flashes per second limit follows general photosensitivity guidance (WCAG, recall); the cap on flash alpha at 0.6 is a starting value.
- Another system tweening `FieldOfView` (sprint zoom) will fight the punch. Route all FOV changes through one module.

## Verify in Studio
Not run. Check shake in first and third person, that shake stops when Reduce Motion is on, that FOV returns exactly to its base after overlapping punches, and that hit-stop restores looped tracks.

Related: [[Recipe - Impact stack]], [[Recipe - Explosion]], [[Recipe - Sword slash arc]], [[AnimationTrack and Animator - reference]], [[TweenService and easing - reference]]
