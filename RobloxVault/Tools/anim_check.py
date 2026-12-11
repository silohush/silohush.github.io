#!/usr/bin/env python3
"""Animation clip generator + executable playback checks (foot slide, loop seam, contact phase, marker sync, retime).
Clips are plain JSON so any rig exporter can feed the checker.
  python3 Tools/anim_check.py gen-walk <out.json> [--legs 4|2] [--stride 2.4] [--cycle 0.8] [--duty 0.6] [--root-speed S] [--seed N]
  python3 Tools/anim_check.py check <clip.json> [--json out.json]
  python3 Tools/anim_check.py fit <clip.json> <out.json>      # repairs root speed to remove slide
  python3 Tools/anim_check.py retime <length_s> <target_s>   # AdjustSpeed value = length/target
Clip schema: {fps, length, loop, root_speed, feet: {name: {x: [per-frame local forward pos], contact: [0|1 per frame]}}, markers: [{name, t}]}
Units: studs and seconds. Not checked: deformation, silhouette, Studio import (needs Studio)."""
import json, sys, math
import numpy as np

def gen_walk(legs=4, stride=2.4, cycle=0.8, duty=0.6, root_speed=None, fps=30, error=0.0):
    n = int(round(cycle * fps)); stance = duty * cycle; ideal = stride / stance
    rs = ideal * (1 + error) if root_speed is None else root_speed
    names = ["FL", "BR", "FR", "BL"] if legs == 4 else ["L", "R"]
    phase = {"FL": 0, "BR": .25, "FR": .5, "BL": .75} if legs == 4 else {"L": 0, "R": .5}
    feet = {}
    for nm in names:
        xs, ct = [], []
        for i in range(n + 1):
            u = (i / n + phase[nm]) % 1.0
            if u < duty:  # stance: foot moves backward relative to body at stride/stance speed
                xs.append(stride / 2 - stride * (u / duty)); ct.append(1)
            else:  # swing: foot returns with a smooth arc
                s = (u - duty) / (1 - duty); xs.append(-stride / 2 + stride * (0.5 - 0.5 * math.cos(math.pi * s))); ct.append(0)
        feet[nm] = {"x": [round(v, 5) for v in xs], "contact": ct}
    return {"fps": fps, "length": n / fps, "loop": True, "root_speed": round(rs, 4), "feet": feet,
            "markers": [{"name": "FootDown_FL", "t": round(0.0, 3)}, {"name": "FootDown_FR", "t": round(cycle * .5, 3)}], "ideal_root_speed": round(ideal, 4)}

def check(c, slide_tol=0.05):
    fps, n = c["fps"], len(next(iter(c["feet"].values()))["x"]) - 1; dt = 1 / fps; sp = c["root_speed"]
    res = {"checks": {}, "metrics": {}}
    worst = 0.0; per = {}
    for nm, f in c["feet"].items():
        x = np.array(f["x"]); ct = np.array(f["contact"]); wv = []
        for i in range(n):
            if ct[i] and ct[i + 1]:
                wv.append(abs(((x[i + 1] - x[i]) / dt) + sp))   # world velocity of a planted foot = root speed + local velocity (sign: forward body motion)
        per[nm] = round(float(max(wv)) if wv else 0.0, 4); worst = max(worst, per[nm])
    res["metrics"]["planted_foot_speed_max_studs_per_s"] = worst; res["metrics"]["per_foot"] = per
    res["metrics"]["slide_per_step_studs"] = round(worst * (c["length"] / 2), 3)
    res["checks"]["no_foot_slide"] = worst <= slide_tol * max(sp, 1e-6) * 1.0 + 0.02 * sp
    if c.get("loop"):
        seam = max(abs(f["x"][0] - f["x"][-1]) for f in c["feet"].values()); res["metrics"]["loop_seam_max_error"] = round(float(seam), 5)
        res["checks"]["loop_seam_closed"] = seam < 1e-3
        cs = max(abs(f["contact"][0] - f["contact"][-1]) for f in c["feet"].values()); res["checks"]["loop_contact_matches"] = cs == 0
    # at least one foot planted at all times (no flight) for walks
    planted = np.array([f["contact"][:-1] for f in c["feet"].values()]).sum(0)
    res["metrics"]["min_feet_planted"] = int(planted.min()); res["checks"]["always_supported"] = bool(planted.min() >= 1)
    mk = c.get("markers", []); res["checks"]["markers_inside_clip"] = all(0 <= m["t"] <= c["length"] for m in mk)
    res["pass"] = all(res["checks"].values()); res["checks"] = {k: bool(v) for k, v in res["checks"].items()}; return res

def fit(c):
    f0 = next(iter(c["feet"].values())); stance = sum(f0["contact"][:-1]) / c["fps"]
    xs = np.array(f0["x"]); ct = np.array(f0["contact"]); idx = [i for i in range(len(xs) - 1) if ct[i] and ct[i + 1]]
    v = np.mean([-(xs[i + 1] - xs[i]) * c["fps"] for i in idx]); c = dict(c); c["root_speed"] = round(float(v), 4); return c

def retime(length, target): return round(length / target, 4)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "gen-walk":
        def opt(k, d, t=float): return t(a[a.index(k) + 1]) if k in a else d
        c = gen_walk(int(opt("--legs", 4)), opt("--stride", 2.4), opt("--cycle", .8), opt("--duty", .6), opt("--root-speed", None), error=opt("--error", 0.0))
        json.dump(c, open(a[1], "w"), indent=1); print("wrote", a[1], "root_speed", c["root_speed"], "ideal", c["ideal_root_speed"])
    elif a[0] == "check":
        r = check(json.load(open(a[1]))); print(json.dumps(r, indent=1))
        if "--json" in a: json.dump(r, open(a[a.index("--json") + 1], "w"), indent=1)
        sys.exit(0 if r["pass"] else 1)
    elif a[0] == "fit": json.dump(fit(json.load(open(a[1]))), open(a[2], "w"), indent=1); print("fitted ->", a[2])
    elif a[0] == "retime": print(retime(float(a[1]), float(a[2])))
