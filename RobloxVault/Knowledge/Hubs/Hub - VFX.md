---
title: Hub - VFX
type: hub
region: lighting
status: generated
verified: 2026-12-11
tags: [hub, vfx, brain/vfx]
---
# Hub - VFX

Particles, beams, trails, camera feel, lighting and post effects. **40 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `vfx-build`.
- Tool: `python3 Tools/vfx_check.py` ([[Workflow - VFX preset check]]).
- Search: `python3 Tools/find.py "<words>" --hub vfx`

## Workflows (tools that run)
- [[Workflow - VFX preset check]]

## References
- [[Beam and Trail - property reference]] `docs-read`
- [[Glow tools - Bloom Highlight and friends]] `docs-read`
- [[ParticleEmitter - property reference]] `docs-read`
- [[Reference - Atmosphere Sky and Clouds]] `docs-read` - building depth, haze and a sky that fits the mood.
- [[Reference - Light sources and mobile light budget]] `docs-read` - adding PointLight, SpotLight or SurfaceLight to props and effects.
- [[Reference - Lighting service properties]] `docs-read` - setting the base look of a place from a script or in Studio.
- [[Reference - Post-processing effects]] `docs-read` - adding bloom, grading, focus or blur on top of a scene.
- [[TweenService and easing - reference]] `docs-read`

## Guides
- [[Guide - Glow done right]] `assumption` - making magic, crystals and signs glow without blowing out the scene.
- [[Guide - Lighting a map for readability]] `assumption` - making sure the player sees the path, threats and goals.

## Patterns (code)
- [[Pattern - Day-night cycle and zone lighting transitions]] `docs-read` - a day-night cycle, or a different look per zone that blends when the player crosses.
- [[Pattern - VfxKit emitter spec builder]] `docs-read` - any recipe in this vault gives an emitter stack as a `LAYERS` table. This module turns those tables into emitters and plays them. Every VFX recipe 
- [[Technique - Character aura]] `docs-read`
- [[Technique - Crystal glow]] `docs-read`

## Recipes
- [[Recipe - Ability showcase layering]] `assumption` - a big ability or a weapon trailer needs the "massive layered burst" look (clip 13637 in Intake log - batch 5): ground rings, light pillars, streaki
- [[Recipe - Ambient environment particles]] `docs-read` - a biome needs air: snowfall, drifting embers, fireflies, dust motes or falling leaves, everywhere the player goes, at a fixed particle budget.
- [[Recipe - Explosion]] `docs-read` - a bomb, barrel or boss attack needs a full explosion: flash, fireball, smoke, debris, embers, ground ring, light and camera shake.
- [[Recipe - Fire torch and brazier]] `docs-read` - a map needs torches, braziers or campfires: looping flame, embers, smoke and a flickering light, cheap enough to place dozens.
- [[Recipe - Heal buff aura and level-up burst]] `docs-read` - a character is healed or buffed (soft, rising, looping) or levels up (a one-second celebration: ring, spirals, light column, star fountain).
- [[Recipe - Ice and frost]] `docs-read` - an ice spell, freeze status or frozen prop needs shards, cold mist, glints and crystals that grow out of the ground.
- [[Recipe - Impact stack]] `docs-read` - a hit, landing or bullet strike needs to read instantly: one bright frame, a shape, flying bits, lingering dust, a mark and a light.
- [[Recipe - Laser beam]] `docs-read`
- [[Recipe - Lighting mood presets]] `assumption` - giving a map a consistent mood in one step; all numbers are starting values to tune by eye.
- [[Recipe - Lightning and electric arcs]] `docs-read` - a lightning strike, chain-lightning spell or a looping electric arc between two points needs a jagged, flickering bolt.
- [[Recipe - Pet halo]] `docs-read` - small creatures (about 2 studs) need orbiting wisps, sparkles and a ground ring, with 30 pets on screen on a phone.
- [[Recipe - Projectile with trail]] `docs-read` - a magic bolt, bullet tracer or thrown orb needs a core, glow, trail and a clean hand-off to an impact effect, reused from a pool.
- [[Recipe - Rarity tiers and egg hatch reveal]] `docs-read` - pets, items or loot need a consistent rarity look from common to mythic, and an egg or chest opening needs a timed reveal that scales with the tier
- [[Recipe - Rune magic circle]] `docs-read` - a spell, summon, checkpoint or buff zone needs a glowing circle on the ground with rotating layers, rising motes and a pulse when cast.
- [[Recipe - Shockwave ground ring]] `docs-read` - a slam, landing or explosion needs an expanding ring flat on the ground plus dust pushed outward.
- [[Recipe - Smoke dust and fog puffs]] `docs-read` - footsteps, landings, chimneys, vents or low ground fog need soft, lit, non-glowing particles.
- [[Recipe - Sword slash arc]] `docs-read` - a melee swing needs a readable arc, a blade trail and contact sparks timed to the hit frame.
- [[Recipe - Water splash ripple drip bubbles]] `docs-read` - something enters water (splash and ripples), water drips from a ceiling or pipe, or bubbles rise underwater. Complements Recipe - Waterfall.
- [[Recipe - Waterfall]] `docs-read`
- [[Technique - Pulsing glow]] `docs-read`

## Techniques
- [[Technique - Camera shake and hit-stop]] `docs-read` - hits, explosions and reveals need weight: camera shake, a short animation freeze, a screen flash and an FOV punch, all respecting accessibility set
- [[Technique - Flipbook particles and texture design]] `docs-read` - authoring particle textures (dot, spark, ring, smoke, shard) or an animated sprite sheet, and wiring the flipbook properties.

## Checklists
- [[Particle performance rules]] `docs-read`

## Examples (with evidence)
- [[Example - VFX presets]]

## Indexes
- [[00 VFX Index]] `docs-read`

Back to [[Hubs Index]] and [[Home]].
