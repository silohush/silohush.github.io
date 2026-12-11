---
title: Guide - Lighting a map for readability
type: guide
region: lighting
status: assumption
verified: 2026-12-11
sources: []
tags: [lighting, level-design, brain/vfx]
---
# Guide - Lighting a map for readability

**Use when:** making sure the player sees the path, threats and goals.

## Key facts
- Value contrast first: the walkable path should be lighter or darker than its surroundings by a clear step, and props should differ from the ground by value, not only hue.
- Guide with light: warm lights beside the route, a bright landmark at the end, darker dead ends.
- Keep ambient high enough that no gameplay area is unreadable; mood comes from colour, not from hiding the path.
- Fog and Atmosphere hide the far end, but keep fog start behind the farthest interactable.
- Shadows cost: `GlobalShadows` on for open maps, off for crowded mobile scenes (starting values).

## Steps
1. Block out with grey and set one preset from [[Recipe - Lighting mood presets]].
2. Screenshot at the lowest brightness setting you support; the path must still read.
3. Add the landmark light, then the route lights; remove any that do not help.
4. Check on a phone-sized viewport and in grayscale.

## Pitfalls
- Dark prop on dark ground disappears; check props against the ground, not the sky.
- Light colour changes how colours read; tune the palette under the final lighting.

## Verify in Studio
Not run.

Related: [[Recipe - Lighting mood presets]], [[Guide - Level design principles for Roblox maps]], [[Reference - Light sources and mobile light budget]]
