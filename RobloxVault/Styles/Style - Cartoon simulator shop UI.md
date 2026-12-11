---
title: Style - Cartoon simulator shop UI
type: style
region: styles
status: implemented
verified: 2026-12-11
tags: [style, ui, shop, brain/occipital]
---
# Style - Cartoon simulator shop UI

From the Baddie Shop capture ([[Intake log - batch 4]]) and earlier shop references. Built by [[Workflow - UI build]].

- Every surface = **gradient + thick dark stroke (4 to 5 px) + rounded corner (10 to 20 px)**.
- **White text with a dark outline**, one rounded bold font (FredokaOne in Roblox).
- One **green** for buying, one **red** for close and for tags. Prices on a green bar at the card's foot.
- A big **featured card** (twice the width), a secondary card, a one-line maths bar ("x2 + x5 = x10"), then a row of small cards.
- **Side tabs** with an icon over a label; the active tab changes colour.
- The whole card is the touch target; a 30 px price bar is too small on a phone (found by the checker).
- Contrast for outlined text is judged against its outline. Small tags need a darker red than the button red.

Example: `Examples/UI/star_shop/`. Related: [[Pattern - Themed shop template]].
