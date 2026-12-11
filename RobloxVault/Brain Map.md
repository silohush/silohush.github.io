---
title: Brain Map
type: map
region: core
status: living
tags: [brain/stem]
---
# Brain Map

The vault drawn as a brain. Regions follow function:

| Lobe | Colors | Holds |
|---|---|---|
| Frontal (planning) | violet | gameplay, process, the make loop |
| Parietal (space) | indigo | 3D, world building |
| Occipital (vision) | cyan | UI, VFX, styles |
| Temporal (hearing and memory) | magenta | audio, references, lessons |
| Cerebellum (timing) | orange-red | animation |
| Brainstem (core) | white | Home, tools, benchmarks, projects |

Two views:
1. **Canvas** (exact silhouette): open `Brain Map.canvas`. Notes are placed inside the outline by `Tools/brain.py`; rerun it after adding notes.
2. **Graph view** (organic): configured by `.obsidian/graph.json` and the `brain` CSS snippet. Obsidian's graph is force-directed, so its outline is not pinned to a brain shape; the colors, density and glow follow the regions.

Preview image: `Brain Preview.png`. Rebuild everything: `python3 Tools/brain.py`.

![[Brain Map.canvas]]
