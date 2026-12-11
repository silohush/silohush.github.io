---
region: vfx
evidence: docs-read
title: Glow tools - Bloom, Highlight, LightEmission, vertex colour
type: reference
domain: vfx
tags: [glow, bloom, highlight, forcefield, vertexcolor, crystal, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/BloomEffect, https://create.roblox.com/docs/reference/engine/classes/Highlight, https://devforum.roblox.com/t/how-to-make-a-good-crystal-material/2996845, https://devforum.roblox.com/t/crystal-effect/397651]
related: [[Technique - Crystal glow]], [[Technique - Pulsing glow]], [[ParticleEmitter - property reference]]
---

# Glow tools

## Use when
Choosing how to make something glow.

| Tool | What it is | Source grade |
|---|---|---|
| BloomEffect | Post effect in Lighting. Properties: Intensity, Size, Threshold. Defaults and ranges are not published. | official |
| Highlight | Instance with FillColor, FillTransparency, OutlineColor, OutlineTransparency, DepthMode, Adornee, Enabled. Defaults, ranges and any count limit are not published. | official |
| LightEmission 1 on particles, beams and trails | Additive blending, reads as glow | official |
| Neon material | Glowing material on parts | common knowledge, not on pages read |
| ForceField material | Suggested for crystal looks since 2019; textures act as an overlay | community, 2019 |
| High vertexColor on an imported mesh | Values far above 1 (one poster says "like 10") fake emissive, stronger with bloom | community, 2024; marked probably unoptimised by the poster |
| Lighting Technology Future | One poster found it gave bright-light reflections on a glass crystal | community, 2024 |

## Pitfalls
- The Reflectance property reflects the skybox, so it gives a mirror, not a crystal.
- Defaults are unknown; set Bloom and Highlight values explicitly and judge by eye.
- Vertex colour trick needs a custom mesh; it does not work on plain Parts.

## Check
View the object on a dark background at day and night lighting.
