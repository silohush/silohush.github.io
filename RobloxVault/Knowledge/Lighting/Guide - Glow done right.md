---
title: Guide - Glow done right
type: guide
region: lighting
status: assumption
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [lighting, glow, bloom, brain/vfx]
---
# Guide - Glow done right

**Use when:** making magic, crystals and signs glow without blowing out the scene.

## Key facts
- Layers of glow: bright core colour (`Neon` material or high `LightEmission`), `BloomEffect` for the halo, a `PointLight` for light on nearby surfaces.
- `BloomEffect.Threshold` default is 0.95; only very bright pixels bloom. Lower it a little (0.8 to 0.9, starting value) to make coloured emissives glow.
- Keep the glow colour saturated and mid-bright; pure white blooms to a blob.
- Use one dominant glow colour per scene and a second accent only.
- `ParticleEmitter.LightEmission` 1 makes particles additive; pair with a dark background for the strongest read.

## Steps
1. Set the part to `Neon` with a saturated `Color`.
2. Add one `BloomEffect` in `Lighting` (Intensity 0.4 to 0.8, Size 24 to 40, starting values).
3. Add a `PointLight` with the same colour, Range 10 to 20, Brightness 1 to 2.
4. Check at game distance: the core should keep a visible edge.

## Pitfalls
- Bright daytime scenes bloom everything; glow reads best in dusk or dark presets.
- Many Neon parts plus a high Bloom `Size` is costly on phones.

## Verify in Studio
Not run.

Related: [[Reference - Post-processing effects]], [[Glow tools - Bloom Highlight and friends]], [[Technique - Crystal glow]]
