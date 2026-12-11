---
region: vfx
evidence: docs-read
title: Recipe - Waterfall (beams plus particles)
type: recipe
domain: vfx
tags: [waterfall, beam, particleemitter, environment, recipe, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/create-waterfalls]
related: [[ParticleEmitter - property reference]], [[Beam and Trail - property reference]], [[Particle performance rules]]
---

# Recipe - Waterfall

## Use when
A stylised waterfall for a map: five layers (cascade beams, splashes, white water, foam, mist plus rainbow).

## Result
A layered waterfall. Each layer sits on an invisible anchored Part (Transparency 1) inside a Workspace folder.

## Cascades (Beams)
Attachments on two anchored blocks per beam, one pointing along the flow.

| Beam | Width0 / Width1 | CurveSize0 / 1 | TextureSpeed | TextureLength | Other |
|---|---|---|---|---|---|
| OutflowWater | 60 / 20 | - | 0.4 | 64 | Texture 4787437624, TextureMode Wrap |
| FastDrop | 5 / 10 | 10 / 20 | 1.3 | 2 | Texture 16808804567, ZOffset 2, FaceCamera on |
| SlowDrop (copy of FastDrop) | 5 / 20 | 10 / 20 | 1 | 1.5 | ZOffset 0 |

Colors (time: RGB). OutflowWater: 0: 208,247,255; 0.135: 146,235,255; 0.248: 255,255,255; 0.384: 128,183,202; 0.757: 166,213,248; 1: 255,255,255. FastDrop: 0: 208,247,255; 0.135: 210,246,255; 0.25: 255,255,255; 0.384: 163,187,202; 0.757: 214,229,248; 1: 255,255,255.

Transparency (time: value). OutflowWater: 0: 1; 0.375: 0.725; 0.615: 0; 0.92: 1; 1: 1. FastDrop: 0: 1; 0.115: 0; 0.835: 0; 0.881: 0.994; 1: 1.

## Emitters
| Emitter | Texture | Lifetime | Rate | Speed | SpreadAngle | Acceleration | Rotation / RotSpeed | LightEmission / Influence | Other |
|---|---|---|---|---|---|---|---|---|---|
| SplashDense | 16829556885 | 0.25-0.35 | 30 | 20-35 | 50, 50 | 0,-40,0 | -45..45 / -40..40 | 0.5 / 0.1 | |
| SplashDroplets | 17082061238 | 0.15-0.6 | 20 | 20-35 | 50, 50 | 0,-40,0 | same | 0.5 / 0.1 | |
| GentleWW | 16808075391 | 1.25-1.5 | 12 | 15-18 | 5, 5 | 0,-35,0 | -45..45 / -40..40 | 0.6 / 0.1 | ZOffset 2, Drag 0.25 |
| TurbulentWW | 16808075391 | 0.25-0.5 | 20 | 5-6 | 5, 5 | 0,-15,0 | same | 0.6 / 0.1 | ZOffset 2, Drag 0.25 |
| FoamRipples | 16811365086 | 0.5-0.7 | 5 | 0-0.01 | - | - | 0..360 / -15..15 | 0.25 / 0 | Orientation VelocityPerpendicular |
| Mist (BaseMist) | 16830667309 | 0.5-1 | 20 | 35-50 | 25, 25 | -10,-25,-10 | -360..360 / -50..50 | - | ZOffset 2, Drag 1.5 |
| Mist (RiseMist) | 16830667309 | 4 | 3 | 25 | - | 0,0,0 | - / -10..10 | - | Drag 1, faces the sky |
| Rainbow | 16828911033 | 2-4 | 0.25 | 0 | - | - | -20 / - | 1 / 0 | Size 25, Drag 1 |

Size and Transparency curves (time: value, envelope):
- SplashDense Size 0: 1.81 (0.562), 1: 5.75 (1.31). Transparency 0: 1, 0.5: 0.181, 1: 1.
- SplashDroplets Size 0: 1.81 (0.562), 1: 8.69 (1.31). Transparency 0: 1, 0.104: 0.0625, 0.429: 0.0562, 1: 1.
- GentleWW Size 0: 1.13 (0.562), 1: 5.56 (0.563). Transparency 0: 1, 0.143: 0.462, 0.336: 0.462, 0.622: 0.788, 1: 1.
- TurbulentWW Size 0: 1.6 (0.562), 1: 2.63 (0.563). Transparency 0: 1, 0.156: 0.0437, 0.55: 0.075, 1: 1.
- FoamRipples Size 0: 5, 1: 20 (envelope 5). Transparency 0: 1, 0.143: 0.119, 0.664: 0.125, 1: 1.
- Mist Size 0: 8, 1: 10. Transparency 0: 1, 0.0971: 0.8, 1: 1. RiseMist Size 0: 20, 1: 25.
- Rainbow Transparency 0: 1, 0.497: 0.363, 1: 1.

Colors: splashes and white water 0: 189,246,255 to 1: 255,255,255. Mist 0: 171,244,255; 0.339: 251,254,255; 1: 255,255,255.

## Pitfalls
- The page text and values disagree in four places (mist lifetime, rainbow lifetime, GentleWW speed, RiseMist size). This note uses the values from the page's property lists.
- Texture asset IDs are Roblox-owned assets from the sample; confirm they still load in your place.
- Set the helper parts to Transparency 1 and Anchored.

## Check
Play at several quality levels. All five layers should read from a distance, and mist should rise rather than clump at the base.
