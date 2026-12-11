---
title: Workflow - Audio synthesis
type: workflow
region: audio
status: implemented, checks run, not listened, not imported
verified: 2026-12-11
tags: [workflow, audio, brain/temporal]
---
# Workflow - Audio synthesis

**Status:** implemented, checks run, not listened, not imported

## Produces
Mono 48 kHz 16-bit WAVs with a params.json each: UI click and confirm, stone footsteps (N variants), heavy impact, seamless wind loop, magic whoosh.

## Needs
Python 3, numpy, ffmpeg (for LUFS). No recordings, no network.

## Run
```
python3 Tools/audio_synth.py <recipe> <outdir> --seed 3 --variants 6
python3 Tools/audio_check.py <outdir> --group --json <outdir>/evidence.json
python3 Tools/audio_check.py <loop.wav> --loop
```

## Expected inputs
A recipe name, seed, variant count. Optional per-recipe parameters in `RECIPES` inside the script.

## Accepted defaults
seed 1, one variant, peak about -3 to -9 dBFS, 3 ms fades on one-shots.

## Editable output
`Tools/audio_synth.py` is the source. Output `.params.json` reproduces any file exactly (same numpy version).

## Import or install into the target tool
Upload the WAVs through the Creator Hub (Audio) and use a `Sound` per variant inside a `SoundGroup`. Pick variants at random and vary `PlaybackSpeed` a little. Upload moderation and licensing are owner actions: nothing is uploaded by these tools.

## Validation steps (what actually ran, and what did not)
RAN: format, peak and clipping, DC offset, head silence, integrated LUFS (ffmpeg ebur128) for clips of 1 s or longer, one-shot RMS band, loop seam jump and edge level, variant similarity (max onset correlation under 0.9).
DID NOT RUN: listening in context, Studio playback, spatialization, mix against surrounding sounds. `listened: false` is written into every evidence file.

## Known-good example
`Examples/Audio/` (footsteps, ui, impacts, abilities, ambience), each with `evidence.json`.

## Recovery
Clipping: lower `peak_db` in the recipe or `norm`. Loop click: raise the crossfade length in `wind_loop`. Variants too similar: widen the jitter table for that recipe. A whoosh that begins on a swell needs `AUDIO_HEAD_MS=400` when checking.

## Related
[[Workflow - Vault operations]], [[Sound design checklist]], [[Capability Index]]
