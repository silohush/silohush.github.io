#!/usr/bin/env python3
"""Procedural faceted-shard creature generator -> binary glTF (.glb) + OBJ + 3-view turnaround PNG.
No Blender needed. Style rules: Styles/Style - Faceted shard creatures.md
Usage: python3 Tools/shard_creature.py <archetype: quadruped|serpent> <outdir> [--seed N] [--theme ice|fire|moss|night|gold] [--shards N]
Units: 1 unit = 1 stud in the file. Forward = +X, up = +Y, origin at the ground between the feet.
Three material groups per creature (body, accent, glow); the glow group is emissive."""
import argparse, json, os, struct
import numpy as np

THEMES = {  # body, accent, glow  (linear-ish sRGB 0-1)
    "ice":  ((0.45, 0.55, 0.70), (0.70, 0.88, 1.00), (0.35, 0.95, 1.00)),
    "fire": ((0.14, 0.12, 0.13), (0.95, 0.40, 0.12), (1.00, 0.70, 0.15)),
    "moss": ((0.38, 0.36, 0.34), (0.35, 0.60, 0.25), (1.00, 0.65, 0.20)),
    "night": ((0.18, 0.14, 0.30), (0.55, 0.40, 0.85), (0.70, 0.60, 1.00)),
    "gold": ((0.85, 0.82, 0.75), (0.95, 0.75, 0.25), (1.00, 0.90, 0.50)),
}

class Mesh:
    def __init__(s): s.v = []; s.f = []
    def add(s, verts, faces):
        o = len(s.v); s.v.extend(map(tuple, verts)); s.f.extend((a + o, b + o, c + o) for a, b, c in faces)

def ellipsoid(c, r, nu=10, nv=7, rot=None):
    """Closed UV ellipsoid (poles are single vertices) -> watertight."""
    vs = [(0, 1, 0)]
    for j in range(1, nv):
        th = np.pi * j / nv
        for i in range(nu):
            ph = 2 * np.pi * i / nu; vs.append((np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)))
    vs.append((0, -1, 0)); vs = np.array(vs)
    fs = []
    for i in range(nu): fs.append((0, 1 + (i + 1) % nu, 1 + i))
    for j in range(nv - 2):
        a = 1 + j * nu; b = a + nu
        for i in range(nu):
            i2 = (i + 1) % nu; fs += [(a + i, a + i2, b + i), (a + i2, b + i2, b + i)]
    last = len(vs) - 1; a = 1 + (nv - 2) * nu
    for i in range(nu): fs.append((last, a + i, a + (i + 1) % nu))
    return np.array(c) + vs * np.array(r), fs

def frustum(p0, p1, r0, r1, n=6):
    """Closed tapered prism from p0 to p1."""
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d); d /= L
    t = np.array([0, 0, 1.0]) if abs(d[2]) < .9 else np.array([1.0, 0, 0]); u = np.cross(d, t); u /= np.linalg.norm(u); w = np.cross(d, u)
    ring = lambda p, r: [p + r * (np.cos(2 * np.pi * i / n) * u + np.sin(2 * np.pi * i / n) * w) for i in range(n)]
    vs = ring(p0, r0) + ring(p1, r1) + [p0, p1]; fs = []
    for i in range(n):
        j = (i + 1) % n; fs += [(i, j, n + i), (j, n + j, n + i), (2 * n, j, i), (2 * n + 1, n + i, n + j)]
    return np.array(vs), fs

def shard(base, normal, length, width, tilt_dir, rng):
    """Closed triangular pyramid (4 triangles) rooted on the surface, leaning toward tilt_dir."""
    n = normal / (np.linalg.norm(normal) + 1e-9); t = tilt_dir - n * (tilt_dir @ n)
    if np.linalg.norm(t) < 1e-6: t = np.cross(n, [0, 0, 1.0])
    t /= np.linalg.norm(t); b = np.cross(n, t)
    tip = base + n * length * 0.9 + t * length * 0.45
    pts = np.array([base + t * width * .6, base - t * width * .3 + b * width * .5, base - t * width * .3 - b * width * .5, tip])
    return pts, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]

def scatter(groups, centre, radii, count, rng, length, tilt, outward_bias=0.0, mask=None):
    """Put `count` shards on an ellipsoid surface."""
    for _ in range(count):
        for _try in range(20):
            d = rng.standard_normal(3); d /= np.linalg.norm(d)
            if mask is None or mask(d): break
        p = np.array(centre) + d * np.array(radii); nrm = d / np.array(radii)
        L = length * rng.uniform(0.7, 1.3)
        yield shard(p, nrm, L, L * 0.55, np.array(tilt), rng)

def build(arch, rng, shards):
    body, accent, glow = Mesh(), Mesh(), Mesh()
    if arch == "quadruped":
        for c, r in [((0, 1.0, 0), (1.05, .55, .42)), ((-.55, 1.0, 0), (.6, .5, .4)), ((1.25, 1.3, 0), (.5, .33, .3))]:
            body.add(*ellipsoid(c, r))
        body.add(*frustum((1.5, 1.28, 0), (1.95, 1.15, 0), .2, .07, 6))                       # snout
        for z in (-.18, .18): accent.add(*frustum((1.2, 1.5, z), (1.05, 1.95, z * 1.5), .1, .02, 4))  # ears
        for x in (.55, -.6):
            for z in (-.28, .28):
                body.add(*frustum((x, .85, z), (x + .05, .08, z), .15, .07, 6))                 # legs
                accent.add(*frustum((x + .05, .12, z), (x + .05, 0.0, z), .07, .09, 6))          # paws
        body.add(*frustum((-1.3, 1.1, 0), (-2.1, .75, 0), .16, .04, 6))                          # tail
        for z in (-.12, .12): glow.add(*ellipsoid((1.55, 1.38, z), (.05, .04, .04), 6, 4))     # eyes
        for i in range(7):                                                                       # spine crystals
            x = 0.9 - i * .35; y = 1.5 + .12 * np.sin(i) - 0.04 * i
            accent.add(*shard(np.array([x, y - .05, 0]), np.array([0, 1, 0.]), .45 + .1 * (i % 3), .2, np.array([-1, 0, 0.]), rng))
        for i in range(3): glow.add(*shard(np.array([.6 - i * .55, 1.52 - .03 * i, 0]), np.array([0, 1, 0.]), .22, .08, np.array([-1, 0, 0.]), rng))
        sets = [((0, 1.0, 0), (1.05, .55, .42)), ((-.55, 1.0, 0), (.6, .5, .4)), ((1.25, 1.3, 0), (.5, .33, .3))]
        per = shards // len(sets)
        for c, r in sets:
            for pts, fs in scatter(None, c, r, per, rng, .2, (-1, .15, 0), mask=lambda d: d[1] > -.1): body.add(pts, fs)
    else:  # serpent: sine-swept chain of ellipsoids with a horned head
        n = 14; pts = []
        for i in range(n):
            x = i * .5; z = .5 * np.sin(i * .6); r = .38 * (1 - i / (n * 1.25)) + .07; pts.append((x, z, r))
        for i, (x, z, r) in enumerate(pts):
            body.add(*ellipsoid((-x, r + .02, z), (.34, r, r), 8, 5))
            if i % 2 == 0: accent.add(*shard(np.array([-x, r * 1.9, z]), np.array([0, 1, 0.]), r * 1.1, r * .6, np.array([-1, 0, 0.]), rng))
        body.add(*ellipsoid((.35, .52, 0), (.45, .3, .28), 8, 6))
        for z in (-.15, .15): accent.add(*frustum((.4, .72, z), (.2, 1.3, z * 2.2), .09, .015, 4)); glow.add(*ellipsoid((.7, .6, z), (.05, .04, .04), 6, 4))
        per = shards // n
        for i, (x, z, r) in enumerate(pts):
            for p, fs in scatter(None, (-x, r + .02, z), (.34, r, r), per, rng, .2, (-1, .2, 0), mask=lambda d: d[1] > -.1): body.add(p, fs)
    return {"body": body, "accent": accent, "glow": glow}

def normals(v, f):
    v = np.array(v, np.float32); f = np.array(f, np.uint32); tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    # flat shading: unweld
    pos = tri.reshape(-1, 3); nor = np.repeat(n, 3, axis=0).astype(np.float32); idx = np.arange(len(pos), dtype=np.uint32)
    return pos, nor, idx

def write_glb(path, meshes, colors):
    bin_ = bytearray(); views = []; accs = []; prims = []; mats = []
    def push(data, target=None):
        while len(bin_) % 4: bin_.append(0)
        off = len(bin_); bin_.extend(data); views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), **({"target": target} if target else {})}); return len(views) - 1
    for k, (name, m) in enumerate(meshes.items()):
        if not m.f: continue
        pos, nor, idx = normals(m.v, m.f)
        a = push(pos.tobytes(), 34962); b = push(nor.tobytes(), 34962); c = push(idx.tobytes(), 34963)
        accs += [{"bufferView": a, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
                 {"bufferView": b, "componentType": 5126, "count": len(nor), "type": "VEC3"},
                 {"bufferView": c, "componentType": 5125, "count": len(idx), "type": "SCALAR"}]
        i = len(accs) - 3; col = colors[name]
        mat = {"name": name, "pbrMetallicFactor": 0.0, "pbrRoughnessFactor": 0.8, "pbrMetallicRoughness": {"baseColorFactor": [*col, 1], "metallicFactor": 0.0, "roughnessFactor": 0.8}}
        if name == "glow": mat["emissiveFactor"] = list(col)
        mats.append(mat); prims.append({"attributes": {"POSITION": i, "NORMAL": i + 1}, "indices": i + 2, "material": len(mats) - 1})
    g = {"asset": {"version": "2.0", "generator": "RobloxVault shard_creature.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"mesh": 0, "name": "creature"}], "meshes": [{"name": "creature", "primitives": prims}], "materials": mats,
         "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(bin_)}]}
    js = json.dumps(g, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    while len(bin_) % 4: bin_.append(0)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)
    open(path, "wb").write(out)

def write_obj(path, meshes):
    with open(path, "w") as fh:
        o = 0
        for name, m in meshes.items():
            fh.write(f"o {name}\n")
            for v in m.v: fh.write("v %.5f %.5f %.5f\n" % v)
            for a, b, c in m.f: fh.write(f"f {a + 1 + o} {b + 1 + o} {c + 1 + o}\n")
            o += len(m.v)

def turnaround(path, meshes, colors, title):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(15, 5), facecolor="#0b1020")
    views = [("Front", 6, 0), ("Side", 6, -90), ("Three-quarter", 18, -38)]
    allv = np.vstack([np.array(m.v) for m in meshes.values() if m.v]); c = (allv.max(0) + allv.min(0)) / 2; R = (allv.max(0) - allv.min(0)).max() / 2 * 0.62
    light = np.array([.4, .8, .5]); light /= np.linalg.norm(light)
    for k, (nm, el, az) in enumerate(views):
        ax = fig.add_subplot(1, 3, k + 1, projection="3d", facecolor="#0b1020"); ax.set_axis_off()
        polys, cols = [], []
        for name, m in meshes.items():
            v = np.array(m.v); 
            for a, b, cc in m.f:
                tri = v[[a, b, cc]]; n = np.cross(tri[1] - tri[0], tri[2] - tri[0]); n /= (np.linalg.norm(n) + 1e-12)
                s = .45 + .55 * max(0, n @ light); base = np.array(colors[name])
                col = np.clip(base * s + (base * .6 if name == "glow" else 0), 0, 1)
                polys.append(tri[:, [0, 2, 1]]); cols.append(col)
        pc = Poly3DCollection(polys, facecolors=cols, edgecolors=(0, 0, 0, .15), linewidths=.2); ax.add_collection3d(pc)
        ax.set_xlim(c[0] - R, c[0] + R); ax.set_ylim(c[2] - R, c[2] + R); ax.set_zlim(c[1] - R, c[1] + R); ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=el, azim=az); ax.set_title(nm, color="#9fb4ff", fontsize=11)
    fig.suptitle(title, color="white", fontsize=13); fig.savefig(path, dpi=110, facecolor=fig.get_facecolor(), bbox_inches="tight"); plt.close(fig)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("archetype", choices=["quadruped", "serpent"]); ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=7); ap.add_argument("--theme", default="ice", choices=list(THEMES)); ap.add_argument("--shards", type=int, default=210)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True); rng = np.random.default_rng(a.seed)
    meshes = build(a.archetype, rng, a.shards); cols = dict(zip(["body", "accent", "glow"], THEMES[a.theme]))
    stem = f"{a.archetype}_{a.theme}"
    write_glb(os.path.join(a.outdir, stem + ".glb"), meshes, cols); write_obj(os.path.join(a.outdir, stem + ".obj"), meshes)
    json.dump({"archetype": a.archetype, "theme": a.theme, "seed": a.seed, "shards": a.shards, "colors": cols}, open(os.path.join(a.outdir, stem + ".params.json"), "w"), indent=1)
    turnaround(os.path.join(a.outdir, stem + "_turnaround.png"), meshes, cols, f"{a.archetype} / {a.theme} / seed {a.seed}")
    print(stem, "triangles", sum(len(m.f) for m in meshes.values()))

if __name__ == "__main__":
    main()
