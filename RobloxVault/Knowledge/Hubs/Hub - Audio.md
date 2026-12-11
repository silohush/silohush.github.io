---
title: Hub - Audio
type: hub
region: audio
status: generated
verified: 2026-12-11
tags: [hub, audio, brain/audio]
---
# Hub - Audio

Sound instances, mixing, music systems, synthesis recipes. **24 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `audio-build`.
- Tools: `Tools/audio_synth.py`, `Tools/audio_check.py` ([[Workflow - Audio synthesis]]).
- Search: `python3 Tools/find.py "<words>" --hub audio`

## Workflows (tools that run)
- [[Workflow - Audio synthesis]]

## References
- [[Reference - Audio assets and preloading]] `docs-read` - you prepare files for upload, plan how many uploads a sound set needs, share audio between experiences, or preload sounds on the client.
- [[Reference - Loudness targets and mix levels]] `assumption` - you set file levels before upload and `Volume` values in the game so music, effects, UI, ambience and voice sit together without clipping.
- [[Reference - Modular Audio API]] `docs-read` - you play sound with `AudioPlayer`, `AudioEmitter`, `AudioListener` and `Wire` instead of `Sound`.
- [[Reference - Sound instance]] `docs-read` - you create, place or script a classic `Sound` and need the exact property, event and parenting rules.
- [[Reference - SoundGroup and classic SoundEffects]] `docs-read` - you build the mix tree for classic `Sound`s or add reverb, EQ, echo or a compressor to a sound or a whole category.
- [[Reference - SoundService]] `docs-read` - you set global audio behaviour: who hears a client-played sound, where the listener is, reverb, Doppler, and the defaults for the Audio API.
- [[Reference - Voice chat essentials]] `docs-read` - a design involves player voice: proximity chat, team channels, voice-reactive UI, or deciding whether a feature may depend on voice at all.

## Guides
- [[Guide - Authoring seamless loops]] `docs-read` - you make a looping ambience, engine, fire or music file and it must repeat without a click, gap or level bump.
- [[Guide - Sound versus the Audio API]] `docs-read` - you start a project's audio layer or move an existing `Sound` setup to `AudioPlayer` and wires.
- [[Guide - Synthesising sound effects from primitives]] `assumption` - you need an original sound effect and will build it in numpy with `Tools/audio_synth.py` instead of using a recording.

## Patterns (code)
- [[Pattern - Footsteps by floor material]] `docs-read` - characters should make surface-specific step sounds, for the local player and for other characters, without server cost.
- [[Pattern - Music system]] `docs-read` - the game needs background music with a shuffled playlist, zone tracks, crossfades, ducking under stingers and a mute setting that persists.
- [[Pattern - Sound manager module]] `docs-read` - a game plays more than a handful of one-shot sounds and needs one place for pooling, categories, variation and voice limits.

## Recipes
- [[Recipe - Ambience beds and zones]] `docs-read` - a map needs background atmosphere that changes by area, plus point sources such as waterfalls and fires, and wind that grows with height.
- [[Recipe - Combat sound layering]] `assumption` - a melee or ranged hit should feel heavy: you need the layers, their timing against the animation's hit marker, and how damage changes pitch and lev
- [[Recipe - Numeric synth recipes for ten effects]] `assumption` - you need one of these effects now and want numbers that already render: sword whoosh, punch impact, magic cast, ice shatter, fire burst, coin picku
- [[Recipe - UI sound set]] `docs-read` - you design or synthesise the interface sounds of a game and wire them to buttons.

## Techniques
- [[Technique - 3D audio roll-off and occlusion]] `docs-read` - you set how far each kind of sound carries, how it fades, whether walls muffle it, and whether moving sources shift in pitch.
- [[Technique - Adaptive music layers]] `docs-read` - music should react to gameplay intensity (explore, danger, combat) by adding and removing stems of one piece without restarting it.
- [[Technique - Ducking and sidechain]] `docs-read` - important audio (dialogue, stingers, the player's weapons) must stay clear over music or ambience without cutting the background off.
- [[Technique - Sound variation without more assets]] `docs-read` - a sound repeats often (steps, hits, shots, pickups) and you must avoid the machine-gun effect without uploading more files.

## Checklists
- [[Sound design checklist]] `assumption`

## Examples (with evidence)
- [[Example - Audio sets]]

Back to [[Hubs Index]] and [[Home]].
