---
title: Planned notes
type: index
region: core
status: generated
verified: 2026-12-11
tags: [index, brain/core]
---
# Planned notes

Topics other notes mention as `(planned)` that are not written yet, most mentioned first. Write one with `/research`, then run `python3 Tools/links_fix.py` to turn its mentions into links.

| Planned note | Mentioned by |
|---|---|
| Reference - UI performance | 6 |
| Checklist - Anti-exploit sanity checks by system | 5 |
| Checklist - Map QA | 4 |
| Guide - Guiding the player without UI | 4 |
| Guide - UI accessibility and localisation | 4 |
| Guide - Workspace organisation and naming | 4 |
| Reference - Triangle and texture budgets by asset class | 4 |
| Checklist - Audio performance and accessibility | 3 |
| Checklist - Blender pre-export and Roblox post-import QA | 3 |
| Guide - Client server boundary basics | 3 |
| Guide - Debugging Luau in Studio | 3 |
| Guide - Map loading and swapping at runtime | 3 |
| Pattern - Animation controller module | 3 |
| Pattern - Soft shutdown and server updates | 3 |
| Reference - Core GUI control and PlayerGui replication | 3 |
| Technique - Attack telegraphs | 3 |
| Checklist - UI QA across devices | 2 |
| Checklist - VFX readability and budget review | 2 |
| Guide - Blender animation export to Roblox | 2 |
| Guide - Interactive map elements | 2 |
| Guide - Mesh LOD and render performance in Roblox | 2 |
| Guide - Parallel Luau with Actors | 2 |
| Pattern - Single-entry bootstrap architecture | 2 |
| Pattern - VFX replication and pooling | 2 |
| Reference - Animation performance and memory | 2 |
| Reference - Five UI style kits | 2 |
| Related: Reference - Core GUI control and PlayerGui replication | 2 |
| A conveyor is an anchored Part with `AssemblyLinearVelocity` set; the part stays still and pushes what rests on it (see Guide - Interactive map elements | 1 |
| An egg or crate shop needs an odds screen in the first build, not after launch (Guide - Genre template RNG collect and upgrade | 1 |
| Anti-exploit checks on money and teleports (Checklist - Anti-exploit sanity checks by system | 1 |
| Brightness above about 3 with bloom on turns coloured runes white. See Guide - Glow done right | 1 |
| Call `Ambient.set("snow", "low")` when entering a zone, `Ambient.set(nil)` indoors. Zone changes pair with Pattern - Day-night cycle and zone lighting transitions | 1 |
| Currency and upgrade maths: Pattern - Currency, upgrades and rebirth maths | 1 |
| Decide the three cameras once and keep them: front, side, three-quarter right, orthographic, same ortho scale, same image size, plain dark background. Use the script in Recipe - Headless three-view turnaround render | 1 |
| Dense baked keys cost memory; see Reference - Animation performance and memory | 1 |
| Enemy movement along a path (Reference - Pathfinding and NPC movement | 1 |
| Face animation cannot be imported from a file (see Reference - Facial animation and FaceControls | 1 |
| Fog made of particles disappears when the particle budget is hit on low devices. Use Reference - Atmosphere Sky and Clouds | 1 |
| Freeze status on a character: one Highlight with FillColor 150,215,255, FillTransparency 0.55, OutlineColor white, plus a looping mist emitter (Rate 4) on the root part. See Reference - Highlight | 1 |
| Guide - Colour tokens themes and rarity ladder | 1 |
| Guide - Luau style guide | 1 |
| Guide - Typography and number formatting | 1 |
| Guide - UX rules for Roblox players | 1 |
| HUD (currency, backpack capacity), shop with tabs, inventory grid, rebirth, settings, daily reward (Recipe - Shop screen anatomy | 1 |
| Hide the HUD and core GUI during the menu; restore them on Play. See Reference - Core GUI control and PlayerGui replication | 1 |
| Icon, at least 3 thumbnails, title and description ready (Guide - Discovery assets icon, thumbnails, title and description | 1 |
| Many overlapping lights cost more than the particles. See Reference - Light sources and mobile light budget | 1 |
| Mesh variant: when the ring edge must match a damage radius exactly or must wrap uneven ground, use a flat ring MeshPart and tween `Size` and `Transparency` as in Technique - Mesh-based VFX | 1 |
| Moving an anchored part by CFrame does not carry players standing on it (see Guide - Interactive map elements | 1 |
| No "what it is not" list: scope grows until nothing ships (Guide - Playtesting protocol, bug triage and scope control | 1 |
| Odds disclosure for paid rolls (Reference - Random item rules and policy checks | 1 |
| Pair with haptics through `GuiButton.HoverHapticEffect` and `PressHapticEffect` (Guide - Pairing sound with haptics and VFX | 1 |
| Pattern - Melee hitbox with server validation | 1 |
| Pets or followers: Pattern - Pets and followers | 1 |
| Pitfalls - Blender to Roblox import failures | 1 |
| Players often play muted. Nothing essential may exist only as sound (Checklist - Audio performance and accessibility | 1 |
| Publishing does not restart servers. Old servers keep the old version until restarted (Guide - Live operations | 1 |
| Recipe - Vertical design towers cliffs and hubs | 1 |
| Reference - Animation graphs and track parameters | 1 |
| Reference - Blender Python essentials for automation | 1 |
| Reference - EditableMesh and EditableImage | 1 |
| Reference - Facial animation and FaceControls | 1 |
| Reference - Humanoid essentials | 1 |
| Reference - Network ownership | 1 |
| Reference - Random item rules and policy checks | 1 |
| Reference - Script types and run contexts | 1 |
| Related: Checklist - Animation quality review | 1 |
| Related: Guide - Interactive map elements | 1 |
| Related: Guide - Typography and number formatting | 1 |
| Related: Pattern - Drag and drop and tooltips | 1 |
| Related: Pattern - Single-entry bootstrap architecture | 1 |
| Related: Pattern - Soft shutdown and server updates | 1 |
| Related: Reference - Humanoid essentials | 1 |
| Shot` waits one frame because an `Emit` in the same frame the emitter is created can produce nothing (recall, community reports). The pooled path in Pattern - VFX replication and pooling | 1 |
| Size variants of the roar: see Recipe - Creature voice pack | 1 |
| Sound is triggered on that frame, never later; see Guide - Pairing sound with haptics and VFX | 1 |
| Technique - Mesh-based VFX | 1 |
| Technique - Tween vs animation vs physics | 1 |
| TextScaled = true` is emitted with no `UITextSizeConstraint`; add min and max from the type scale in Guide - Typography and number formatting | 1 |
| The core is Neon: with bloom on, a white core blows out. Use a saturated colour. See Guide - Glow done right | 1 |
| The variations sit at Movement priority here only because this script has no walk track; in a full controller keep the walk and run at Movement and stop the variations as soon as locomotion weight rises (see Pattern - Animation controller module | 1 |
| Toy test**: with rewards switched off, is the verb fun for 30 seconds? If not, fix feel first (Guide - Combat and game feel design | 1 |
| Unrun. Import, apply Neon to `Glow`, and compare front, side and three-quarter screenshots against the reference at thumbnail size (Recipe - Headless three-view turnaround render | 1 |
| Updating `Text` every frame re-shapes glyphs; see Reference - UI performance | 1 |
| Updating every label every frame defeats the ScreenGui cache. Update on events; throttle timers to 10 Hz. See Reference - UI performance | 1 |
| Use `os.time()` on the server for streaks; never trust client time (see Pattern - Currency, upgrades and rebirth maths | 1 |
| Use soft shutdown so players are not kicked mid-save: Pattern - Soft shutdown and server updates | 1 |

Back to [[Hubs Index]] and [[Home]].
