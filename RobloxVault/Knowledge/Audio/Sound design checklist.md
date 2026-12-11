---
title: Sound design checklist
type: checklist
region: audio
status: assumption
verified: 2026-12-11
tags: [audio, sfx, mix, brain/temporal]
---
# Sound design checklist

Items marked (assumption) come from general audio practice and were not measured in Roblox. Verify in context.

## Per sound
- Envelope has a clear attack, body and tail. Footsteps and clicks: attack under 5 ms. Impacts: a transient layer plus a low body layer.
- Layers have separate jobs: transient (highs), body (mids), weight (lows). Each layer is a separate source so variants can re-roll one layer only.
- 4 to 6 variants for anything heard more than a few times a minute (assumption). Vary pitch by up to about 15 percent.
- Peak under -1 dBFS and no clipping (`Tools/audio_check.py` enforces). One-shots sit around -30 dB RMS before the mix (assumption).
- Loops: first and last sample match, equal level at both ends, no audible click. The crossfade method is in `Tools/audio_synth.py` (`wind_loop`).

## In the game
- Put sounds in `SoundGroup`s (UI, SFX, Ambience, Music) so the player can set levels. See [[Workflow - Audio synthesis]].
- 3D sounds: set `RollOffMode` and the min and max distance by gameplay camera range, then test from the real camera distance.
- Sync: trigger from animation markers, not timers ([[AnimationTrack and Animator - reference]]).

## Not verifiable without playback
Whether it sounds good, whether the mix is right, whether it fatigues. Record `listened: false` until a person or playback tool did it.
