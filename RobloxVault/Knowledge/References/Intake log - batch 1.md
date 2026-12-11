---
region: references
evidence: docs-read
title: Reference intake log - batch 1
type: index
domain: tools
tags: [references, intake, animation, ui, map, vfx, brain/temporal]
difficulty: beginner
roblox_verified: 2026-12
sources: [user-supplied screenshots and clips, 2026-12-11]
related: [[00 VFX Index]]
---

# Reference intake log - batch 1

Observed from frames and screenshots. Descriptions only; no values were readable unless stated. Each entry names the technique to turn into a recipe.

## Animation (7 clips, 2 stills)
| File | What it shows | Recipe to write |
|---|---|---|
| Still 13096 | Animation review viewer. Title `ToS_SP_Thrust + ToS_SP_ThrustVic (paired, victim = grey dummy)`, length 1.90 s, hit marker at 1.417 s, spear grip taken from the clip, side orthographic view, "gameplay 3/4" camera label | Paired attacker/victim animations with a hit marker; a review harness that previews both rigs |
| Still 13097 | `Soul_BerserkRush`, 5.17 s, weapon track True, "stretch to 0.62s: speed 8.34" | Retiming a long clip to a short gameplay length via AnimationTrack speed (5.17 / 0.62 = 8.34) |
| Clip 13105 | Blender and a block rig with face labels (FRONT, BACK, R, L, U, D) in a two-character grapple/throw/knockdown | Block-labelled Blender rig for checking orientation; two-body interaction animation |
| Clip 13106 | Blender timeline with the same labelled rig, a character grab and a fall | Same pipeline, working view |
| Clip 13107 | Blender 5.3, rig controls MasterControl, RightArm_FX, LeftArm_FX, RightLeg_FX, LeftLeg_FX, Head; walk cycle with phase markers (Right forward, Left passing, Left forward, Right passing, Loop boundary), dope sheet, a "Roblox rig" panel | Walk-cycle construction on a Roblox rig in Blender with marked phases and a loop boundary |
| Clip 13108 | Rig turntable of a walk pose | Pose check |
| Clip 13109 | Side by side "your video" vs "in Roblox Studio" for an Attack punch | Video-to-Roblox animation conversion with a visual diff |
| Clip 13110 | Side by side REFERENCE vs BLENDERCOPY running/dive animation with a swirling slash VFX at the impact frame | Reference-video-to-Blender copy, plus slash VFX timed to a frame |
| Clip 13111 | Same running/dive pose, extreme poses | Keyframe pose quality check |
| Clip 13113 | REFERENCE VIDEO vs MY ANIMATION, with frame numbers (e.g. frame 075, 043, 071, 106, 128, 156), a tumble and a landing | Frame-matched copy of a reference with a comparison overlay |

## UI
| Source | What it shows | Recipe to write |
|---|---|---|
| Still 13091 | Simulator HUD: top buttons (Boosters, Plot, Sell), toasts (Night falls in 30 seconds; You need to be taller to enter this zone!; Welcome back! You earned $12K while away), Spin wheel with label, Free Gift, left stack Shop (NEW!), Rebirth, Index (!), a gift button, a "Slow Mode" bar, stat column (Height 5 ft 6 in, 312 speed, $1.25M, $43.2K/h offline, +10% Friends), corner timer | Chunky cartoon HUD, notification toasts in three colours, stat column |
| Stills 13090 and 13089 | Event shop in two themes (Radioactive, Yin Yang): identical layout (header with icon and title, three info pills, big featured item with OWNED stamp, three bullet perks, UNLOCKED, EQUIP, footer tip, "SCROLL FOR MORE" tag, corner stickers) | One shop template with a theme token set (palette, header art, border pattern, sticker art) |
| Still 13088 | Baddie Shop: rainbow header, BEST VALUE ribbon, Mega Lucky x5 and Lucky x2 pass cards, combo line (x10 LUCK), right tab rail (Featured, Mystery, Passes) | Pass card, ribbon, tab rail |
| Clip 13086 | Dark purple battle pass: Premium Pass banner, level bar 3/99, reward grid with locked tiles, currency pill (1,361 to 1,707) | Battle pass panel |
| Clip 13087 | Units inventory: rarity rows (red, purple, gold) of slots with check marks, search, Filter dropdown, detail card, Equip Best / Unequip All / Team / Summon buttons | Inventory grid with rarity rows and detail card |
| Clip 13092 | Chat/role tags [OWNER] [CO-OWNER] [MODERATOR] [SUPPORTER] [VIP] with a metallic gradient and a light sweep | Gradient role tags: TextLabel with UIGradient and UIStroke, animated sweep |
| Clip 13093 | Pixel-art blood-potion HUD: heart goblet linked by a bead chain to a belt of 9 numbered potion slots; fills and slot highlights animate | Pixel-art slot bar with fill animation |

## Map
| Source | What it shows | Recipe to write |
|---|---|---|
| Stills 13095 and 13094 | Studio with the Jotunheim ice map: long straight runway with checkered floor and a glowing cyan centre line, tiered icy cliffs with icicles, low-poly crystals with cyan runes, snowy pines, braziers, wooden watchtowers. Studio status bar shows `MCP · 3` | Ice biome kit; runway layout; rune glow props |

## Notes
- Studio shows an MCP connection, so Claude can build and inspect live in Studio.
- Many clips are comparisons of reference against result. That is the verification loop to copy: reference frame next to result frame at the same time index.
