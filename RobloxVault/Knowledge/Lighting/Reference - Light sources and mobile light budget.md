---
title: Reference - Light sources and mobile light budget
type: reference
region: lighting
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [lighting, lights, performance, brain/vfx]
---
# Reference - Light sources and mobile light budget

**Use when:** adding PointLight, SpotLight or SurfaceLight to props and effects.

## Key facts
- `Light` (base, not creatable): `Brightness` (default 1), `Color`, `Enabled`, `Shadows`.
- `PointLight` has `Range`; `SpotLight` and `SurfaceLight` add `Angle` and `Face`.
- `Range` is always clamped to 120 studs for all three (the `ExtendLightRangeTo120` setting is documented as unused).
- `Shadows = true` makes a light cast shadows when blocked; costly.
- Lights light the 3D scene, not the UI; Neon and `LightEmission` only make things look bright.

## Budget (starting values)
| Platform class | Lights visible at once | Shadow-casting lights |
|---|---|---|
| mobile low | 8 | 0 |
| mobile mid | 16 | 1 |
| desktop | 40 | 4 |

- Torches and braziers: Range 12 to 18, Brightness 1 to 2, warm colour; flicker with a small `Brightness` noise.
- Do not put one light on every pet or particle; use one light on the largest effect.
- Turn `Enabled` off for lights far from the camera.

## Code
```lua
-- flicker for a brazier, LocalScript
local RunService = game:GetService("RunService")
local light: PointLight = script.Parent.PointLight
local seed = math.random() * 100
RunService.Heartbeat:Connect(function()
	light.Brightness = 1.6 + (math.noise(seed, os.clock() * 4) * 0.5)
end)
```

## Pitfalls
- 100 lights with `Shadows` on freezes weak phones.
- A light inside a transparent part still lights; hide the part, not the light, when culling.

## Verify in Studio
Not run. Profile with MicroProfiler on a phone emulator before trusting the budget table.

Related: [[Reference - Lighting service properties]], [[Recipe - Lighting mood presets]], [[Particle performance rules]]
