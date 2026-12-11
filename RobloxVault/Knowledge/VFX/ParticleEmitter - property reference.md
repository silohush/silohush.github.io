---
region: vfx
evidence: docs-read
title: ParticleEmitter - property reference
type: reference
domain: vfx
tags: [particleemitter, vfx, flipbook, reference, roblox-docs, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter, https://create.roblox.com/docs/effects/particle-emitters]
related: [[Beam and Trail - property reference]], [[Particle performance rules]], [[Recipe - Waterfall]]
---

# ParticleEmitter - property reference

## Use when
Choosing or tuning any particle property. Defaults are not published on the docs pages; set every property you rely on explicitly.

## Limits stated by the docs
| Limit | Value |
|---|---|
| Rate | up to 400/s desktop, 100/s mobile |
| Lifetime | capped at 20 s; 0 prevents emission |
| FlipbookFramerate | max 30 fps |
| LightInfluence | 0 to 1 (Studio-created emitters start at 1; Instance.new starts at 0) |
| Emit(particleCount) | default count 16 |

## Properties
| Property | Type | Meaning |
|---|---|---|
| Texture / TextureContent | ContentId / Content | Image drawn on each particle |
| Color | ColorSequence | Tint over lifetime |
| Size | NumberSequence | Particle size over lifetime |
| Squash | NumberSequence | >0 narrows width, grows height; <0 the reverse |
| Transparency | NumberSequence | 0 opaque, 1 invisible, over lifetime |
| LightEmission | number | 0 normal blend, 1 additive (glow) |
| LightInfluence | number | How much scene light affects colour |
| Brightness | number | Scales emitted light when LightInfluence is 0 |
| Lifetime | NumberRange | Min/max particle age, seconds |
| Rate | number | Particles per second while Enabled |
| Speed | NumberRange | Initial speed in studs/s; negative reverses |
| SpreadAngle | Vector2 | Random angle on X/Z around EmissionDirection; 360 allowed |
| Acceleration | Vector3 | Studs/s squared in world axes |
| Drag | number | Seconds to lose half speed; negative grows speed exponentially |
| WindAffectsDrag | boolean | Follow Workspace.GlobalWind; only if Drag > 0 |
| Rotation / RotSpeed | NumberRange | Start angle (deg) / spin (deg/s) |
| Orientation | enum | FacingCamera, FacingCameraWorldUp, VelocityParallel, VelocityPerpendicular |
| EmissionDirection | NormalId | Face of the parent that emits |
| Shape / ShapeStyle / ShapeInOut / ShapePartial | enums / number | Emitter volume: Box, Sphere, Cylinder, Disc; Volume or Surface; Outward, Inward, InAndOut; partial = cylinder top radius, disc inner radius, sphere hemisphere angle |
| LockedToPart | boolean | Particles move with the parent |
| VelocityInheritance | number | 0 none, 1 same speed as parent |
| ZOffset | number | Render depth shift in studs without changing screen size |
| TimeScale | number | 0 to 1; 0 freezes |
| Enabled | boolean | false stops new spawns; existing particles expire |
| VelocitySpread | number | Deprecated; use SpreadAngle |

## Flipbook
| Property | Values |
|---|---|
| FlipbookLayout | None, Grid2x2, Grid4x4, Grid8x8, Custom |
| FlipbookSizeX / Y | Columns / rows, only with Custom |
| FlipbookMode | Loop, OneShot, PingPong, Random |
| FlipbookFramerate | NumberRange, max 30 |
| FlipbookStartRandom | Each particle starts on a random frame |
| FlipbookBlendFrames | Crossfade frames or swap instantly |
| FlipbookIncompatible | Error text if the texture cannot be a flipbook |

Texture resolution, frame size and file format for flipbooks are not stated on the pages read. Verify in Studio.

## Methods
- `Emit(count)` instant burst.
- `Clear()` removes particles from natural emission.

## Pitfalls
- Relying on defaults. None are published; set values explicitly.
- Rate at the cap on mobile. Over 100/s on mobile is ignored.
- Flipbooks may be disabled by the client on low-memory devices; give the effect a non-flipbook fallback look.

## Check
Play in Studio at several Editor Quality Levels and compare.
