---
title: Workflow - UI spec check
type: workflow
region: ui
status: implemented on wireframes
verified: 2026-12-11
tags: [workflow, ui, brain/occipital]
---
# Workflow - UI spec check

**Status:** implemented on wireframes

## Produces
Per-viewport wireframe PNGs and a JSON report on safe area, touch size, overlap, contrast, text fit at +30 percent, and gamepad focus reach.

## Needs
Python 3, Pillow.

## Run
```
python3 Examples/UI/gamepad_inventory/make_spec.py
python3 Tools/ui_check.py Examples/UI/gamepad_inventory/spec.json <outdir>
```

## Expected inputs
A spec JSON: tokens, viewports (size, safe area, touch or gamepad), elements (Scale and Offset position and size, anchor, text, colors, interactive, focusable), focus graph.

## Accepted defaults
Contrast 4.5 for text under 24 px, 3.0 for large text. Touch minimum 44 px (assumption, not a Roblox number).

## Editable output
The spec is the editable source. Luau generation from the spec is a gap.

## Import or install into the target tool
Build the real ScreenGui from the spec in Studio with UIAspectRatioConstraint, UIListLayout or UIGridLayout. See [[UI styling classes - reference]] and [[Pattern - Themed shop template]].

## Validation steps (what actually ran, and what did not)
RAN: all checks listed above on wireframes. A deliberately low-contrast token and three broken focus links were caught, then fixed in the good spec.
DID NOT RUN: Studio render, real font metrics, UIStroke, gradients, device emulation, input tests.

## Known-good example
`Examples/UI/gamepad_inventory/` (spec.json passes, spec_bad.json fails on purpose).

## Recovery
Contrast fail: change the token, not the element. Focus unreachable: add the missing edge in the `focus` map. Touch target small: raise offset size or use scale.

## Related
[[Pattern - Composition-first menu design]], [[Capability Index]]
