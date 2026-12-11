---
title: Reference - Atmosphere Sky and Clouds
type: reference
region: lighting
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [lighting, atmosphere, brain/vfx]
---
# Reference - Atmosphere Sky and Clouds

**Use when:** building depth, haze and a sky that fits the mood.

## Key facts
`Atmosphere` (child of `Lighting`), defaults from the API dump:

| Property | Default | Meaning (docs) |
|---|---|---|
| `Density` | 0.395 | particles in the air; obscures world and terrain, not the skybox directly |
| `Offset` | 0 | high gives a horizon silhouette against the sky, low blends distance into the sky; too low can ghost the skybox |
| `Color` | 0.78, 0.67, 0.42 | tint of the air near the sun |
| `Decay` | 0.36, 0.24, 0.05 | tint away from the sun; only visible when `Haze` and `Glare` are above 0 |
| `Glare` | 0 | glow around the sun; needs `Haze` above 0 |
| `Haze` | 0 | haziness above the horizon and into distance |

`Sky`: skybox faces (`SkyboxBk/Dn/Ft/Lf/Rt/Up`), `StarCount` 3000, `SunAngularSize` 21, `MoonAngularSize` 11, `CelestialBodiesShown` true, `SkyboxOrientation`. `Clouds`: `Cover` 0.5, `Density` 0.7, `Color` white, `Enabled` true (child of `Terrain`).

- Depth recipe: `Density` 0.3 to 0.45 (starting value), `Offset` 0.25, then match `Color` to the sky colour near the horizon so far objects fade into it.
- For a stylised hard cutoff use fog colour matching the sky and a short `FogEnd`, with no Atmosphere.
- Skybox textures: six square images; keep seams matching.

## Code
```lua
local Lighting = game:GetService("Lighting")
local atmo = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere")
atmo.Density = 0.38
atmo.Offset = 0.25
atmo.Color = Color3.fromRGB(190, 210, 235)
atmo.Decay = Color3.fromRGB(120, 140, 180)
atmo.Glare = 0.2
atmo.Haze = 1.2
atmo.Parent = Lighting
```

## Pitfalls
- Density that looks right in the editor camera can swallow gameplay at a low camera angle; test at play height.
- Several mood presets in one place: tween the same Atmosphere rather than swapping instances.

## Verify in Studio
Not run. Check the haze ghosting at `Offset` 0 and at the horizon from player eye height.

Related: [[Reference - Lighting service properties]], [[Recipe - Lighting mood presets]], [[Pattern - Day-night cycle and zone lighting transitions]]
