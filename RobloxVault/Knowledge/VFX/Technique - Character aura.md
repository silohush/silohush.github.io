---
region: vfx
evidence: docs-read
title: Technique - Character aura (particle emitters)
type: pattern
domain: vfx
tags: [aura, particleemitter, lockedtopart, character, draft, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://devforum.roblox.com/t/feedback-on-first-aura/2939951, https://devforum.roblox.com/t/how-to-create-auras/363876, https://devforum.roblox.com/t/how-do-yall-make-auras/1383893, https://create.roblox.com/docs/tutorials/curriculums/core/building/create-basic-visual-effects]
related: [[ParticleEmitter - property reference]], [[Particle performance rules]]
---

# Technique - Character aura

## Status
Technique from community threads; numeric recipes not published. Values marked (mine) are untested starting points.

## Use when
Flame, energy or smoke aura around a player character, like the blue-flame silhouette in your reference.

## Method (community, 2024)
- Flame: a couple of ParticleEmitters in each arm, each leg and the torso.
- LockedToPart on for flame emitters so the flame stays on the body.
- Separate smoke or fog emitter with LockedToPart off so it trails behind. One poster used Lifetime 10, Rate 1 for fog.
- Improve the look: several textures, random size, colour shift over lifetime (light green to lime in the example), smoke to suggest heat.
- Limit of ParticleEmitter: the 2021 thread says meshes (recoloured, resized, rotated, transparency-tweened) give more control than emitters or beams.

## Draft build (mine, untested)
1. Blue flame: Color from white-cyan to blue to dark blue over lifetime; LightEmission 1; Orientation FacingCameraWorldUp; Speed 2-4 upward; Lifetime 0.5-1; Size 0 to 2 to 0.
2. Add ForceField-free glow: one Highlight on the character, FillTransparency 0.8.
3. Spawn burst on activation with `Emit(20)` then low Rate while active.

## Script pattern
The 2019 snippet only handles PlayerAdded and never defines `hasAura`. Use CharacterAdded so respawns keep the aura:

```lua
local Players = game:GetService("Players")

local function addAura(character: Model)
	local root = character:WaitForChild("HumanoidRootPart")
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = "Aura"
	emitter.LockedToPart = true
	emitter.LightEmission = 1
	emitter.Parent = root
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(addAura)
	if player.Character then addAura(player.Character) end
end)
```
Run visual-only effects on the client where possible (community practice).

## Pitfalls
- Aura on the server for every player multiplies replication and cost.
- 8-10 emitters per character on a full server gets expensive on mobile; keep Rate low.

## Check
Run with 10+ players at lowest Editor Quality Level and watch frame rate.

## Needs from your references
Exact texture shapes, colour ramps and silhouette of the flame.
