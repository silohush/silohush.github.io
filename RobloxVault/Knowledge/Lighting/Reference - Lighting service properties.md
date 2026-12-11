---
title: Reference - Lighting service properties
type: reference
region: lighting
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [lighting, reference, brain/vfx]
---
# Reference - Lighting service properties

**Use when:** setting the base look of a place from a script or in Studio.

## Key facts
Defaults are from the API dump (Studio 0.750); meanings from the Lighting class docs.

| Property | Default | What it does |
|---|---|---|
| `Brightness` | 1 | strength of sun and moon light |
| `Ambient` | 0.5, 0.5, 0.5 | fill colour in sheltered (shadowed) areas |
| `OutdoorAmbient` | 0.5, 0.5, 0.5 | fill colour in open areas; wins over `Ambient` while `Ambient` channels do not exceed it |
| `ColorShift_Top` / `ColorShift_Bottom` | black | tint on surfaces facing the sun / facing away |
| `ClockTime` / `TimeOfDay` | 14 / "14:00:00" | sun position; `ClockTime` is a number of hours, `TimeOfDay` a string |
| `GeographicLatitude` | 41.73 | sun path tilt |
| `ExposureCompensation` | 0 | -5 to 5, each +1 is double exposure, applied before tonemapping |
| `EnvironmentDiffuseScale` | 0 | ambient derived from the sky; lower `Ambient`/`OutdoorAmbient` when raising it |
| `EnvironmentSpecularScale` | 0 | sky reflection on smooth surfaces; needed for believable metal |
| `GlobalShadows` | false | sun and moon shadows |
| `ShadowSoftness` | 0.5 in the dump (docs text says 0.2) | blur of shadows; only on shadow-map lighting |
| `LightingStyle` | Realistic | `Enum.LightingStyle.Realistic` or `Soft` (stylised) |
| `PrioritizeLightingQuality` | true | which to shrink first on weak devices: shading quality (true) or view distance (false) |
| `FogColor` / `FogStart` / `FogEnd` | 0.75 grey / 0 / 100000 | classic fog; hidden while an `Atmosphere` is present |

- `Lighting.Technology` is deprecated, non-scriptable and Studio-only. It was superseded by `LightingStyle` plus `PrioritizeLightingQuality`. Enum.Technology still lists Legacy, Voxel, Compatibility, ShadowMap, Future and Unified, with Legacy and Unified deprecated. Do not teach old advice that says "set Technology to Future in code".
- Dark scenes: lower `Brightness` and the ambients together; do not rely on `ClockTime` alone, because night still keeps ambient.

## Code
```lua
-- Script in ServerScriptService, or a LocalScript for a per-player look
local Lighting = game:GetService("Lighting")
Lighting.Brightness = 2
Lighting.OutdoorAmbient = Color3.fromRGB(70, 80, 110)
Lighting.Ambient = Color3.fromRGB(40, 45, 70)
Lighting.ClockTime = 17.5
Lighting.ExposureCompensation = 0
Lighting.EnvironmentDiffuseScale = 0.5
Lighting.EnvironmentSpecularScale = 0.5
Lighting.GlobalShadows = true
```

## Pitfalls
- Setting `FogEnd` has no visible effect once an `Atmosphere` child exists.
- Properties set in a server script apply to everyone; use a LocalScript for per-zone or per-player moods.
- `ExposureCompensation` hides problems in bad ambient settings; fix the ambient first.

## Verify in Studio
Not run. Compare `ShadowSoftness` default and check that `Technology` shows as deprecated in the property panel.

Related: [[Reference - Atmosphere Sky and Clouds]], [[Reference - Post-processing effects]], [[Recipe - Lighting mood presets]]
