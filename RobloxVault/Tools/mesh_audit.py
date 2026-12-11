#!/usr/bin/env python3
"""Audit a .glb against a Roblox budget profile. Usage: python3 Tools/mesh_audit.py <file.glb> [--profile Tools/profiles/roblox_mesh.json] [--json out.json]
Checks: triangle budget, one material per mesh primitive group count, watertight (every edge shared by exactly two triangles, per welded component),
degenerate triangles, unit normals, UVs within 0-1, skin influences <= 4, bbox/origin, NaNs.
It does NOT check: Studio import, collision, in-game look. Those need Studio."""
import json, struct, sys, os
import numpy as np
DEF = {"max_triangles": 20000, "max_influences": 4, "max_materials_per_mesh": 8, "ground_origin_tolerance": 0.05, "max_extent_studs": 2048}

def read_glb(p):
    b = open(p, "rb").read(); magic, ver, ln = struct.unpack_from("<III", b, 0); assert magic == 0x46546C67 and ver == 2
    off = 12; js = None; bin_ = b""
    while off < ln:
        cl, ct = struct.unpack_from("<II", b, off); data = b[off + 8: off + 8 + cl]
        if ct == 0x4E4F534A: js = json.loads(data)
        elif ct == 0x004E4942: bin_ = data
        off += 8 + cl
    return js, bin_

CT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(js, bin_, i):
    a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]; n = NC[a["type"]]
    arr = np.frombuffer(bin_, dtype=np.dtype(CT[a["componentType"]]).newbyteorder("<"), count=a["count"] * n, offset=v.get("byteOffset", 0) + a.get("byteOffset", 0))
    return arr.reshape(-1, n) if n > 1 else arr

def components_closed(pos, idx):
    """Weld vertices by position, then check each connected component is a closed 2-manifold."""
    key = {}; remap = np.empty(len(pos), int)
    for i, p in enumerate(np.round(pos, 5)):
        remap[i] = key.setdefault(tuple(p), len(key))
    tris = remap[idx.reshape(-1, 3)]; edges = {}
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            edges[(a, b)] = edges.get((a, b), 0) + 1
    open_edges = sum(1 for (a, b), c in edges.items() if c != 1 or edges.get((b, a), 0) != 1)
    # union-find components
    par = list(range(len(key)))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for t in tris:
        par[f(t[0])] = f(t[1]); par[f(t[1])] = f(t[2])
    comps = len({f(t[0]) for t in tris})
    return open_edges, comps

def audit(path, profile=None):
    P = dict(DEF); P.update(profile or {}); js, bin_ = read_glb(path); r = {"file": os.path.basename(path), "profile": P, "checks": {}, "notes": []}
    tri = 0; open_edges = 0; comps = 0; degen = 0; badn = 0; uvbad = 0; infl = 0; allp = []; nanbad = False
    for m in js.get("meshes", []):
        for pr in m["primitives"]:
            pos = acc(js, bin_, pr["attributes"]["POSITION"]).astype(float); idx = acc(js, bin_, pr["indices"]).astype(int) if "indices" in pr else np.arange(len(pos))
            tri += len(idx) // 3; allp.append(pos); nanbad |= bool(np.isnan(pos).any())
            t = pos[idx.reshape(-1, 3)]; area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; degen += int((area < 1e-9).sum())
            oe, c = components_closed(pos, idx); open_edges += oe; comps += c
            if "NORMAL" in pr["attributes"]:
                n = acc(js, bin_, pr["attributes"]["NORMAL"]); badn += int((abs(np.linalg.norm(n, axis=1) - 1) > 0.01).sum())
            if "TEXCOORD_0" in pr["attributes"]:
                uv = acc(js, bin_, pr["attributes"]["TEXCOORD_0"]).astype(float); uvbad += int(((uv < -1e-4) | (uv > 1 + 1e-4)).sum())
            if "WEIGHTS_0" in pr["attributes"]:
                w = acc(js, bin_, pr["attributes"]["WEIGHTS_0"]).astype(float); infl = max(infl, int((w > 1e-4).sum(1).max()))
    allv = np.vstack(allp); lo, hi = allv.min(0), allv.max(0); ext = hi - lo
    r.update({"triangles": tri, "materials": len(js.get("materials", [])), "closed_components": comps, "open_edges": open_edges, "bbox_min": lo.round(3).tolist(), "bbox_max": hi.round(3).tolist(), "extent": ext.round(3).tolist(), "max_influences": infl})
    C = r["checks"]
    C["triangles_within_budget"] = tri <= P["max_triangles"]
    C["materials_within_limit"] = len(js.get("materials", [])) <= P["max_materials_per_mesh"]
    C["watertight"] = open_edges == 0
    C["no_degenerate_triangles"] = degen == 0
    C["normals_unit_length"] = badn == 0
    C["uvs_in_0_1"] = uvbad == 0
    C["skin_influences_le_4"] = infl <= P["max_influences"]
    C["feet_on_ground_origin"] = abs(float(lo[1])) <= P["ground_origin_tolerance"]
    C["extent_sane"] = float(ext.max()) <= P["max_extent_studs"] and not nanbad
    if "TEXCOORD_0" not in str(js): r["notes"].append("no UVs: fine for flat/vertex-colour/Neon styles, but a textured material needs a 0-1 UV set")
    r["notes"].append("Not checked: Studio import, collision, scale feel, in-game look.")
    r["pass"] = all(C.values()); return r

if __name__ == "__main__":
    prof = None
    if "--profile" in sys.argv: prof = json.load(open(sys.argv[sys.argv.index("--profile") + 1]))
    res = audit(sys.argv[1], prof); print(json.dumps(res, indent=1))
    if "--json" in sys.argv: json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    sys.exit(0 if res["pass"] else 1)
