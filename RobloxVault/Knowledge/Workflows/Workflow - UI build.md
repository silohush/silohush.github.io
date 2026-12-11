---
title: Workflow - UI build
type: workflow
region: ui
status: implemented, Luau unverified
verified: 2026-12-11
tags: [workflow, ui, brain/occipital]
---
# Workflow - UI build

**Status:** implemented, Luau unverified

## Produces
From one spec: a Luau script that builds the ScreenGui (UICorner, UIStroke, UIGradient, UIAspectRatioConstraint), styled PNG mocks per viewport, and the [[Workflow - UI spec check]] report.

## Run
```
python3 Examples/UI/star_shop/make_spec.py
python3 Tools/ui_build.py Examples/UI/star_shop/spec.json <outdir>
```

## Validation
RAN: safe area, touch size, overlap, contrast, gamepad focus on four viewports; mocks inspected. First build failed: 28 to 31 px price buttons on phone and a tag at contrast 4.02. Fixed by making cards the targets and darkening the tag.
DID NOT RUN: Studio render, fonts, real input.

## Import
Run the `.luau` in the command bar to preview under StarterGui, or as a LocalScript. Wire buttons to your purchase flow ([[Secure remotes checklist]]).

## Example
`Examples/UI/star_shop/` with `out/mock_desktop.png`.

Style: [[Style - Cartoon simulator shop UI]]. Index: [[Capability Index]].
