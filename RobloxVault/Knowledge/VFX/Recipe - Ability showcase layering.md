---
title: Recipe - Ability showcase layering
type: recipe
region: vfx
status: assumption
verified: 2026-12-12
tags: [vfx, ability, layering, brain/vfx]
---
# Recipe - Ability showcase layering

**Use when:** a big ability or a weapon trailer needs the "massive layered burst" look (clip 13637 in [[Intake log - batch 5]]): ground rings, light pillars, streaking colour trails and a burst on top of each other. Structure decoded from frames; all counts and timings are mine.

## Five layers, in this order of time
| t (s) | Layer | Tool | Recipe |
|---|---|---|---|
| 0.00 | Telegraph ring on the ground | Part decal or Beam ring | [[Recipe - Rune magic circle]] |
| 0.15 | Light pillar rising from the ring | Neon cylinder, Transparency 0.5 to 1 | [[Technique - Crystal glow]] |
| 0.30 | Burst: core flash then sparks | ParticleEmitter:Emit | [[Recipe - Impact stack]], [[Recipe - Explosion]] |
| 0.30 | Expanding shockwave rings, 2 or 3, staggered 0.08 s | Neon ring Part scale tween | [[Recipe - Shockwave ground ring]] |
| 0.40 to 1.5 | Colour trails and drifting embers | Trail / ParticleEmitter | [[Recipe - Projectile with trail]], [[Recipe - Ambient environment particles]] |

## Rules
- One palette per ability: 2 colours plus white core. Reference clips look rich because each layer is a different size and brightness of the same hue.
- Bursts use `Emit(count)` once; ongoing layers use Rate with short Lifetime. Never exceed [[Particle performance rules]] caps; the preset check `Tools/vfx_check.py` counts live particles per quality tier ([[Workflow - VFX preset check]]).
- Camera shake 0.15 to 0.25 s on the burst ([[Technique - Camera shake and hit-stop]]); bloom bump through [[Glow tools - Bloom Highlight and friends]] and fade it back.
- Quality tiers: low drops layers 4 and 5, mid halves particle counts, high is full.
- Weapon trailers: spin the weapon on a turntable and run layers 3 to 5 from its tip attachment.
