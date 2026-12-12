#!/usr/bin/env python3
"""Polearm / spear set generator. Derived from the spear line-up in Intake log - batch 5 (gold, crescent, winged, trident, gem and rune heads).
  python3 Tools/polearm_forge.py <outdir> [--count 12] [--seed 1] [--palette gold|silver|jade|ember|void|bone] [--length 6.0]
Outputs per weapon: spear_NN.glb (one mesh, 4 materials: shaft, trim, blade, glow), .obj, plus sheet.png (all weapons), set.json (per-weapon tri count, head kind, checks).
Axes: shaft along +Y, tip up, butt end at y=0 (so the mesh_audit origin check passes; set the Tool GripPos to about y=2 studs up the shaft). 1 unit = 1 stud. Audit with Tools/mesh_audit.py. Not imported into Blender or Studio."""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shard_creature import Mesh, ellipsoid, frustum, write_glb, write_obj

PALETTES = {  # shaft, trim, blade, glow
    "gold":   ((0.30, 0.20, 0.14), (0.95, 0.76, 0.28), (0.92, 0.90, 0.82), (0.35, 0.95, 1.00)),
    "silver": ((0.22, 0.24, 0.30), (0.62, 0.66, 0.74), (0.88, 0.92, 0.98), (0.45, 0.80, 1.00)),
    "jade":   ((0.16, 0.30, 0.22), (0.95, 0.78, 0.30), (0.45, 0.85, 0.65), (0.55, 1.00, 0.55)),
    "ember":  ((0.14, 0.11, 0.11), (0.95, 0.40, 0.12), (0.35, 0.28, 0.28), (1.00, 0.70, 0.15)),
    "void":   ((0.14, 0.10, 0.24), (0.55, 0.40, 0.85), (0.30, 0.26, 0.45), (0.80, 0.60, 1.00)),
    "bone":   ((0.45, 0.38, 0.30), (0.85, 0.80, 0.68), (0.93, 0.90, 0.82), (1.00, 0.35, 0.30))}
HEADS = ["leaf", "trident", "crescent", "winged", "halberd", "ringed"]

def blade(cx, y0, y1, w, t, pts=6, bulge=.45):
    """Closed lens-section blade in the XY plane: outline widens to `w` at `bulge` of its length, thickness `t`. Watertight."""
    ys = [y0, y0 + (y1 - y0) * bulge * .5, y0 + (y1 - y0) * bulge, y0 + (y1 - y0) * (bulge + (1 - bulge) * .5), y1]
    ws = [w * .25, w * .8, w, w * .55, 0]
    ring = [(cx + ws[i], ys[i]) for i in range(len(ys))] + [(cx - ws[i], ys[i]) for i in range(len(ys) - 2, 0, -1)]
    n = len(ring); vs = [(x, y, 0) for x, y in ring] + [(cx, (y0 + y1) / 2, t), (cx, (y0 + y1) / 2, -t)]; fs = []
    for i in range(n): j = (i + 1) % n; fs += [(n, i, j), (n + 1, j, i)]
    return np.array(vs, float), fs

def chain(pts, r0, r1, sides=5):
    """Tapered tube along a polyline of 3D points: one closed frustum per segment."""
    out = []; n = len(pts) - 1
    for i in range(n):
        a = r0 + (r1 - r0) * i / n; b = r0 + (r1 - r0) * (i + 1) / n; out.append(frustum(pts[i], pts[i + 1], a, b, sides))
    return out

def arc(c, R, a0, a1, k=5, flip=1.0):
    return [np.array([c[0] + R * np.cos(a) * flip, c[1] + R * np.sin(a), 0.0]) for a in np.linspace(a0, a1, k + 1)]

def build(kind, rng, length):
    M = {k: Mesh() for k in ("shaft", "trim", "blade", "glow")}; L = length
    add = lambda m, pv: M[m].add(*pv)
    add("shaft", frustum((0, 0.12, 0), (0, L, 0), .07, .06, 6))                           # shaft
    add("trim", frustum((0, 0.0, 0), (0, .24, 0), .06, .1, 6))                            # butt cap
    for y in (L * .3, L * .3 + .38, L * .76):                                             # grip bands
        add("trim", frustum((0, y, 0), (0, y + .12, 0), .095, .095, 6))
    top = L; add("trim", frustum((0, top - .05, 0), (0, top + .2, 0), .13, .09, 8))        # collar under the head
    add("glow", ellipsoid((0, top + .06, 0), (.11, .06, .11), 8, 4))
    base = top + .2; hl = rng.uniform(.9, 1.5) * L * .26                                   # head length
    if kind == "leaf":
        add("blade", blade(0, base, base + hl, rng.uniform(.17, .26), .03)); add("glow", ellipsoid((0, base + .06, .03), (.045, .09, .02), 6, 4))
    elif kind == "trident":
        for dx, ln in ((0, hl), (-.2, hl * .72), (.2, hl * .72)):
            add("blade", frustum((dx, base, 0), (dx, base + ln, 0), .05, .012, 5))
        add("trim", frustum((-.26, base + .02, 0), (.26, base + .02, 0), .04, .04, 6))
        for s in (-1, 1): add("blade", frustum((s * .26, base + .02, 0), (s * .2, base + hl * .3, 0), .04, .03, 5))
    elif kind == "crescent":
        add("blade", blade(0, base, base + hl * .9, .12, .03))
        for s in (-1, 1):
            for v in chain(arc((0, base + .02), .38, 0, np.pi * .85, 6, s), .05, .012, 5):
                add("blade", v)
        add("glow", ellipsoid((0, base + .16, 0), (.07, .07, .07), 8, 5))
    elif kind == "winged":
        add("blade", blade(0, base, base + hl, .15, .03))
        for s in (-1, 1):
            for r, h in ((.0, .55), (.1, .45), (.2, .3)):
                pts = [np.array([s * .05, base + .02 + r, 0]), np.array([s * (.22 + h * .4), base + .06 + r + h * .3, 0]), np.array([s * (.34 + h * .5), base + .08 + r + h * .62, 0])]
                for v in chain(pts, .035, .02, 5): add("blade", v)
        add("glow", ellipsoid((0, base + .26, .02), (.06, .1, .03), 8, 5))
    elif kind == "halberd":
        add("blade", blade(0, base, base + hl * 1.1, .1, .03))
        ax = np.array([[.06, base - .05], [.5, base + .12], [.58, base + .42], [.06, base + .62]]); n = 4
        vs = [(x, y, -.03) for x, y in ax] + [(x, y, .03) for x, y in ax]; fs = []
        for i in range(n): j = (i + 1) % n; fs += [(i, j, n + i), (j, n + j, n + i)]
        fs += [(0, 2, 1), (0, 3, 2), (n, n + 1, n + 2), (n, n + 2, n + 3)]; add("blade", (np.array(vs, float), fs))
        add("blade", frustum((-.04, base + .2, 0), (-.34, base + .32, 0), .05, .01, 5))
    elif kind == "ringed":
        add("blade", blade(0, base + .3, base + .3 + hl * .8, .14, .03))
        for v in chain(arc((0, base + .2), .22, -np.pi / 2, np.pi * 1.5, 12), .035, .035, 5): add("trim", v)
        add("glow", ellipsoid((0, base + .2, 0), (.08, .08, .08), 8, 5))
    # gems along the shaft (glow), count varies per seed
    for y in rng.uniform(.6, L * .9, int(rng.integers(1, 4))): add("glow", ellipsoid((0, y, .075), (.045, .07, .03), 6, 4))
    return M

def sheet(path, items, title):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    n = len(items); cols = min(6, n); rows = (n + cols - 1) // cols
    fig = plt.figure(figsize=(2.6 * cols, 2.9 * rows), facecolor="#0b1020"); light = np.array([.4, .8, .6]); light /= np.linalg.norm(light)
    for k, (name, meshes, pal, kind) in enumerate(items):
        ax = fig.add_subplot(rows, cols, k + 1, projection="3d", facecolor="#0b1020"); ax.set_axis_off(); polys, cs = [], []
        for mn, m in meshes.items():
            v = np.array(m.v)
            for a, b, c in m.f:
                tri = v[[a, b, c]]; nn = np.cross(tri[1] - tri[0], tri[2] - tri[0]); nn /= np.linalg.norm(nn) + 1e-12
                s = .62 + .38 * abs(nn @ light); base = np.array(pal[["shaft", "trim", "blade", "glow"].index(mn)])
                cs.append(np.clip(base * s + (base * .5 if mn == "glow" else 0), 0, 1)); polys.append(tri[:, [0, 2, 1]])
        ax.add_collection3d(Poly3DCollection(polys, facecolors=cs, edgecolors=(0, 0, 0, .12), linewidths=.15))
        h = max(np.array(m.v)[:, 1].max() for m in meshes.values() if m.v); lo = h - 2.0; R = 1.0
        ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_zlim(lo, h); ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=10, azim=-30); ax.set_title(f"{name} {kind} (head, top 2 studs)", color="#9fb4ff", fontsize=8)
    fig.suptitle(title, color="white", fontsize=12); fig.savefig(path, dpi=100, facecolor=fig.get_facecolor(), bbox_inches="tight"); plt.close(fig)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--count", type=int, default=12); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--palette", choices=list(PALETTES), default=None); ap.add_argument("--length", type=float, default=6.0)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True); rng = np.random.default_rng(a.seed); items = []; rep = []
    pal_names = list(PALETTES)
    for i in range(a.count):
        kind = HEADS[i % len(HEADS)]; pn = a.palette or pal_names[(i // len(HEADS) + i) % len(pal_names)]; pal = PALETTES[pn]
        M = build(kind, np.random.default_rng(rng.integers(1 << 30)), a.length * rng.uniform(.9, 1.15)); name = f"spear_{i + 1:02d}"
        cols = dict(zip(["shaft", "trim", "blade", "glow"], pal))
        write_glb(os.path.join(a.outdir, name + ".glb"), M, cols); write_obj(os.path.join(a.outdir, name + ".obj"), M)
        tris = sum(len(m.f) for m in M.values()); allv = np.vstack([np.array(m.v) for m in M.values() if m.v])
        rep.append({"name": name, "head": kind, "palette": pn, "triangles": tris, "height_studs": round(float(allv[:, 1].max() - allv[:, 1].min()), 2),
                    "checks": {"tris_le_2000": tris <= 2000, "no_nan": bool(np.isfinite(allv).all()), "butt_on_origin": bool(abs(allv[:, 1].min()) < .05)}})
        items.append((name, M, pal, kind))
    sheet(os.path.join(a.outdir, "sheet.png"), items, f"polearm set, seed {a.seed}, {a.count} weapons")
    ok = all(all(r["checks"].values()) for r in rep); json.dump({"seed": a.seed, "weapons": rep, "pass": ok, "imported_in_blender_or_studio": False}, open(os.path.join(a.outdir, "set.json"), "w"), indent=1)
    print(json.dumps({"count": len(rep), "max_tris": max(r["triangles"] for r in rep), "pass": ok}))

if __name__ == "__main__": main()
