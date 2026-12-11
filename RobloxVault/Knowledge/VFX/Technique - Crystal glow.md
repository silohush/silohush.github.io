---
region: vfx
evidence: docs-read
title: Technique - Crystal glow
type: pattern
domain: vfx
tags: [crystal, gem, glow, vfx, draft, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://devforum.roblox.com/t/crystal-effect/397651, https://devforum.roblox.com/t/how-to-make-a-good-crystal-material/2996845]
related: [[Glow tools - Bloom Highlight and friends]], [[Technique - Pulsing glow]], [[ParticleEmitter - property reference]]
---

# Technique - Crystal glow

## Status
Draft. The sources give approaches, not recipes. Values marked (mine) are starting points to tune in Studio, not sourced.

## Use when
A gem or crystal pickup that reads as glowing and faceted, like the three coloured crystals in your reference screenshots.

## Approaches found (community)
1. Faceted mesh with ForceField material, textures as an overlay (2019 thread).
2. Imported mesh with vertex colours set far above 1, plus BloomEffect (2024 thread).
3. Particles with high brightness around the mesh (same thread; poster says probably deoptimised).
4. Lighting Technology Future for reflections on a glass-like crystal (2024 thread).

## Draft build
1. Model the crystal in Blender: 6-10 facets, hexagonal profile, one material. Import as a MeshPart.
2. Core glow: Material and colour per rarity. Pick one approach above and compare against the reference.
3. Outer glow: a second slightly larger copy, same mesh, Transparency (mine) 0.7, LightEmission-style look from Neon material.
4. Sparkles: ParticleEmitter, LightEmission 1, Rate (mine) 3, Lifetime (mine) 1-2, Speed 0, Size curve 0 to 0.5 to 0, Texture a soft 4-point star.
5. Pulse: see [[Technique - Pulsing glow]].
6. Colour per tier (mine): blue core to white-cyan highlight; magenta core to white highlight; gold core to orange edge.

## Pitfalls
- Reflectance gives a mirror, not a crystal.
- Transparency near 1 plus Highlight also gave a mirror in a poster's test.
- More than a few sparkle emitters per crystal multiplies cost across a lobby of pickups.

## Check
Compare side by side with the reference image at the same camera distance. Judge silhouette first, glow second.

## Needs from your references
Exact look of the facet pattern, highlight placement, and pulse timing.
