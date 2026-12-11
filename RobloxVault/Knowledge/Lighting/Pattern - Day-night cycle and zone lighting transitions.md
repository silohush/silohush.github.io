---
title: Pattern - Day-night cycle and zone lighting transitions
type: pattern
region: lighting
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [lighting, tween, cycle, brain/vfx]
---
# Pattern - Day-night cycle and zone lighting transitions

**Use when:** a day-night cycle, or a different look per zone that blends when the player crosses.

## Key facts
- `Lighting.ClockTime` is a float of hours and is not replicated (per the API dump), so a client script can drive its own time of day.
- Tween colours and numbers with `TweenService`; `Color3` and `number` properties tween fine.
- Drive both from one client module so every player sees smooth changes and the server stays untouched.

## Code
```lua
-- ModuleScript in ReplicatedStorage: LightingZones
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local Zones = {}
local active: { Tween } = {}

-- lightingProps: properties of Lighting (Brightness, Ambient, ...); atmosphereProps: properties of the Atmosphere child
function Zones.transition(lightingProps: { [string]: any }, atmosphereProps: { [string]: any }?, seconds: number)
	for _, tween in active do
		tween:Cancel()
	end
	table.clear(active)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local function run(instance: Instance, props: { [string]: any })
		local tween = TweenService:Create(instance, info, props)
		table.insert(active, tween)
		tween:Play()
	end
	run(Lighting, lightingProps)
	local atmo = Lighting:FindFirstChildOfClass("Atmosphere")
	if atmo and atmosphereProps then
		run(atmo, atmosphereProps)
	end
end

return Zones
```
```lua
-- LocalScript: slow day cycle (24 in-game hours in 12 minutes)
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
RunService.Heartbeat:Connect(function(dt)
	Lighting.ClockTime = (Lighting.ClockTime + dt * (24 / 720)) % 24
end)
```

## Pitfalls
- Passing a key that is not a property of the instance (for example `Atmosphere` on `Lighting`) errors, which is why the module takes two tables.
- Overlapping zones: the module cancels the running tweens before starting new ones.
- `TimeOfDay` string tweens are not supported; use `ClockTime`.

## Verify in Studio
Not run. Check that cancelling mid-tween leaves a sensible colour, and that `Atmosphere` is found when it is added after the script starts.

Related: [[Reference - Lighting service properties]], [[Recipe - Lighting mood presets]], [[TweenService and easing - reference]]
