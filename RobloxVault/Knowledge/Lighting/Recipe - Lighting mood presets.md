---
title: Recipe - Lighting mood presets
type: recipe
region: lighting
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [lighting, presets, mood, brain/vfx]
---
# Recipe - Lighting mood presets

**Use when:** giving a map a consistent mood in one step; all numbers are starting values to tune by eye.

## Key facts
Property names verified in the API dump; every value below is a starting value (mine), not tested. Apply to `Lighting`, an `Atmosphere` child, `BloomEffect` and `ColorCorrectionEffect`.

| Preset | Brightness | OutdoorAmbient | Ambient | ClockTime | Atmosphere (Density, Offset, Color) | Bloom (Int, Thr) | Grade (Sat, Con, Tint) |
|---|---|---|---|---|---|---|---|
| Frost runway | 2.2 | 140,170,205 | 90,115,150 | 15 | 0.32, 0.3, 200,225,250 | 0.5, 0.9 | 0.1, 0.1, 225,240,255 |
| Ember wasteland | 1.4 | 120,70,50 | 70,35,30 | 18.5 | 0.42, 0.1, 210,120,70 | 0.7, 0.85 | 0.2, 0.2, 255,225,205 |
| Pine dusk | 1.6 | 90,95,120 | 55,60,80 | 18 | 0.38, 0.2, 170,160,190 | 0.4, 0.9 | 0.05, 0.1, 240,230,230 |
| Crypt | 0.4 | 25,28,40 | 15,15,25 | 0 | 0.5, 0, 40,45,60 | 0.5, 0.85 | -0.1, 0.2, 220,225,255 |
| Neon city night | 0.8 | 40,35,80 | 30,25,70 | 0 | 0.35, 0.05, 60,40,120 | 1.0, 0.7 | 0.3, 0.2, 255,235,255 |
| Sunny simulator | 3 | 150,150,150 | 100,100,100 | 13 | 0.25, 0.4, 210,230,255 | 0.3, 0.95 | 0.2, 0.05, 255,250,240 |

## Code
```lua
local Lighting = game:GetService("Lighting")
local PRESETS = {
	frost = { Brightness = 2.2, OutdoorAmbient = Color3.fromRGB(140, 170, 205), Ambient = Color3.fromRGB(90, 115, 150), ClockTime = 15 },
	ember = { Brightness = 1.4, OutdoorAmbient = Color3.fromRGB(120, 70, 50), Ambient = Color3.fromRGB(70, 35, 30), ClockTime = 18.5 },
}
local function apply(name: string)
	for prop, value in PRESETS[name] do
		(Lighting :: any)[prop] = value
	end
end
apply("frost")
```

## Pitfalls
- Presets with a high Bloom `Intensity` plus Neon materials wash out; lower Intensity before lowering Brightness.
- Dark presets need guiding lights; see [[Guide - Lighting a map for readability]].
- Keep fog colour (or Atmosphere `Color`) close to the sky tone, or distant props show a hard edge.

## Verify in Studio
Not run. Judge each on a phone-sized viewport; tune brightness so the path stays readable.

Related: [[Reference - Lighting service properties]], [[Reference - Atmosphere Sky and Clouds]], [[Style - Runway biome map]]
