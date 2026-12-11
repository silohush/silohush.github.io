---
region: vfx
evidence: docs-read
title: Beam and Trail - property reference
type: reference
domain: vfx
tags: [beam, trail, vfx, reference, roblox-docs, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/Beam, https://create.roblox.com/docs/reference/engine/classes/Trail, https://create.roblox.com/docs/effects/beams, https://create.roblox.com/docs/effects/trails]
related: [[ParticleEmitter - property reference]], [[Recipe - Laser beam]]
---

# Beam and Trail - property reference

## Use when
Building lasers, lightning, chains of light, sword trails or dash trails. No default values are published for either class; set every property you use.

## Beam (needs Attachment0 and Attachment1)
| Property | Meaning |
|---|---|
| Attachment0 / Attachment1 | Endpoints; both required |
| Width0 / Width1 | Width in studs at each end; below 0 is clamped to 0 |
| CurveSize0 | Studs from Attachment0 toward its +X for Bezier control point P1 |
| CurveSize1 | Studs from Attachment1 toward its -X for control point P2 |
| Segments | Curve resolution (more = smoother) |
| FaceCamera | Beam always faces the camera |
| Texture / TextureMode / TextureLength / TextureSpeed | Image, Wrap or Static or Stretch, repeat length, scroll speed |
| Color | ColorSequence |
| Transparency | NumberSequence |
| LightEmission / LightInfluence | 1 additive glow / 0 ignore scene light (as used in the docs sample) |
| ZOffset | Layering order for stacked beams |
| Brightness, Enabled | Present; not described on page |
| `SetTextureOffset(n)` | Method; parameter default 0 |

## Trail (needs Attachment0 and Attachment1; removing one stops the texture rendering)
| Property | Meaning |
|---|---|
| Lifetime | Seconds the trail persists; docs example compares 0.5 and 3.0 |
| MinLength / MaxLength | Present; not described on page |
| WidthScale | NumberSequence; not described on page |
| Texture / TextureMode / TextureLength | As for Beam; Static with TextureLength 2 in the paw-print sample |
| Color, Transparency | Over the trail's lifetime |
| FaceCamera, LightEmission, LightInfluence, Brightness, Enabled | As for Beam |
| `Clear()` | Method |

Trail has no Width0/Width1, ZOffset, TextureSpeed, CurveSize or Segments. Width comes from the distance between the two attachments.

## Docs sample values
Beam from scratch: attachments at (0,10,0) and (0,10,10); Color white to (0,255,255); LightEmission 1; LightInfluence 0; Texture `rbxasset://textures/particles/sparkles_main.dds`; TextureMode Wrap; TextureLength 1; TextureSpeed 1; Transparency (0,0) (0.8,0) (1,1); CurveSize0 2; CurveSize1 -2; FaceCamera true; Segments 10; Width0 0.2; Width1 2.

Layered beams: three beams on the same attachments, widths 3, 2, 1, ZOffset 0, 0.01, 0.02.

Gradient trail: Color red to blue. Part 4x1x2, attachments at (-2,0,0) and (2,0,0).

## Pitfalls
- Beams forum reports: curvature can flatten on low graphics levels. Test at low quality (community report, unverified).
- Missing an attachment: nothing renders.

## Check
Test in Studio at low and high Editor Quality Level.
