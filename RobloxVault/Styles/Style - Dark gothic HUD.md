---
title: Style - Dark gothic HUD
type: style
region: styles
status: observed-from-references
verified: 2026-12-12
tags: [style, ui, hud, brain/styles]
---
# Style - Dark gothic HUD

From clip 13093 in [[Intake log - batch 5]]. Sibling of [[Style - Dark fantasy shop UI]].

- **Palette:** iron grey and near-black frame, bone for ornaments and markers, blood red for the fill and the heart. No third hue.
- **Ornament vs state:** the heart-in-goblet, beaded chain, skull marker and blood-drip trim are static images. Only the red fill, the potion level and a slow heart pulse change. That keeps the animation budget at three tweens.
- **Bar as arched slots:** the health bar is a row of arched cells. Build it as a UIListLayout of equal ImageLabels (one per 10 hp), so damage empties cells instead of squeezing a stretched image. See [[Reference - UI layout objects and constraints]].
- **Heart pulse:** scale 1.0 to 1.06 over 0.6 s, Sine, repeat; speed it up below 30% health. Starting values (mine).
- **Potion slot:** fill from the bottom with a clipped frame (ClipsDescendants) inside the glass shape; cooldown or count shown as small bone-coloured text.
- **Art source:** the ornaments need an image set; generate or paint them, do not trace a reference. Tokens in one table ([[Pattern - Themed shop template]]).
- Build with [[Workflow - UI build]]; HUD structure in [[Recipe - HUD health currency cooldown and objectives]].
