---
region: animation
evidence: docs-read
title: Recipe - Paired attacker and victim with hit marker
type: pattern
domain: animation
tags: [combat, paired, markers, hit-reaction, draft, brain/cerebellum]
difficulty: advanced
roblox_verified: 2026-12
tested_in_studio: false
sources: [https://create.roblox.com/docs/animation/events, https://create.roblox.com/docs/reference/engine/classes/AnimationTrack]
related: [[AnimationTrack and Animator - reference]], [[Recipe - Retime a clip to gameplay length]]
---

# Paired attacker and victim animation

## Status
Pattern from your reference plus official marker API. Numbers marked (reference) come from the viewer overlay.

## Reference
`ToS_SP_Thrust + ToS_SP_ThrustVic (paired, victim = grey dummy)`, clip length 1.90 s, hit marker at 1.417 s, spear grip taken from the clip, side orthographic view.

## Pattern
1. Author two clips of equal length: attacker and victim.
2. Add a marker `Hit` at the contact frame in both clips (1.417 s in the reference, about frame 43 at 30 fps).
3. Play both on the same server tick; start the victim's clip when the attacker's starts.
4. On the attacker's `Hit` marker: apply damage, play impact VFX and sound, apply hit-stop.
5. Keep the victim's clip aligned: if you retime one, retime the other by the same ratio.

```lua
attackerTrack:GetMarkerReachedSignal("Hit"):Connect(function()
	-- server: validate range and apply damage
	-- client: spawn impact VFX at the contact point
end)
attackerTrack:Play()
victimTrack:Play()
```

## Pitfalls
- Marker fires on the client that plays the track; damage must be decided on the server.
- Clips drift if either is retimed alone.
- Victim must be stunned or unable to move for the clip length.

## Check
Scrub both clips in a viewer with the hit marker highlighted; contact must coincide.
