#!/usr/bin/env python3
"""Measurable audio checks. Usage: python3 Tools/audio_check.py <file.wav|dir> [--loop] [--group] [--json out.json]
Checks: format, peak/clipping, integrated loudness (ffmpeg ebur128), head/tail silence, DC offset,
loop seam (--loop), repetition across a set (--group: max pairwise correlation of onsets).
It cannot judge taste. Report `listened: false` unless a human or playback tool reviewed it."""
import sys, os, json, wave, subprocess, re
import numpy as np

def load(p):
    with wave.open(p) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768 if sw == 2 else None
    if x is not None and ch > 1: x = x.reshape(-1, ch).mean(1)
    return x, sr, ch, sw

def lufs(p):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(m[-1]) if m else None, float(tp[-1]) if tp else None)

def check(p, loop=False, thresholds=None):
    t = {"peak_max_db": -1.0, "silence_head_ms": 20, "dc_max": 0.01, "seam_jump_max": 0.05, "lufs_range": (-40, -10)}
    t.update(thresholds or {})
    if os.environ.get("AUDIO_HEAD_MS"): t["silence_head_ms"] = float(os.environ["AUDIO_HEAD_MS"])
    x, sr, ch, sw = load(p); res = {"file": os.path.basename(p), "sample_rate": sr, "channels": ch, "seconds": round(len(x) / sr, 3), "checks": {}}
    pk = float(np.max(np.abs(x))); pk_db = 20 * np.log10(pk + 1e-9)
    clipped = int(np.sum(np.abs(x) >= 0.999))
    res["peak_db"] = round(pk_db, 2)
    res["checks"]["no_clipping"] = bool(clipped == 0 and pk_db <= t["peak_max_db"])
    res["checks"]["no_dc_offset"] = bool(abs(float(x.mean())) < t["dc_max"])
    thr = 0.01 * pk
    idx = np.where(np.abs(x) > thr)[0]
    head_ms = 1000 * idx[0] / sr if len(idx) else 1e9
    tail_ms = 1000 * (len(x) - idx[-1]) / sr if len(idx) else 1e9
    res["head_silence_ms"] = round(head_ms, 1); res["tail_silence_ms"] = round(tail_ms, 1)
    res["checks"]["tight_head"] = bool(head_ms <= t["silence_head_ms"] or loop)
    I, tp = lufs(p); res["lufs_integrated"] = I; res["true_peak_dbtp"] = tp
    # Integrated LUFS is only meaningful for clips >= 1 s; one-shots are judged by peak and RMS instead.
    rms_db = 20 * np.log10(float(np.sqrt((x ** 2).mean())) + 1e-9); res["rms_db"] = round(rms_db, 2)
    if len(x) / sr >= 1.0:
        res["checks"]["loudness_in_range"] = bool(I is not None and t["lufs_range"][0] <= I <= t["lufs_range"][1])
    else:
        res["checks"]["oneshot_level_sane"] = bool(-45 <= rms_db <= -10)
    if loop:
        step = float(np.median(np.abs(np.diff(x[:sr]))) + 1e-9)
        jump = abs(x[0] - x[-1]); local = float(np.max(np.abs(np.diff(x[-200:]))))
        res["loop_seam_jump"] = round(float(jump), 5)
        res["checks"]["loop_seam_clean"] = bool(jump < max(t["seam_jump_max"], 3 * local))
        # level continuity: RMS of last 50 ms vs first 50 ms
        a, b = x[: sr // 20], x[-sr // 20:]
        ratio = (np.sqrt((a ** 2).mean()) + 1e-9) / (np.sqrt((b ** 2).mean()) + 1e-9)
        res["loop_edge_rms_ratio"] = round(float(ratio), 3)
        res["checks"]["loop_level_continuous"] = bool(0.6 < ratio < 1.67)
    res["pass"] = all(res["checks"].values()); res["listened"] = False
    return res, x

def group(xs):
    def onset(x):
        k = np.where(np.abs(x) > 0.1 * np.max(np.abs(x)))[0][0]; return x[k:k + 4800]
    segs = [onset(x) for x in xs]; m = min(len(s) for s in segs); segs = [s[:m] / (np.linalg.norm(s[:m]) + 1e-9) for s in segs]
    worst = 0.0
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)): worst = max(worst, float(abs(segs[i] @ segs[j])))
    return round(worst, 3)

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = args[0]; loop = "--loop" in sys.argv
    files = sorted(os.path.join(target, f) for f in os.listdir(target) if f.endswith(".wav")) if os.path.isdir(target) else [target]
    out = []; xs = []
    for f in files:
        r, x = check(f, loop); out.append(r); xs.append(x); print(("PASS " if r["pass"] else "FAIL ") + r["file"], {k: v for k, v in r["checks"].items() if not v})
    summary = {"files": out}
    if "--group" in sys.argv and len(xs) > 1:
        c = group(xs); summary["max_onset_correlation"] = c; summary["variants_distinct"] = bool(c < 0.9)
        print("max onset correlation", c, "distinct" if c < 0.9 else "TOO SIMILAR")
    if "--json" in sys.argv: json.dump(summary, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    sys.exit(0 if all(r["pass"] for r in out) else 1)
