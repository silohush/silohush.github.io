---
name: research
description: Investigate and test a Roblox, Luau, Blender or production capability, producing a sourced decision, a runnable reproduction and a workflow update once verified. Use for unfamiliar techniques, uncertain limits, tool behavior or style questions.
argument-hint: "<topic>"
---
# /research <topic>

Topic: $ARGUMENTS

1. **Define the decision.** Target tool, installed version (from `Knowledge/Tool Compatibility.md`), target platform, and what must be proven. Write it in `Knowledge/Research Log.md` as a new row.
2. **Primary sources first.** Roblox Creator Hub and Luau docs for engine behavior, Blender manual for authoring and export, authoritative docs elsewhere. Then postmortems, creator breakdowns, talks, readable open-source code. If a host refuses fetches, record the refusal in `Knowledge/Sources.md` and use another route; never fill the gap from memory without labeling it `(recall)`.
3. **Compare approaches** by visual quality, editability, stability, runtime cost, automation potential and fit. Record tradeoffs and when each works.
4. **Reproduce** the chosen technique in a small project under `Projects/`. Run the actual check: render, import, playtest, audio export, or the Python and Lua checks in `Tools/`. Record versions, commands, settings, artifacts, observed behavior and failing conditions.
5. **Distill** a short procedure, a working example in `Examples/`, and a script or check in `Tools/` when appropriate. Tag each claim `docs-read`, `observed` or `assumption`, with the date.
6. **Transfer test.** Run it on a materially different example before marking it verified. Update the workflow note and the status in `Knowledge/Capability Index.md`.
7. If limits or behavior changed from what a note says, update the note and rerun its check.

For style research: extract from images shape language, proportions, silhouette, material treatment, palette, value grouping, texture density, lighting; from video timing, posing, camera, effect layers, transitions at timestamps; from sound envelope, layers, pitch movement, placement, mix. Use `Styles/Style Profile Template.md`.
