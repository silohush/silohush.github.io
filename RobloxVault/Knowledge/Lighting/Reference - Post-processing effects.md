---
title: Reference - Post-processing effects
type: reference
region: lighting
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [lighting, post-effects, brain/vfx]
---
# Reference - Post-processing effects

**Use when:** adding bloom, grading, focus or blur on top of a scene.

## Key facts
All inherit `PostEffect` (so they have `Enabled`). Defaults from the API dump.

| Class | Property (default) |
|---|---|
| `BloomEffect` | `Intensity` 0.4, `Size` 24, `Threshold` 0.95 |
| `ColorCorrectionEffect` | `Brightness` 0, `Contrast` 0, `Saturation` 0, `TintColor` white, `ColorLutContent`, `ColorLutIntensity` 1 |
| `DepthOfFieldEffect` | `FarIntensity` 0.75, `NearIntensity` 0.75, `FocusDistance` 0.05, `InFocusRadius` 10 |
| `SunRaysEffect` | `Intensity` 0.25, `Spread` 1 |
| `BlurEffect` | `Size` 24 |

- Parent them to `Lighting` for the whole place (recall: they also work under the camera for local effects; unchecked).
- Bloom picks up bright pixels above `Threshold`; lowering `Threshold` makes more of the scene glow.
- Start grading with `Saturation` and `Contrast` between -0.2 and 0.3 (starting value) and a `TintColor` close to white.
- Blur for menus: tween `BlurEffect.Size` from 0 to about 16 and back; destroy or disable it afterwards.

## Code
```lua
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local blur = Instance.new("BlurEffect")
blur.Size = 0
blur.Parent = Lighting
TweenService:Create(blur, TweenInfo.new(0.25), { Size = 16 }):Play()
```

## Pitfalls
- Bloom on a white-heavy scene blows out UI-adjacent world areas; raise `Threshold` first.
- Depth of field is costly and hard to read on phones; keep it for cinematics.
- Leave one instance per effect type; duplicates stack.

## Verify in Studio
Not run. Confirm the parenting options and the bloom look on a mobile emulator.

Related: [[Reference - Lighting service properties]], [[Guide - Glow done right]], [[Technique - Camera shake and hit-stop]]
