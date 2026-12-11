---
title: Recipe - Numeric synth recipes for ten effects
type: recipe
region: audio
status: assumption
verified: 2026-12-11
sources: [Tools/audio_synth.py, Tools/audio_check.py]
tags: [audio, synthesis, numpy, recipe, sfx, brain/audio]
---
# Recipe - Numeric synth recipes for ten effects

**Use when:** you need one of these effects now and want numbers that already render: sword whoosh, punch impact, magic cast, ice shatter, fire burst, coin pickup, UI pop, explosion, footstep, creature roar.

## Key facts
- The code below is written against the helpers of `Tools/audio_synth.py` (`SR`, `env`, `noise`, `lowpass`, `highpass`, `bandpass`, `sine`, `norm`, `fade`) and uses the same `RECIPES[name] = (fn, base, jitter)` shape, so it can be pasted into the tool. It adds two helpers: `svf_bp` (band-pass with a moving centre) and `place` (mix a layer in at a time offset).
- What ran on 2026-12-11: four variants of each recipe were rendered (numpy 2.5.3, seeds 3000 to 3003) and all 40 files passed `Tools/audio_check.py` (format, peak, DC, head silence, level). Variant similarity was under 0.9 for nine sets; `ui_pop` is 0.96 by design, since a UI sound should not vary.
- What did not run: nobody has listened to them, and nothing was uploaded or played in Roblox. Treat every number as a starting value.

## Values
| Recipe | Length | Layers (frequency, envelope) | Peak |
|---|---|---|---|
| `sword_whoosh` | 0.35 s | noise through a band-pass sweeping 500 to 3200 to 500 Hz (q 0.6), swell peaking at 40 %; hiss above 5 kHz at 0.15 | -6 dB |
| `punch_impact` | 0.25 s | sine 150 falling to 50 Hz (rate 25/s), 1 ms attack, 120 ms decay; smack 800 to 3000 Hz noise, 30 ms, gain 0.7; click above 4 kHz, 6 ms, gain 0.4 | -3 dB |
| `magic_cast` | 0.9 s | FM bell: carrier 660 rising to 990 Hz, modulator ratio 1.4, index 3.5 falling to 0.5; shimmer above 5 kHz with 18 Hz tremolo; three pings 1760, 2217, 2637 Hz at 0.55, 0.63, 0.71 s, 80 ms decay | -6 dB |
| `ice_shatter` | 0.7 s | crack: noise above 3 kHz, 25 ms; 12 shards: sines 2.5 to 9 kHz, onsets 0 to 250 ms, decays 40 to 120 ms; tinkle: sparse grains 4 to 9 kHz, 350 ms decay | -4 dB |
| `fire_burst` | 0.8 s | body: noise under 900 Hz, 20 ms attack, 350 ms decay; rumble under 150 Hz; crackle: sparse grains 2 to 6 kHz | -5 dB |
| `coin_pickup` | 0.35 s | B5 987.77 Hz for 70 ms, then E6 (x 4/3) with 160 ms decay; harmonics 2 and 3 at 0.3 and 0.12 | -8 dB |
| `ui_pop` | 0.08 s | sine rising 350 to about 1470 Hz (exp rate 18/s), 1 ms attack, 40 ms decay | -9 dB |
| `explosion` | 1.8 s | sub 60 falling to 30 Hz, 800 ms; body noise under 800 Hz, 600 ms; crack above 2 kHz, 30 ms; tail under 200 Hz, 1.2 s; tanh drive 2 | -2 dB |
| `footstep_dirt` | 0.22 s | thud 110 falling to 60 Hz, 60 ms; two grit bursts 600 to 3500 Hz at 0 and 55 ms (heel, toe), 45 ms decay, second at 0.6 | -6 dB |
| `creature_roar` | 1.4 s | 12-harmonic saw at 90 Hz, pitch up 15 % then down 30 %, 6 Hz vibrato 6 %; 38 Hz roughness at 0.5; formants 450, 1100, 2600 Hz; breath noise 0.2; 80 ms attack, 400 ms release; tanh drive 1.8 | -3 dB |

## Code
Python, to append to `Tools/audio_synth.py` (merge the `RECIPES` entries into the existing dict).
```python
def svf_bp(x, fc, q=0.5):
    """State-variable band-pass; fc may be an array in Hz. Keep fc under 8000."""
    fc = np.broadcast_to(fc, x.shape); f = 2 * np.sin(np.pi * fc / SR)
    lo = bp = 0.0; y = np.empty_like(x)
    for i in range(len(x)):
        lo += f[i] * bp; hi = x[i] - lo - q * bp; bp += f[i] * hi; y[i] = bp
    return y

def place(out, sig, t0):
    o = int(SR * t0); k = min(len(sig), len(out) - o)
    if k > 0: out[o:o + k] += sig[:k]

def sword_whoosh(rng, p):
    n = int(SR * 0.35); t = np.arange(n) / n
    fc = p["f_lo"] + (p["f_hi"] - p["f_lo"]) * np.sin(np.pi * t) ** 2
    air = svf_bp(noise(n, rng), fc, 0.6)
    shape = np.sin(np.pi * t ** 0.7) ** 2
    hiss = highpass(noise(n, rng), 5000) * shape * 0.15
    return fade(norm(air * shape + hiss, -6), 5)

def punch_impact(rng, p):
    n = int(SR * 0.25); tt = np.arange(n) / SR
    thump = sine(50 + (p["pitch"] - 50) * np.exp(-tt * 25), n, rng.uniform(0, 1.5)) * env(n, 0.001, 0.12, 5)
    smack = bandpass(noise(n, rng), 800, 3000) * env(n, 0.0005, 0.03, 5) * p["smack"]
    click = highpass(noise(n, rng), 4000) * env(n, 0.0003, 0.006, 5) * 0.4
    return fade(norm(thump + smack + click, -3))

def magic_cast(rng, p):
    n = int(SR * 0.9); t = np.arange(n) / n; tt = np.arange(n) / SR
    fcar = p["pitch"] * (1 + 0.5 * t)
    index = 3.0 * np.exp(-tt * 2.5) + 0.5
    mod = np.sin(2 * np.pi * np.cumsum(fcar * 1.4) / SR)
    swell = np.minimum(tt / 0.015, 1) * (0.3 + 0.7 * np.sin(np.pi * t) ** 2) * np.minimum((1 - t) / 0.25, 1)
    bell = np.sin(2 * np.pi * np.cumsum(fcar) / SR + index * mod) * swell
    shimmer = highpass(noise(n, rng), 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * tt)) * swell * 0.25
    out = bell * 0.7 + shimmer
    for f, t0 in ((1760, 0.55), (2217, 0.63), (2637, 0.71)):
        k = int(SR * 0.15); place(out, sine(f * p["pitch"] / 660, k) * env(k, 0.002, 0.08, 5) * 0.35, t0)
    return fade(norm(out, -6), 8)

def ice_shatter(rng, p):
    n = int(SR * 0.7); out = np.zeros(n)
    place(out, highpass(noise(n, rng), 3000) * env(n, 0.0005, 0.025, 5), 0.0)
    for i in range(int(p["shards"])):
        k = int(SR * 0.2); f = rng.uniform(2500, 9000); d = rng.uniform(0.04, 0.12)
        place(out, sine(f, k) * env(k, 0.001, d, 5) * rng.uniform(0.15, 0.4), rng.uniform(0.0, 0.25))
    grains = (rng.random(n) < 0.004) * rng.uniform(-1, 1, n)
    tail = highpass(lowpass(grains, 9000), 4000) * env(n, 0.01, 0.35, 4) * 3.0
    return fade(norm(out + tail, -4))

def fire_burst(rng, p):
    n = int(SR * 0.8); tt = np.arange(n) / SR
    body = lowpass(noise(n, rng), p["tone"]) * env(n, 0.02, 0.35, 4)
    rumble = lowpass(noise(n, rng), 150) * env(n, 0.03, 0.5, 4) * 2.0
    pops = (rng.random(n) < 0.002) * rng.uniform(-1, 1, n)
    crackle = highpass(lowpass(pops, 6000), 2000) * np.exp(-tt * 3) * 1.5
    return fade(norm(body + rumble + crackle, -5), 6)

def coin_pickup(rng, p):
    n = int(SR * 0.35); out = np.zeros(n); f = p["pitch"]
    for freq, t0, dur, d in ((f, 0.0, 0.07, 0.05), (f * 4 / 3, 0.07, 0.28, 0.16)):
        k = int(SR * dur); s = (sine(freq, k) + 0.3 * sine(freq * 2, k) + 0.12 * sine(freq * 3, k)) * env(k, 0.002, d, 5)
        place(out, s, t0)
    return fade(norm(out, -8))

def ui_pop(rng, p):
    n = int(SR * 0.08); tt = np.arange(n) / SR
    return fade(norm(sine(p["pitch"] * np.exp(tt * 18), n) * env(n, 0.001, 0.04, 5), -9), 2)

def explosion(rng, p):
    n = int(SR * 1.8); tt = np.arange(n) / SR
    sub = sine(30 + (p["pitch"] - 30) * np.exp(-tt * 4), n) * env(n, 0.002, 0.8, 5)
    body = lowpass(noise(n, rng), 800) * env(n, 0.003, 0.6, 5) * 1.5
    crack = highpass(noise(n, rng), 2000) * env(n, 0.0005, 0.03, 5) * 0.8
    tail = lowpass(noise(n, rng), 200) * env(n, 0.05, 1.2, 4) * 2.0
    return fade(norm(np.tanh(2.0 * norm(sub + body + crack + tail, 0)), -2), 10)

def footstep_dirt(rng, p):
    n = int(SR * 0.22); tt = np.arange(n) / SR; out = np.zeros(n)
    out += sine(60 + (p["pitch"] - 60) * np.exp(-tt * 30), n) * env(n, 0.002, 0.06, 5) * 0.8
    for t0, g in ((0.0, 1.0), (0.055, 0.6)):
        k = int(SR * 0.12); place(out, bandpass(noise(k, rng), p["grit_lo"], p["grit_hi"]) * env(k, 0.002, 0.045, 5) * g, t0)
    return fade(norm(out, p["peak_db"]))

def creature_roar(rng, p):
    n = int(SR * 1.4); t = np.arange(n) / n; tt = np.arange(n) / SR
    contour = 1 + 0.15 * np.sin(np.pi * np.minimum(t / 0.3, 1.0)) - 0.3 * np.clip((t - 0.3) / 0.7, 0, 1)
    f0 = p["pitch"] * contour * (1 + 0.06 * np.sin(2 * np.pi * 6 * tt))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = sum(np.sin(k * ph) / k for k in range(1, 13))
    src *= 1 + 0.5 * np.sin(2 * np.pi * p["rough"] * tt)
    voc = sum(g * svf_bp(src, fc, 0.25) for fc, g in ((450, 1.0), (1100, 0.6), (2600, 0.3)))
    breath = bandpass(noise(n, rng), 800, 4000) * 0.2
    a = np.minimum(tt / 0.08, 1.0) * np.minimum((tt[-1] - tt) / 0.4, 1.0)
    return fade(norm(np.tanh(1.8 * norm((voc + breath) * a, 0)), -3), 10)

RECIPES.update({
    "sword_whoosh": (sword_whoosh, {"f_lo": 500, "f_hi": 3200}, {"f_lo": 0.15, "f_hi": 0.15}),
    "punch_impact": (punch_impact, {"pitch": 150, "smack": 0.7}, {"pitch": 0.3, "smack": 0.4}),
    "magic_cast": (magic_cast, {"pitch": 660}, {"pitch": 0.08}),
    "ice_shatter": (ice_shatter, {"shards": 12}, {}),
    "fire_burst": (fire_burst, {"tone": 900}, {"tone": 0.2}),
    "coin_pickup": (coin_pickup, {"pitch": 987.77}, {"pitch": 0.03}),
    "ui_pop": (ui_pop, {"pitch": 350}, {"pitch": 0.1}),
    "explosion": (explosion, {"pitch": 60}, {"pitch": 0.2}),
    "footstep_dirt": (footstep_dirt, {"pitch": 110, "grit_lo": 600, "grit_hi": 3500, "peak_db": -6},
                      {"pitch": 0.15, "grit_lo": 0.2, "grit_hi": 0.2, "peak_db": 0.0}),
    "creature_roar": (creature_roar, {"pitch": 90, "rough": 38}, {"pitch": 0.12, "rough": 0.2}),
})
```

## Pitfalls
- `RECIPES.update(...)` must come after the tool's own `RECIPES = {...}` and before `main()` runs.
- Measured peaks sit below the `norm` target on the percussive recipes (punch about -7.7 dBFS, footstep about -9.3) because the 3 ms fade trims the 1 ms transient. Raise the target, not the fade length.
- `punch_impact` needs the random start phase on the thump; without it the variants correlated at 0.94 and failed the similarity check.
- `magic_cast` starts at 30 percent level on purpose so the head-silence check passes and the cast does not feel late.
- `fire_burst` is quiet in RMS (about -26 dB) because sparse crackle sets the peak. Lower the crackle gain before raising the whole file.
- Surface variants of the footstep: stone is the tool's `footstep_stone`; for wood narrow the grit to 300 to 1500 Hz and raise the thud to 180 Hz; for metal add two sine partials near 900 and 2300 Hz with 80 ms decay.
- Size variants of the roar: see Recipe - Creature voice pack (planned).

## Verify in Studio
Not imported, not played, not listened to. Static evidence only, as listed in Key facts. Listen before use and record the result with the asset.

Related: [[Guide - Synthesising sound effects from primitives]], [[Workflow - Audio synthesis]], [[Sound design checklist]], [[Example - Audio sets]]
