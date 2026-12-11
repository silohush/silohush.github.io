---
region: ui
evidence: docs-read
title: Pattern - Composition-first menu design
type: pattern
domain: ui
tags: [menu, composition, design-process, luminance, selection, draft, brain/occipital]
difficulty: advanced
roblox_verified: 2026-12
tested_in_studio: false
sources: [user reference: main menu study v1 vs v2]
related: [[Pattern - Themed shop template]]
---

# Pattern - Composition-first menu design

## Source
Your design-study image. Numbers below are read from its on-screen captions.

## What it shows
- v1, conventional: list of items, figure, wallpaper. Mean L* 17 (dark).
- v2, composition-first: graphic composition, mean L* 45 (much brighter, more contrast). Items are oversized, stacked and tilted over a large circle with diagonal stripes; the hero avatar is live, outlined and flat-lit, rotated -22 degrees, 1.25x screen height.
- "v2 comp (browser, before any Roblox work)": the layout was designed in a browser first.
- Selection: the chosen item inverts (black text on an orange-and-white bar). Submenu shifts register: items move into a dark panel.
- Keyboard hints: navigate, select, back.

## Method
1. Compose the screen as one graphic image first, in a browser or design tool, before touching Studio.
2. Set a brightness target. Measure mean L* of a screenshot (CIELAB L*); v1 at 17 was too dark, v2 at 45 was the goal.
3. Place the hero (avatar, viewport frame or mesh) as part of the composition: size above screen height, tilted.
4. Build in Roblox: text as TextLabels with rotation, stripes and circle as Frames with UICorner, avatar through a ViewportFrame or the live character.
5. Selection animation: tween the highlight bar position and invert the text colour.

## Pitfalls
- Rotated text becomes hard to read at small sizes; test on a phone.
- Tilted layouts need AnchorPoint and rotation tested at several aspect ratios.

## Check
Screenshot, convert to Lab, compare mean L* with the target; test keyboard-only navigation.
