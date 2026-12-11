---
title: Guide - Synthesising sound effects from primitives
type: guide
region: audio
status: assumption
verified: 2026-12-11
sources: [Tools/audio_synth.py, Tools/audio_check.py]
tags: [audio, synthesis, numpy, guide, sfx, brain/audio]
---
# Guide - Synthesising sound effects from primitives

**Use when:** you need an original sound effect and will build it in numpy with `Tools/audio_synth.py` instead of using a recording.

## Key facts
The vault tool works at 48 kHz mono, float arrays in -1 to 1, written as 16-bit WAV. Its helpers are the whole vocabulary:

| Helper | What it is |
|---|---|
| `sine(f, n, ph)` | oscillator. `f` may be a number or an array of per-sample frequencies (phase is the running sum), so pitch sweeps and vibrato are just arrays |
| `noise(n, rng)` | white noise from the seeded generator |
| `lowpass(x, fc)`, `highpass`, `bandpass(x, lo, hi)` | one-pole filters, 6 dB per octave, fixed cutoff |
| `env(n, a, d, curve)` | attack `a` seconds linear, then exponential decay; level falls by e^-curve after `d` seconds (curve 5 is about -43 dB) |
| `norm(x, peak_db)` | scale to a peak |
| `fade(x, ms)` | linear fade at both ends, kills clicks |

A recipe is `fn(rng, p)` returning the array, registered as `RECIPES[name] = (fn, base_params, jitter)`. Jitter is a fraction per parameter; each variant re-rolls the parameters from the seed, and the parameters are written beside the WAV.

Building blocks and what they are for:
- Pitched body: a sine with a falling pitch, `f1 + (f0 - f1) * exp(-t * rate)`. Rate 20 to 30 per second with a 100 ms decay is a thump or kick; a rising exponent is a pop or blip.
- Transient: 2 to 30 ms of high-passed noise with a sub-millisecond attack. It gives the sound its position in time and its presence on small speakers.
- Noise body: band-passed noise with its own envelope. The band is the material: 300 to 1200 Hz dull and heavy, 1 to 4 kHz hard, above 5 kHz air, glass, sparkle.
- Envelope shapes: percussive (`env`), swell (`sin(pi * t) ** 2`), swell with a fast start (multiply by `min(t / 0.015, 1)`), sustain with attack and release ramps.
- Sweeps: a moving band-pass over noise is a whoosh. Fixed one-pole filters cannot move, so add a state-variable band-pass whose centre is an array (`svf_bp` in [[Recipe - Numeric synth recipes for ten effects]]).
- FM: `sin(carrier_phase + index * sin(modulator_phase))`. Non-integer ratios (1.4, 2.76) give bells and metal; a decaying index gives a bright strike that mellows.
- Additive harmonics: `sum(sin(k * phase) / k)` is a band-limited saw, the starting point for voices and roars. Shape it with two or three band-passes (formants).
- Roughness: multiply by `1 + depth * sin(2 * pi * 30..70 * t)` for growl; `tanh(gain * x)` for density and grit.
- Grains: sparse random impulses (`rng.random(n) < density`) through a band-pass make crackle, debris and tinkle.
- Layering: sum three parts with separate jobs (transient highs, body mids, weight lows), each with its own envelope, then normalise once.

## Steps
1. Write the sound as a sentence with times: "1 ms click, 120 ms thump falling from 150 to 50 Hz, 30 ms smack at 1 to 3 kHz".
2. One line per layer using the helpers. Keep every number a named parameter when it should vary between variants.
3. Sum, `norm` to a peak between -9 and -2 dBFS by category, `fade` 2 to 10 ms.
4. Register the recipe with a jitter table. Pitch jitter 0.1 to 0.3, band edges 0.2, levels 0.4. Add a random start phase to pure sine bodies or variants correlate too closely.
5. Render: `python3 Tools/audio_synth.py <recipe> <outdir> --seed 3 --variants 6`.
6. Check: `python3 Tools/audio_check.py <outdir> --group --json <outdir>/evidence.json`. It tests format, peak under -1 dBFS, DC offset, head silence under 20 ms, a sane level, and variant similarity under 0.9.
7. Listen. The checks cannot hear. Record `listened: false` until someone has.

Starting durations: UI 30 to 400 ms, footsteps 150 to 300 ms, impacts 200 to 400 ms, whooshes 250 to 500 ms, casts 0.6 to 1.2 s, explosions 1.5 to 3 s, roars 1 to 2 s.

## Pitfalls
- The one-pole filters are gentle. A "band-pass 800 to 3000" still leaks lows and highs; cascade two for a steeper slope.
- `lowpass` loops in Python: fine for a few seconds, slow for minute-long beds.
- `fade` at 3 ms shaves the peak of a 1 ms transient, so the file ends up a few dB under the `norm` target. That is harmless; do not chase it.
- A swell that starts from silence fails the head-silence check and feels late in game. Start at 30 percent level with a 15 ms ramp, or check with `AUDIO_HEAD_MS=400` when the swell is intended.
- Everything pure and digital sounds like a toy. Add a little noise to tonal layers and detune doubled partials by 0.5 to 1 percent.
- `tanh` changes the peak. Normalise before it to set the drive and again after it for the output level.
- Sub energy below 60 Hz eats headroom and is inaudible on phones ([[Reference - Loudness targets and mix levels]]).

## Verify in Studio
Nothing here involves Studio. The ten recipes in the companion note were rendered and passed `audio_check.py`; none has been listened to or imported.

Related: [[Recipe - Numeric synth recipes for ten effects]], [[Workflow - Audio synthesis]], [[Example - Audio sets]], [[Sound design checklist]]
