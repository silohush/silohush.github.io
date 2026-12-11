---
title: Guide - Colour and value planning for maps
type: guide
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Color3.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Team.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SpawnLocation.yaml]
tags: [colour, value, contrast, palette, accessibility, brain/world]
---
# Guide - Colour and value planning for maps

**Use when:** choosing or checking a map palette so paths, props, interactives and teams read at a glance on a phone.

## Key facts
- Value (lightness) carries readability; hue carries meaning. A map that works in greyscale works for colour-blind players too.
- `Color3` components are 0 to 1 (`Color3.new`), 0 to 255 (`Color3.fromRGB`), or hex (`Color3.fromHex`). `c:ToHSV()` returns hue, saturation, value in 0 to 1.
- `Team.TeamColor` and `SpawnLocation.TeamColor` are `BrickColor`, a fixed palette: choose team colours from BrickColor names, then match part colours to `team.TeamColor.Color`.
- Relative luminance (sRGB): linearise each channel, then `L = 0.2126 R + 0.7152 G + 0.0722 B`. Contrast ratio = `(Lhi + 0.05) / (Llo + 0.05)`. This is the WCAG formula, borrowed from UI; thresholds below are (starting value) for 3D scenes.

## Rules (starting value)
1. **Three value groups.** Ground, props, sky/backdrop each sit in a different third of the value range. Choose one of two schemes and keep it across the whole map:
   - Light ground, dark props (snow, desert, candy): characters and props read as silhouettes.
   - Dark ground, light or glowing props (lava, cave, night): the lane must then be marked with accent edges.
2. **Path contrast.** Walkable path against its surroundings: contrast ratio 1.6 or more. Lane against edge strip: 2.5 or more.
3. **Interactives.** Anything the player can use: contrast 3 or more against what is behind it, and it uses the accent hue.
4. **Accent budget.** One accent hue, under 10% of screen area, reserved for "go here / use this". A second accent only for danger. If decoration uses the accent, the signal is lost.
5. **Saturation budget.** Large surfaces under 50% saturation; small props up to 80%; only accents and VFX above.
6. **Distance.** Far objects shift toward the fog/sky colour and lose contrast: background layers are progressively closer in value to the sky.
7. **Danger.** One danger colour (red or the complement of the accent), always paired with a second cue: motion, spikes shape, particles or sound.
8. **Teams.** Blue versus orange (or blue versus red with different values: light blue, dark red). Avoid red versus green. Team areas tinted at 20 to 30% strength, team accents at full strength on spawn pads, flags, doors.
9. **Colour-blind check.** View a screenshot in greyscale and through a deuteranopia filter; every gameplay distinction must survive both. Never encode state by hue alone: add icon, pattern or value change.
10. **Count.** 5 to 7 palette roles in total: ground, ground B, wall, cap, accent, danger, fog.

## Code
```lua
-- ModuleScript in ReplicatedStorage: contrast checks a builder can run on its theme table
local Contrast = {}

local function linear(c: number): number
	return if c <= 0.04045 then c / 12.92 else ((c + 0.055) / 1.055) ^ 2.4
end

function Contrast.luminance(color: Color3): number
	return 0.2126 * linear(color.R) + 0.7152 * linear(color.G) + 0.0722 * linear(color.B)
end

function Contrast.ratio(a: Color3, b: Color3): number
	local la, lb = Contrast.luminance(a), Contrast.luminance(b)
	return (math.max(la, lb) + 0.05) / (math.min(la, lb) + 0.05)
end

-- Returns a list of failed rules for a theme with ground, groundB, accent, wall, fog colours.
function Contrast.check(theme: {[string]: Color3}): {string}
	local fails = {}
	if Contrast.ratio(theme.ground, theme.groundB) < 1.6 then table.insert(fails, "path vs side floor under 1.6") end
	if Contrast.ratio(theme.ground, theme.accent) < 2.5 then table.insert(fails, "lane vs edge accent under 2.5") end
	if Contrast.ratio(theme.accent, theme.wall) < 3 then table.insert(fails, "accent vs wall under 3") end
	local _, saturation = theme.ground:ToHSV()
	if saturation > 0.5 then table.insert(fails, "ground saturation over 0.5") end
	return fails
end

return Contrast
```
Example (computed): frost lane `#e9f1fb` against tile `#3f5fae` gives 5.3; against edge `#63e6ff` only 1.29, so the frost edge strip relies on Neon glow and hue, not value. That is a known weak point: on low graphics the strip can vanish against the lane; darken the strip or add a dark border line.

## Pitfalls
- Lighting changes everything: a palette checked as flat colours shifts under coloured ambient and fog. Recheck with a screenshot after the lighting pass.
- Neon parts look far brighter with bloom than the hex suggests, and plain at low quality.
- Player avatars are every colour. Do not rely on players contrasting with the ground; rely on name tags and outlines for gameplay-critical reads.
- BrickColor rounding: `BrickColor.new(Color3)` snaps to the nearest palette entry, which may not match the art accent.

## Verify in Studio
Not run. Take a phone-resolution screenshot per zone, convert to greyscale, and confirm path, interactives and hazards are still distinct.

Related: [[Recipe - Biome kits]], [[Reference - Materials MaterialVariant and part colour]], Guide - Guiding the player without UI (planned)
