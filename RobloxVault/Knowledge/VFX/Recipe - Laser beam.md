---
region: vfx
evidence: docs-read
title: Recipe - Laser beam trap
type: recipe
domain: vfx
tags: [laser, beam, recipe, obby, brain/occipital]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/tutorials/use-case-tutorials/vfx/laser-traps-with-beams]
related: [[Beam and Trail - property reference]]
---

# Recipe - Laser beam trap

## Use when
A visible laser that damages players on touch.

## Steps
1. Anchored Part `CollisionBox`, Transparency 1, sized to the laser's reach, inside a Model named `LaserBeamBlaster`.
2. Two Attachments in it: `StartAttachment` and `EndAttachment`.
3. Beam in CollisionBox: Attachment0 StartAttachment; Attachment1 EndAttachment; Texture 6060542021; Color 255,47,137; LightEmission 0.5; Width0 4; Width1 4; TextureSpeed 2; FaceCamera on.
4. Script as a child of `LaserBeamBlaster`:

```lua
local laserTrap = script.Parent
local collisionBox = laserTrap.CollisionBox

local function onTouch(otherPart)
	local character = otherPart.Parent
	local humanoid = character:FindFirstChildWhichIsA("Humanoid")
	if humanoid then
		humanoid.Health = 0
	end
end

collisionBox.Touched:Connect(onTouch)
```

## Pitfalls
- Touched fires on every body part; add a per-player debounce if the damage is not instant kill.
- This is a server Script. Handle damage on the server only.
- The box size is not given by the docs; match it to the beam length.

## Check
Walk through the beam in Test mode and confirm one kill per touch.
