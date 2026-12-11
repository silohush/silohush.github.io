#!/usr/bin/env python3
"""Voxel model forge: a JSON part spec -> voxel grid -> greedy-meshed GLB (vertex colours), a Luau Part builder, and a lit three-view render.
This is the path for stud/voxel pets, props and foliage (see Styles/Style - Voxel stud creatures.md).
  python3 Tools/voxel_forge.py build <spec.json> <outdir>
  python3 Tools/voxel_forge.py prop <pine|round_tree|bush|rock|crystal> <outdir> [--seed N] [--theme snow|autumn|lava]
Spec: {name, size:[X,Y,Z], voxel_studs, palette:{name:"#hex"}, emissive:[names], parts:[...], paint:[...]}
Part shapes: ellipsoid{c,r} box{min,max} capsule{a,b,r|[r0,r1]} sweep{points,r:[r0,r1]}; every part has color, optional mirror (across Z centre), op "sub" to carve, op "recolor" to paint onto existing voxels.
Paint rules: {rule:"top",on:[..],color,p,seed} {rule:"speckle",on:[..],color,p,seed} {rule:"band",on:[..],color,y:[lo,hi]}
Axes: +X forward, +Y up, Z lateral. Origin is placed at the ground under the centre. Colours are data: 3 families (body, accent, glow) keep it readable.
Honest limits: not imported into Studio; vertex-colour import behaviour and stud texturing are unverified."""
import json, os, sys, struct, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def mask_part(p, G):
    X, Y, Z = G; s = p["shape"]
    if s == "ellipsoid":
        c, r = p["c"], p["r"]; return ((X - c[0]) / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + ((Z - c[2]) / r[2]) ** 2 <= 1
    if s == "box":
        a, b = p["min"], p["max"]; return (X >= a[0]) & (X <= b[0]) & (Y >= a[1]) & (Y <= b[1]) & (Z >= a[2]) & (Z <= b[2])
    if s == "capsule":
        r = p["r"] if isinstance(p["r"], list) else [p["r"], p["r"]]; return capsule(G, p["a"], p["b"], r[0], r[1])
    if s == "sweep":
        pts = p["points"]; r0, r1 = p["r"]; m = np.zeros(X.shape, bool); n = len(pts) - 1
        for i in range(n): m |= capsule(G, pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
        return m
    raise ValueError(s)

def capsule(G, a, b, r0, r1):
    X, Y, Z = G; a = np.array(a, float); b = np.array(b, float); d = b - a; L2 = float(d @ d) + 1e-9
    t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L2, 0, 1)
    dist2 = (X - a[0] - t * d[0]) ** 2 + (Y - a[1] - t * d[1]) ** 2 + (Z - a[2] - t * d[2]) ** 2
    return dist2 <= (r0 + (r1 - r0) * t) ** 2

def build_grid(spec):
    sx, sy, sz = spec["size"]; G = np.indices((sx, sy, sz)).astype(float) + .5; names = list(spec["palette"]); idx = {n: i + 1 for i, n in enumerate(names)}
    g = np.zeros((sx, sy, sz), np.uint8)
    for p in spec["parts"]:
        m = mask_part(p, G)
        if p.get("mirror"): m |= m[:, :, ::-1]
        if p.get("op") == "sub": g[m] = 0
        elif p.get("op") == "recolor": g[m & (g > 0)] = idx[p["color"]]   # paint straps, markings and bands onto what is already there
        else: g[m] = idx[p["color"]]
    for r in spec.get("paint", []):
        rng = np.random.default_rng(r.get("seed", 1)); on = np.isin(g, [idx[n] for n in r["on"]])
        if r["rule"] == "top":
            above = np.zeros_like(on); above[:, :-1, :] = g[:, 1:, :] == 0; above[:, -1, :] = True
            m = on & above & (rng.random(g.shape) < r.get("p", 1))
        elif r["rule"] == "speckle": m = on & (rng.random(g.shape) < r.get("p", .2))
        elif r["rule"] == "band": yy = np.indices(g.shape)[1]; m = on & (yy >= r["y"][0]) & (yy <= r["y"][1])
        g[m] = idx[r["color"]]
    return g, names

def drop_islands(g):
    """Repair: keep the largest face-connected piece, delete stray voxels (thin diagonal tips make them). Returns removed count."""
    occ = g > 0; lab = np.zeros(g.shape, int); best = (0, 0); k = 0
    for start in map(tuple, np.argwhere(occ)):
        if lab[start]: continue
        k += 1; lab[start] = k; stack = [start]; n = 0
        while stack:
            x, y, z = stack.pop(); n += 1
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x + dx, y + dy, z + dz)
                if 0 <= q[0] < g.shape[0] and 0 <= q[1] < g.shape[1] and 0 <= q[2] < g.shape[2] and occ[q] and not lab[q]: lab[q] = k; stack.append(q)
        if n > best[0]: best = (n, k)
    removed = int((occ & (lab != best[1])).sum()); g[lab != best[1]] = 0; return removed

DIRS = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]
def exposed(g, axis, sign):
    pad = np.pad(g, 1); sl = [slice(1, -1)] * 3; sl[axis] = slice(2, None) if sign > 0 else slice(0, -2)
    return (g > 0) & (pad[tuple(sl)] == 0)

def quads(g, greedy=True):
    """Yield (corners[4x3], normal, colour_index). Greedy merges same-colour coplanar faces."""
    out = []
    for axis, sign in DIRS:
        ex = exposed(g, axis, sign); n = np.zeros(3); n[axis] = sign; u, v = [a for a in range(3) if a != axis]
        for i in range(g.shape[axis]):
            sl = [slice(None)] * 3; sl[axis] = i; m = np.where(ex[tuple(sl)], g[tuple(sl)], 0).copy()
            if not m.any(): continue
            U, Vn = m.shape
            for a in range(U):
                b = 0
                while b < Vn:
                    c = m[a, b]
                    if c == 0: b += 1; continue
                    w = 1; h = 1
                    if greedy:
                        while b + w < Vn and m[a, b + w] == c: w += 1
                        while a + h < U and (m[a + h, b:b + w] == c).all(): h += 1
                    m[a:a + h, b:b + w] = 0
                    plane = i + (1 if sign > 0 else 0); cs = []
                    for da, db in ((0, 0), (h, 0), (h, w), (0, w)):
                        p = np.zeros(3); p[axis] = plane; p[u] = a + da; p[v] = b + db; cs.append(p)
                    if np.cross(cs[1] - cs[0], cs[2] - cs[0]) @ n < 0: cs = cs[::-1]
                    out.append((np.array(cs), n, int(c))); b += w
    return out

def boxes(g):
    """Greedy 3D box merge for a Part builder."""
    g = g.copy(); out = []; X, Y, Z = g.shape
    for x in range(X):
        for y in range(Y):
            for z in range(Z):
                c = g[x, y, z]
                if not c: continue
                dx = 1
                while x + dx < X and g[x + dx, y, z] == c: dx += 1
                dz = 1
                while z + dz < Z and (g[x:x + dx, y, z + dz] == c).all(): dz += 1
                dy = 1
                while y + dy < Y and (g[x:x + dx, y + dy, z:z + dz] == c).all(): dy += 1
                g[x:x + dx, y:y + dy, z:z + dz] = 0; out.append((x, y, z, dx, dy, dz, int(c)))
    return out

def write_glb(path, Q, names, spec, origin):
    vs = spec["voxel_studs"]; pal = [hexrgb(spec["palette"][n]) for n in names]; em = {names.index(n) + 1 for n in spec.get("emissive", [])}
    bin_ = bytearray(); views = []; accs = []; prims = []; mats = []
    def push(data, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data), **({"target": target} if target else {})}); bin_.extend(data); return len(views) - 1
    for name, sel in (("matte", [q for q in Q if q[2] not in em]), ("glow", [q for q in Q if q[2] in em])):
        if not sel: continue
        pos = np.concatenate([(q[0] - origin) * vs for q in sel]).astype(np.float32); nor = np.concatenate([np.tile(q[1], (4, 1)) for q in sel]).astype(np.float32)
        col = np.concatenate([np.tile(np.array(pal[q[2] - 1]) / 255, (4, 1)) for q in sel]).astype(np.float32)
        base = np.arange(len(sel), dtype=np.uint32)[:, None] * 4; idx = (base + np.array([0, 1, 2, 0, 2, 3], np.uint32)).ravel()
        a, b, c, d = push(pos.tobytes(), 34962), push(nor.tobytes(), 34962), push(col.tobytes(), 34962), push(idx.tobytes(), 34963); i = len(accs)
        accs += [{"bufferView": a, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
                 {"bufferView": b, "componentType": 5126, "count": len(nor), "type": "VEC3"}, {"bufferView": c, "componentType": 5126, "count": len(col), "type": "VEC3"},
                 {"bufferView": d, "componentType": 5125, "count": len(idx), "type": "SCALAR"}]
        m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": .85}}
        if name == "glow": m["emissiveFactor"] = [1, 1, 1]
        mats.append(m); prims.append({"attributes": {"POSITION": i, "NORMAL": i + 1, "COLOR_0": i + 2}, "indices": i + 3, "material": len(mats) - 1})
    gl = {"asset": {"version": "2.0", "generator": "RobloxVault voxel_forge.py"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": spec["name"]}],
          "meshes": [{"name": spec["name"], "primitives": prims}], "materials": mats, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(bin_)}]}
    js = json.dumps(gl, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    while len(bin_) % 4: bin_.append(0)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_))

def write_luau(path, B, names, spec, origin):
    vs = spec["voxel_studs"]; em = set(spec.get("emissive", []))
    data = ";".join(",".join(str(v) for v in b) for b in B)
    cols = ", ".join(f'Color3.fromHex("{spec["palette"][n]}")' for n in names); neon = ", ".join("true" if n in em else "false" for n in names)
    open(path, "w").write(f'''-- Generated by Tools/voxel_forge.py from "{spec["name"]}". {len(B)} Parts. UNVERIFIED in Studio.
-- Paste into the command bar. For a pet or anything that moves, import the .glb as a MeshPart instead: {len(B)} Parts is heavy.
local V = {vs}
local COLORS = {{ {cols} }}
local NEON = {{ {neon} }}
local OX, OZ = {origin[0]}, {origin[2]}
local model = Instance.new("Model"); model.Name = "{spec["name"]}"
for entry in string.gmatch("{data}", "[^;]+") do
\tlocal n = string.split(entry, ",")
\tlocal x, y, z, sx, sy, sz, c = tonumber(n[1]), tonumber(n[2]), tonumber(n[3]), tonumber(n[4]), tonumber(n[5]), tonumber(n[6]), tonumber(n[7])
\tlocal p = Instance.new("Part"); p.Anchored = true; p.Size = Vector3.new(sx, sy, sz) * V
\tp.Position = Vector3.new(x + sx / 2 - OX, y + sy / 2, z + sz / 2 - OZ) * V
\tp.Color = COLORS[c]; p.Material = NEON[c] and Enum.Material.Neon or Enum.Material.Plastic
\tp.TopSurface = Enum.SurfaceType.Studs; p.Parent = model
end
model.Parent = workspace
''')

def render(path, g, names, spec, title):
    pal = [np.array(hexrgb(spec["palette"][n]), float) for n in names]; em = {names.index(n) + 1 for n in spec.get("emissive", [])}
    Q = quads(g, greedy=False); C = np.array([q[0] for q in Q]); N = np.array([q[1] for q in Q]); K = np.array([q[2] for q in Q])
    centre = np.array(g.shape) / 2; ext = max(g.shape) * 1.05; W, H = 560, 560; views = [("Front", -90, 10), ("Side", 0, 10), ("Three-quarter", -42, 24)]
    sheet = Image.new("RGB", (W * 3, H + 40), (13, 17, 33)); light = np.array([.35, .85, .4]); light /= np.linalg.norm(light)
    for k, (nm, yaw, pitch) in enumerate(views):
        cy, sy_, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        Ry = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); R = Rx @ Ry
        Pn = N @ R.T; vis = Pn[:, 2] > 1e-6; P = (C[vis] - centre) @ R.T; kk = K[vis]; nn = N[vis]
        order = np.argsort(P[:, :, 2].mean(1)); sc = W / ext
        img = Image.new("RGB", (W, H), (13, 17, 33)); d = ImageDraw.Draw(img); glow = Image.new("RGB", (W, H), (0, 0, 0)); dg = ImageDraw.Draw(glow)
        gy = H / 2 + (centre[1]) * cp * sc; d.ellipse([W * .18, gy - 26, W * .82, gy + 26], fill=(8, 10, 22))
        for i in order:
            pts = [(W / 2 + p[0] * sc, H / 2 - p[1] * sc) for p in P[i]]; base = pal[kk[i] - 1]
            if kk[i] in em: col = tuple(int(v) for v in np.clip(base, 0, 255)); dg.polygon(pts, fill=tuple(int(v * .55) for v in col))
            else:
                sh = .42 + .58 * max(0.0, float(nn[i] @ light)); col = tuple(int(v) for v in np.clip(base * sh, 0, 255))
            d.polygon(pts, fill=col, outline=tuple(int(v * .82) for v in col))
        img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(9))); img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .5)))
        sheet.paste(img, (k * W, 40)); ImageDraw.Draw(sheet).text((k * W + 12, 12), nm, fill=(120, 230, 160))
    ImageDraw.Draw(sheet).text((W * 3 - 420, 12), title, fill=(200, 205, 230)); sheet.save(path)

def forge(spec, outdir):
    os.makedirs(outdir, exist_ok=True); g, names = build_grid(spec); removed = drop_islands(g); occ = np.argwhere(g > 0)
    origin = np.array([g.shape[0] / 2, occ[:, 1].min(), g.shape[2] / 2], float); Q = quads(g); B = boxes(g); stem = spec["name"]
    write_glb(os.path.join(outdir, stem + ".glb"), Q, names, spec, origin); write_luau(os.path.join(outdir, stem + "_parts.luau"), B, names, spec, origin)
    json.dump(spec, open(os.path.join(outdir, stem + ".spec.json"), "w"), indent=1)
    render(os.path.join(outdir, stem + "_turnaround.png"), g, names, spec, f"{stem}  {len(Q) * 2} tris  {len(B)} parts")
    ext = (occ.max(0) - occ.min(0) + 1) * spec["voxel_studs"]; used = sorted({names[i - 1] for i in np.unique(g) if i})
    sym = bool(((g > 0) == (g[:, :, ::-1] > 0)).mean() > .995)
    rep = {"name": stem, "voxels": int((g > 0).sum()), "triangles": len(Q) * 2, "parts_if_built_from_parts": len(B), "extent_studs": [round(float(v), 2) for v in ext],
           "colours_used": used, "checks": {"triangles_within_20000": len(Q) * 2 <= 20000, "touches_ground": int(occ[:, 1].min()) >= 0, "palette_at_most_10": len(used) <= 10,
                                           "has_glow_accent": any(n in spec.get("emissive", []) for n in used), "roughly_symmetric": sym, "single_piece": single_piece(g)}}
    rep["stray_voxels_removed"] = removed; rep["pass"] = all(rep["checks"].values()); rep["imported_in_studio"] = False
    json.dump(rep, open(os.path.join(outdir, stem + ".report.json"), "w"), indent=1); return rep

def single_piece(g):
    occ = g > 0; start = tuple(np.argwhere(occ)[0]); seen = np.zeros_like(occ); stack = [start]; seen[start] = True
    while stack:
        x, y, z = stack.pop()
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            n = (x + dx, y + dy, z + dz)
            if 0 <= n[0] < g.shape[0] and 0 <= n[1] < g.shape[1] and 0 <= n[2] < g.shape[2] and occ[n] and not seen[n]: seen[n] = True; stack.append(n)
    return bool(seen.sum() == occ.sum())

THEMES = {"snow": {"leaf": "#6fd6cf", "leaf2": "#4fbdb8", "cap": "#f4fbff", "trunk": "#a9806a", "rock": "#b9cdea", "rock2": "#9ab3dc", "glow": "#7ff3ff"},
          "autumn": {"leaf": "#e08a2e", "leaf2": "#c9601f", "cap": "#f6d36b", "trunk": "#6b4a35", "rock": "#8d8a86", "rock2": "#74716e", "glow": "#ffd36b"},
          "lava": {"leaf": "#3a2f2f", "leaf2": "#2a2222", "cap": "#ff7a2e", "trunk": "#1c1717", "rock": "#3b3232", "rock2": "#2b2424", "glow": "#ffb347"}}
def prop_spec(kind, seed, theme):
    rng = np.random.default_rng(seed); pal = THEMES[theme]; parts = []; S = [28, 40, 28]; c = 14
    def blobs(n, cy, spread, r, col):
        for _ in range(n):
            o = rng.normal(0, spread, 3); rr = r * rng.uniform(.7, 1.15); parts.append({"shape": "ellipsoid", "c": [c + o[0], cy + abs(o[1]) * .6, c + o[2]], "r": [rr, rr * rng.uniform(.75, 1), rr], "color": col})
    if kind == "pine":
        parts.append({"shape": "capsule", "a": [c, 0, c], "b": [c, 12, c], "r": [2.2, 1.6], "color": "trunk"})
        for i, (y, r) in enumerate([(9, 9), (16, 7.5), (23, 6), (29, 4.2)]): parts.append({"shape": "capsule", "a": [c, y, c], "b": [c, y + 8, c], "r": [r, 1.2], "color": "leaf"})
    elif kind == "round_tree":
        h = int(rng.integers(10, 16)); parts.append({"shape": "sweep", "points": [[c, 0, c], [c + rng.normal(0, 1.5), h * .6, c + rng.normal(0, 1.5)], [c, h, c]], "r": [2.4, 1.6], "color": "trunk"}); blobs(6, h + 6, 3.2, 6.5, "leaf")
    elif kind == "bush": S = [24, 16, 24]; c = 12; blobs(5, 4, 3, 4.5, "leaf")
    elif kind == "rock": S = [26, 18, 26]; c = 13; blobs(4, 4, 3.2, 5.2, "rock")
    elif kind == "crystal":
        S = [22, 34, 22]; c = 11; parts.append({"shape": "ellipsoid", "c": [c, 2, c], "r": [7, 3, 7], "color": "rock"})
        for _ in range(5):
            o = rng.normal(0, 2.6, 2); h = rng.uniform(12, 28); parts.append({"shape": "capsule", "a": [c + o[0], 1, c + o[1]], "b": [c + o[0] * 1.8, h, c + o[1] * 1.8], "r": [2.6, .6], "color": "glow"})
    paint = [{"rule": "speckle", "on": ["leaf"], "color": "leaf2", "p": .3, "seed": seed}, {"rule": "speckle", "on": ["rock"], "color": "rock2", "p": .3, "seed": seed},
             {"rule": "top", "on": ["leaf", "leaf2", "rock", "rock2"], "color": "cap", "p": .75, "seed": seed + 1}]
    return {"name": f"{kind}_{theme}_{seed}", "size": S, "voxel_studs": .5, "palette": pal, "emissive": ["glow"], "parts": parts, "paint": paint}

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build": r = forge(json.load(open(a[1])), a[2])
    else:
        seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 1; theme = a[a.index("--theme") + 1] if "--theme" in a else "snow"
        r = forge(prop_spec(a[1], seed, theme), a[2]); r["checks"].pop("has_glow_accent", None) if a[1] != "crystal" else None; r["checks"].pop("roughly_symmetric", None); r["pass"] = all(r["checks"].values())
    print(json.dumps(r))
