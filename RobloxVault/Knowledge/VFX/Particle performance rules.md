---
region: vfx
evidence: docs-read
title: Particle performance rules
type: checklist
domain: vfx
tags: [performance, particles, mobile, vfx, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/effects/particle-emitters, https://devforum.roblox.com/t/improve-the-performance-of-particleemitters/3547121]
related: [[ParticleEmitter - property reference]]
---

# Particle performance rules

## Use when
Any effect meant to run on phones or in busy scenes.

## Official guidance
- Keep Rate as low as possible; change size, lifetime and texture to reach the look.
- Size costs fill-rate. Count costs overdraw, worst when particles overlap.
- Mobile limits are much lower than desktop (Rate cap 100/s vs 400/s).
- Flipbooks are deactivated by clients low on memory. Reusing textures costs less memory.
- Test with Studio's Editor Quality Level setting.

## Community guidance (unverified)
- Running visual effects on the client is common practice.
- Claims about culling of off-screen particles and Emit bypassing graphics level conflict between threads; measure instead.

## Rules for recipes
1. Use `Emit` bursts for impacts, not high Rate.
2. Keep individual particle sizes small unless the effect needs a large sprite.
3. Reuse one texture across several emitters in an effect.
4. Give every effect a plain (non-flipbook) fallback.
5. Measure with the MicroProfiler before and after changes.

## Check
Profile on a low-end phone, or at the lowest Editor Quality Level, with the effect firing repeatedly.
