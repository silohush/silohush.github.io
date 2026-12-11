---
title: Example - Audio sets
type: example
region: audio
status: checked off-engine
verified: 2026-12-11
tags: [brain/temporal]
---
# Example - Audio sets

Produced by [[Workflow - Audio synthesis]].

| Folder | Content | Evidence |
|---|---|---|
| `Examples/Audio/footsteps/` | 6 stone footstep variants, seed 3 | `evidence.json`: all pass, max onset correlation 0.885 (distinct, but close to the 0.9 limit) |
| `Examples/Audio/ui/` | 3 clicks and a confirm chime | all pass, correlation 0.553 |
| `Examples/Audio/impacts/` | 3 heavy impacts, seed 5 | all pass, correlation 0.165. A first run with pitch-only variation scored 0.912 and failed: variation was widened |
| `Examples/Audio/abilities/` | 2 whooshes | all pass with `AUDIO_HEAD_MS=400` (they swell in on purpose) |
| `Examples/Audio/ambience/` | 8 s wind loop | loop seam and edge level pass |

Not done: listening, Studio playback, mix. Every evidence file says `listened: false`.
