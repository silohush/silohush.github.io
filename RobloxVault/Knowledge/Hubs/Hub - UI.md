---
title: Hub - UI
type: hub
region: ui
status: generated
verified: 2026-12-11
tags: [hub, ui, brain/ui]
---
# Hub - UI

Layout, input, motion, screens, styles, accessibility. **31 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `ui-build`.
- Tools: `Tools/ui_build.py` ([[Workflow - UI build]]), `Tools/ui_check.py` ([[Workflow - UI spec check]]).
- Search: `python3 Tools/find.py "<words>" --hub ui`

## Workflows (tools that run)
- [[Workflow - UI build]]
- [[Workflow - UI spec check]]

## References
- [[Reference - BillboardGui and SurfaceGui]] `docs-read` - UI must live in the 3D world: nameplates, damage numbers, markers, signs, in-world screens.
- [[Reference - Buttons and GuiButton input]] `docs-read` - wiring any TextButton or ImageButton, or deciding which element eats a click.
- [[Reference - CanvasGroup and clipping limits]] `docs-read` - fading a whole panel, cutting children to a rounded shape, or working out why something is not clipped.
- [[Reference - Gamepad and keyboard UI navigation]] `docs-read` - a menu must work with a controller or keyboard only (console, handhelds, TV remotes).
- [[Reference - ImageLabel scale types and sprites]] `docs-read` - showing icons, panel art, sprite sheets or pixel art in ImageLabel or ImageButton.
- [[Reference - Input detection and action binding for UI]] `docs-read` - UI must change with the device (hints, layout, touch buttons) or a key must open, close or drive a menu.
- [[Reference - ScreenGui properties and safe-area insets]] `docs-read` - creating any ScreenGui, or when UI sits under the notch or the Roblox top bar.
- [[Reference - Text labels fonts and rich text]] `docs-read` - setting up any TextLabel, TextButton or TextBox, measuring text, or showing text a player typed.
- [[Reference - UDim2 scale offset and responsive layout]] `docs-read` - deciding Position, Size and AnchorPoint for any element, or making one layout work from a 390 px tall phone to a TV.
- [[Reference - UI layout objects and constraints]] `docs-read` - arranging siblings in rows, grids, tables or pages, or clamping size and shape.
- [[Reference - UIStroke UIGradient UICorner details]] `docs-read` - styling panels, buttons and text with outlines, gradients and rounded corners. Extends UI styling classes - reference with exact defaults and limit
- [[Reference - ViewportFrame and 3D item previews]] `docs-read` - showing a 3D model inside 2D UI: item icons, pet previews, character portraits, a spinning reward.
- [[UI styling classes - reference]] `docs-read`

## Guides
- [[Guide - Mobile-first UI rules]] `docs-read` - laying out any HUD or menu. Design the phone layout first, then widen it for desktop and TV.

## Patterns (code)
- [[Pattern - Composition-first menu design]] `docs-read`
- [[Pattern - Currency abbreviation and income rate]] `docs-read` - a simulator shows large numbers (clip 13078 in Intake log - batch 5: money `$245T`, income `+460B/s`). Function below was run against a Lua 5.5 int
- [[Pattern - Themed shop template]] `docs-read`
- [[Pattern - UI controller architecture]] `docs-read` - a game has more than two screens. One bootstrap script owns all UI; screens are modules; data arrives in one store.
- [[Pattern - UI motion library]] `docs-read` - any panel opens, any button is pressed, any number changes. One module, one set of timings, one reduced-motion switch.

## Recipes
- [[Recipe - Egg hatch and reward reveal screen]] `docs-read` - presenting a random reward: egg hatch, crate, wheel spin, RNG roll.
- [[Recipe - Gradient role tags]] `docs-read`
- [[Recipe - HUD health currency cooldown and objectives]] `docs-read` - building the always-on gameplay overlay.
- [[Recipe - Inventory grid with recycled cells]] `docs-read` - an inventory, pet list or leaderboard can hold more than about 100 entries.
- [[Recipe - Loading screen and title menu]] `docs-read` - replacing the default Roblox loading screen and showing a title menu before play.
- [[Recipe - Settings menu with sliders and toggles]] `docs-read` - building the options screen: volume sliders, toggles, quality choice.
- [[Recipe - Shop screen and purchase flow]] `docs-read` - building a shop that sells soft-currency items, game passes and developer products.
- [[Recipe - Toasts notifications and modal dialogs]] `docs-read` - telling the player something happened (toast) or asking before something irreversible (dialog).

## Examples (with evidence)
- [[Example - Gamepad inventory]]
- [[Example - Star Shop UI]]

Back to [[Hubs Index]] and [[Home]].
