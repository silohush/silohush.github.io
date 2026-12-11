#!/usr/bin/env python3
"""Reproducible synthesis of game audio with numpy. No recordings, no network.
Usage: python3 Tools/audio_synth.py <recipe> <outdir> [--seed N] [--variants N]
Recipes: ui_click, ui_confirm, footstep_stone, impact_heavy, wind_loop, magic_whoosh
Every output is a 48 kHz mono 16-bit WAV. Parameters are written to <name>.params.json."""
import argparse, json, os, wave
import numpy as np
SR = 48000

def env(n, a, d, curve=3.0):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-t * curve / max(d, 1e-3))
    return e

def noise(n, rng): return rng.standard_normal(n)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y

def highpass(x, fc): return x - lowpass(x, fc)

def bandpass(x, lo, hi): return highpass(lowpass(x, hi), lo)

def sine(f, n, ph=0.0): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / SR + ph)

def norm(x, peak_db=-3.0):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)

def fade(x, ms=3):
    k = int(SR * ms / 1000); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x

def ui_click(rng, p):
    n = int(SR * 0.09); f0 = p["pitch"]
    body = sine(f0 * np.exp(-np.arange(n) / SR * 30), n) * env(n, 0.001, 0.05, 5)
    tick = highpass(noise(n, rng), 3000) * env(n, 0.0005, 0.012, 6) * 0.6
    return fade(norm(body + tick, -6))

def ui_confirm(rng, p):
    notes = [p["pitch"], p["pitch"] * 1.5]; out = np.zeros(int(SR * 0.4))
    for i, f in enumerate(notes):
        n = int(SR * 0.22); s = (sine(f, n) + 0.3 * sine(f * 2, n) + 0.1 * sine(f * 3, n)) * env(n, 0.003, 0.15, 5)
        o = int(SR * 0.09 * i); out[o:o + n] += s[: len(out) - o]
    return fade(norm(out, -6))

def footstep_stone(rng, p):
    n = int(SR * 0.28)
    thud = sine(p["pitch"] * np.exp(-np.arange(n) / SR * 18), n) * env(n, 0.002, 0.09, 5)
    grit = bandpass(noise(n, rng), p["grit_lo"], p["grit_hi"]) * env(n, 0.001, 0.06, 5)
    scuff = highpass(noise(n, rng), 5000) * env(n, 0.004, 0.03, 5) * 0.25
    return fade(norm(thud * 0.9 + grit * 0.8 + scuff, p["peak_db"]))

def impact_heavy(rng, p):
    n = int(SR * 1.1)
    sub = sine(p["pitch"] * np.exp(-np.arange(n) / SR * 5), n) * env(n, 0.001, 0.5, 5)
    crack = highpass(noise(n, rng), 1500) * env(n, 0.0005, 0.05, 6)
    rumble = lowpass(noise(n, rng), 300) * env(n, 0.003, 0.4, 4)
    return fade(norm(sub + p['crack'] * crack + p['rumble'] * rumble, -2), 5)

def wind_loop(rng, p):
    n = int(SR * p["seconds"])
    x = lowpass(noise(n, rng), 600)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / n * p["gusts"] + rng.uniform(0, 6.28))
    x = bandpass(x, 120, 900) * lfo
    # make seamless: crossfade tail into head so last sample flows into first
    xf = int(SR * 0.5); head, tail = x[:xf].copy(), x[-xf:].copy(); w = np.linspace(0, 1, xf)
    x = x[:-xf]; x[:xf] = head * w + tail * (1 - w)
    return norm(x, -9)

def magic_whoosh(rng, p):
    n = int(SR * 0.9); t = np.arange(n) / n
    sweep = bandpass(noise(n, rng), 300, 7000) * np.sin(np.pi * t) ** 2
    ring = sine(p["pitch"] * (1 + 2 * t), n) * np.sin(np.pi * t) ** 2 * 0.25
    return fade(norm(sweep + ring, -6), 8)

RECIPES = {
    "ui_click": (ui_click, {"pitch": 900}, {"pitch": 0.12}),
    "ui_confirm": (ui_confirm, {"pitch": 520}, {"pitch": 0.05}),
    "footstep_stone": (footstep_stone, {"pitch": 95, "grit_lo": 400, "grit_hi": 2500, "peak_db": -6}, {"pitch": 0.15, "grit_lo": 0.2, "grit_hi": 0.2, "peak_db": 0.0}),
    "impact_heavy": (impact_heavy, {"pitch": 70, "crack": 0.7, "rumble": 0.6}, {"pitch": 0.3, "crack": 0.5, "rumble": 0.6}),
    "wind_loop": (wind_loop, {"seconds": 8.0, "gusts": 3}, {}),
    "magic_whoosh": (magic_whoosh, {"pitch": 400}, {"pitch": 0.1}),
}

def write(path, x):
    pcm = np.clip(x, -1, 1); pcm = (pcm * 32767).astype("<i2")
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("recipe"); ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--variants", type=int, default=1)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    fn, base, jitter = RECIPES[a.recipe]
    for v in range(a.variants):
        rng = np.random.default_rng(a.seed * 1000 + v); p = dict(base)
        for k, j in jitter.items():
            p[k] = base[k] * (1 + rng.uniform(-j, j)) if k != "peak_db" else base[k] + rng.uniform(-1.5, 1.5)
        x = fn(rng, p); name = f"{a.recipe}_{v + 1:02d}"
        write(os.path.join(a.outdir, name + ".wav"), x)
        json.dump({"recipe": a.recipe, "seed": a.seed * 1000 + v, "sample_rate": SR, "params": p, "numpy": np.__version__},
                  open(os.path.join(a.outdir, name + ".params.json"), "w"), indent=1)
        print("wrote", name)

if __name__ == "__main__":
    main()
