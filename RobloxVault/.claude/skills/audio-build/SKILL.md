---
name: audio-build
description: Synthesize, layer, mix and verify game audio (UI, Foley, impacts, ambience, loops). Use when a brief needs sound.
argument-hint: ""
---
# audio-build
Read `Knowledge/Audio/Sound design checklist.md` and `Knowledge/Workflows/Workflow - Audio synthesis.md`.
- `Tools/audio_synth.py` recipes with seeds; add recipes by copying a function and a `RECIPES` row.
- `Tools/audio_check.py` for format, clipping, loudness, loop seam, variant similarity. Report `listened: false` unless a human or playback tool reviewed it.
- Deliver WAV plus params, and integration settings (SoundGroup, RollOff, variants, animation-marker triggers).
- Knowledge first: open `Knowledge/Hubs/Hub - Audio.md`, or run `python3 Tools/find.py "<words from the brief>" --hub audio`, and read the best matches (their Key facts and Pitfalls) before producing anything.
