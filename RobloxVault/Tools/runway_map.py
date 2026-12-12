#!/usr/bin/env python3
"""Runway biome map generator (long central lane, glowing edge strips, checker side floors, stepped skyline walls, rule-placed props).
Derived from the user's Jotunheim references: see Styles/Style - Runway biome map.md.
  python3 Tools/runway_map.py <outdir> [--theme frost|pine|ember|grass|brick|candy|night|redlime] [--lane flat|checker] [--length 640] [--seed N]
Outputs: layout.json (every prop with kind, position, scale, yaw), plan.png (top-down), build_runway.luau (builds everything from Parts; UNVERIFIED in Studio).
Rules checked: runway and edge strips clear of props, minimum spacing per prop class, density per 100 studs in range, left/right balance, a landmark at least every 160 studs, part-count budget.
Repair: props that break a rule are re-rolled up to 40 times, then dropped and counted."""
import argparse, json, os, math
import numpy as np
THEMES = {
 "frost": {"runway": "#e9f1fb", "edge": "#63e6ff", "tileA": "#3f5fae", "tileB": "#2f4c96", "wall": "#3a57a8", "wallTop": "#f2f7ff", "fog": "#7fa3e6",
           "props": {"ice_spire": .22, "dead_tree": .2, "snow_rock": .26, "crystal": .14, "rune_pillar": .1, "snow_mound": .08}, "landmark": "rune_pillar"},
 "pine":  {"runway": "#e9f1fb", "edge": "#63e6ff", "tileA": "#44598f", "tileB": "#35487a", "wall": "#2f3f70", "wallTop": "#f2f7ff", "fog": "#8fb0e8",
           "props": {"pine": .46, "snow_rock": .2, "brazier": .12, "snow_mound": .1, "watchtower": .04, "crystal": .08}, "landmark": "watchtower"},
 "ember": {"runway": "#2a2424", "edge": "#ff8a3d", "tileA": "#4a2d2a", "tileB": "#3a2321", "wall": "#2c1f1f", "wallTop": "#6b3a2a", "fog": "#c05a3a",
           "props": {"ember_spire": .25, "ash_tree": .2, "basalt": .3, "brazier": .15, "lava_crack": .1}, "landmark": "brazier"},
 "grass": {"runway": "#7ccf4a", "edge": "#fff3a8", "tileA": "#8ddb55", "tileB": "#7ccf4a", "wall": "#6b4a35", "wallTop": "#5fbf3d", "fog": "#bfe6ff", "lane": "flat",
           "props": {"pine": .4, "bush": .2, "flower": .15, "log": .1, "grass_rock": .15}, "landmark": "watchtower"},
 "brick": {"runway": "#f4a3b8", "edge": "#ffffff", "tileA": "#e8788f", "tileB": "#f4a3b8", "wall": "#b5524a", "wallTop": "#e8c9a0", "fog": "#f7d7c4", "lane": "checker",
           "props": {"lamp": .25, "bush": .2, "crate": .2, "flower": .2, "autumn_tree": .15}, "landmark": "watchtower"},
 "candy": {"runway": "#8a5cc8", "edge": "#ffd1ec", "tileA": "#9a6ad8", "tileB": "#7a4cb8", "wall": "#e8456b", "wallTop": "#ffffff", "fog": "#f9c8ee", "lane": "checker",
           "props": {"lollipop": .3, "cupcake": .22, "candy_cane": .2, "gumdrop": .2, "donut": .08}, "landmark": "lollipop_tower"},
 "night": {"runway": "#1d2b2a", "edge": "#7dff5a", "tileA": "#1f3a2c", "tileB": "#183024", "wall": "#10201a", "wallTop": "#2c5a3a", "fog": "#0b1a18", "lane": "flat",
           "props": {"dead_tree": .3, "mushroom": .25, "firefly_jar": .2, "bush": .15, "grass_rock": .1}, "landmark": "firefly_jar"},
 "redlime": {"runway": "#c63a3a", "edge": "#ffffff", "tileA": "#a6e22e", "tileB": "#8cc81f", "wall": "#b02a2a", "wallTop": "#e8e8e8", "fog": "#ffd9d9", "lane": "flat",
           "props": {"bunny": .25, "berry_bush": .3, "flower": .2, "crate": .15, "lamp": .1}, "landmark": "lamp"}}
THEMES = {k: dict(v, lane=v.get('lane','checker')) for k, v in THEMES.items()}
CLASS = {  # footprint radius (studs), height, min spacing to same kind, colour for the plan
 "ice_spire": (4, 26, 14, "#8fd0ff"), "dead_tree": (2, 14, 9, "#27314f"), "snow_rock": (4, 5, 8, "#c7d6ee"), "crystal": (2.5, 9, 10, "#7ff3ff"), "rune_pillar": (3, 30, 60, "#63e6ff"),
 "snow_mound": (5, 2, 10, "#ffffff"), "pine": (4, 22, 9, "#2f6b4f"), "brazier": (2.5, 9, 28, "#ff9a3d"), "watchtower": (5, 34, 120, "#7a4a3a"),
 "ember_spire": (4, 24, 14, "#ff6a2e"), "ash_tree": (2, 14, 9, "#1b1515"), "basalt": (4, 6, 8, "#3b3232"), "lava_crack": (4, .4, 16, "#ffb347"),
 "bush": (3, 3, 8, "#3f9b3a"), "flower": (1.5, 1.5, 6, "#ff8ac2"), "log": (3, 2.5, 14, "#7a4a30"), "grass_rock": (3.5, 4, 9, "#8c9a8a"), "lamp": (1.2, 16, 40, "#ffe08a"), "crate": (2.5, 5, 10, "#b07a45"),
 "autumn_tree": (3.5, 20, 12, "#e0782e"), "lollipop": (2, 18, 12, "#ff5fa8"), "cupcake": (3, 8, 12, "#ffb3d9"), "candy_cane": (1.5, 16, 12, "#ffffff"), "gumdrop": (2.5, 5, 9, "#7be08a"), "donut": (4, 4, 20, "#e89a5a"),
 "lollipop_tower": (4, 40, 120, "#ff5fa8"), "mushroom": (2.5, 7, 10, "#6bd6a0"), "firefly_jar": (1.5, 10, 36, "#d9ff6a"), "bunny": (2, 4, 18, "#ffffff"), "berry_bush": (3, 3.5, 8, "#2f8a3a")}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--theme", default="frost", choices=list(THEMES)); ap.add_argument("--length", type=float, default=640)
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--lane", choices=["flat", "checker"], default=None); ap.add_argument("--runway", type=float, default=40); ap.add_argument("--side", type=float, default=36); ap.add_argument("--density", type=float, default=7.0)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True); rng = np.random.default_rng(a.seed); T = THEMES[a.theme]; lane = a.lane or T["lane"]
    half = a.runway / 2; edge = 3.0; x0 = half + edge; x1 = x0 + a.side          # side floor spans |x| in [x0, x1]; terraces beyond
    kinds = list(T["props"]); w = np.array([T["props"][k] for k in kinds]); w /= w.sum()
    props = []; dropped = 0; target = int(a.length / 100 * a.density * 2)
    # landmarks first, alternating sides, evenly spaced
    for i, z in enumerate(np.arange(60, a.length - 30, 150)):
        s = 1 if i % 2 == 0 else -1; props.append({"kind": T["landmark"], "x": round(s * (x0 + a.side * .55), 1), "z": round(float(z), 1), "scale": 1.3, "yaw": 0, "landmark": True})
    def ok(k, x, z):
        r = CLASS[k][0]
        if abs(x) - r < x0 + 1.5 or abs(x) + r > x1 + 22: return False
        for p in props:
            d = math.hypot(p["x"] - x, p["z"] - z); need = CLASS[k][0] + CLASS[p["kind"]][0] + 1.5
            if p["kind"] == k: need = max(need, CLASS[k][2])
            if d < need: return False
        return True
    for n in range(target):
        placed = False
        for _ in range(40):
            k = kinds[rng.choice(len(kinds), p=w)]; s = 1 if n % 2 == 0 else -1
            # cluster: bias toward the outer half of the side floor so the lane edge stays open
            x = s * (x0 + 4 + (a.side + 14) * rng.beta(2.2, 1.6)); z = rng.uniform(8, a.length - 8)
            if ok(k, x, z):
                props.append({"kind": k, "x": round(float(x), 1), "z": round(float(z), 1), "scale": round(float(rng.uniform(.8, 1.35)), 2), "yaw": int(rng.integers(0, 360))}); placed = True; break
        dropped += not placed
    # stepped skyline columns behind the side floor
    cols = []
    for s in (-1, 1):
        z = 0
        while z < a.length:
            wz = float(rng.choice([12, 16, 20, 24])); tier = int(rng.integers(0, 3)); h = float(rng.choice([18, 26, 34, 44, 56])) + tier * 6
            cols.append({"side": s, "z": z, "w": wz, "h": h, "depth": 16 + tier * 10}); z += wz
    left = sum(1 for p in props if p["x"] < 0); right = len(props) - left
    lm = sorted(p["z"] for p in props if p.get("landmark")); gaps = np.diff([0] + lm + [a.length]).max() if lm else a.length
    ntiles = int(a.length // 8) * int(a.side // 12) * 2; est_parts = 3 + ntiles + len(cols) * 2 + sum({"pine": 5, "watchtower": 9, "rune_pillar": 4}.get(p["kind"], 3) for p in props)
    dens = len(props) / (a.length / 100)
    checks = {"runway_clear": all(abs(p["x"]) - CLASS[p["kind"]][0] >= x0 for p in props), "density_in_range": 8 <= dens <= 24, "left_right_balanced": abs(left - right) <= max(4, .2 * len(props)),
              "landmark_gap_le_170": float(gaps) <= 170, "part_budget_le_6000": est_parts <= 6000, "few_dropped": dropped <= .15 * target}
    res = {"theme": a.theme, "seed": a.seed, "length": a.length, "runway_width": a.runway, "props": len(props), "props_per_100_studs": round(dens, 1), "left": left, "right": right,
           "dropped_after_rerolls": dropped, "max_landmark_gap": round(float(gaps), 1), "estimated_parts": est_parts, "checks": {k: bool(v) for k, v in checks.items()}}
    res["pass"] = all(res["checks"].values()); res["built_in_studio"] = False
    json.dump({**res, "colors": T, "items": props, "skyline": cols}, open(os.path.join(a.outdir, "layout.json"), "w"), indent=0)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(figsize=(16, 16 * (2 * x1 + 90) / a.length + .8), facecolor="#0b1020"); ax.set_facecolor(T["fog"])
    for s in (-1, 1):
        for i in range(int(a.length // 8)):
            for j in range(int(a.side // 12)):
                ax.add_patch(Rectangle((i * 8, s * (x0 + j * 12) - (12 if s < 0 else 0)), 8, 12, color=T["tileA"] if (i + j) % 2 == 0 else T["tileB"], lw=0))
        ax.add_patch(Rectangle((0, s * half - (edge if s < 0 else 0)), a.length, edge, color=T["edge"], lw=0))
    ax.add_patch(Rectangle((0, -half), a.length, a.runway, color=T["runway"], lw=0))
    if lane == "checker":
        for i in range(int(a.length // 8)):
            for j in range(int(a.runway // 10)):
                if (i + j) % 2: ax.add_patch(Rectangle((i * 8, -half + j * 10), 8, 10, color=T["tileA"], lw=0))
    for c in cols: ax.add_patch(Rectangle((c["z"], c["side"] * x1 - (c["depth"] if c["side"] < 0 else 0)), c["w"], c["depth"], facecolor=T["wall"], edgecolor=T["wallTop"], lw=.6, alpha=.55 + c["h"] / 160))
    for p in props:
        r, h, _, col = CLASS[p["kind"]]; ax.add_patch(Circle((p["z"], p["x"]), r * p["scale"], color=col, ec="black", lw=.3, zorder=5))
        if p.get("landmark"): ax.text(p["z"], p["x"] + (9 if p["x"] > 0 else -9), "LANDMARK", color="white", fontsize=6, ha="center", va="center", zorder=6)
    ax.set_xlim(0, a.length); ax.set_ylim(-x1 - 45, x1 + 45); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"runway biome '{a.theme}' seed {a.seed}: {len(props)} props, {res['props_per_100_studs']}/100 studs, ~{est_parts} parts", color="white", fontsize=9)
    fig.savefig(os.path.join(a.outdir, "plan.png"), dpi=110, facecolor=fig.get_facecolor(), bbox_inches="tight"); plt.close(fig)
    L = [f"-- Generated by Tools/runway_map.py (theme {a.theme}, seed {a.seed}). UNVERIFIED in Studio. Run in the command bar of an empty place.",
         "local function hex(h) return Color3.fromHex(h) end",
         "local root = Instance.new('Folder'); root.Name = 'RunwayBiome'; root.Parent = workspace",
         "local function part(size, cf, color, material, parent) local p = Instance.new('Part'); p.Anchored = true; p.Size = size; p.CFrame = cf; p.Color = hex(color); p.Material = material or Enum.Material.SmoothPlastic; p.TopSurface = Enum.SurfaceType.Smooth; p.Parent = parent or root; return p end",
         f"local LEN, HALF, EDGE, SIDE = {a.length}, {half}, {edge}, {a.side}",
         f"part(Vector3.new(HALF * 2, 1, LEN), CFrame.new(0, -0.5, LEN / 2), '{T['runway']}')",
         f"for _, s in {{-1, 1}} do part(Vector3.new(EDGE, 1.2, LEN), CFrame.new(s * (HALF + EDGE / 2), -0.4, LEN / 2), '{T['edge']}', Enum.Material.Neon) end",
         ("for i = 0, LEN / 8 - 1 do for j = 0, " + str(int(a.runway // 10)) + " - 1 do if (i + j) % 2 == 1 then part(Vector3.new(10, 1.1, 8), CFrame.new(-HALF + 5 + j * 10, -0.45, i * 8 + 4), '" + T["tileA"] + "') end end end") if lane == "checker" else "-- flat lane",
         "local tiles = Instance.new('Folder'); tiles.Name = 'Tiles'; tiles.Parent = root",
         f"for _, s in {{-1, 1}} do for i = 0, LEN / 8 - 1 do for j = 0, SIDE / 12 - 1 do part(Vector3.new(12, 1, 8), CFrame.new(s * (HALF + EDGE + 6 + j * 12), -0.5, i * 8 + 4), ((i + j) % 2 == 0) and '{T['tileA']}' or '{T['tileB']}', nil, tiles) end end end",
         "local sky = Instance.new('Folder'); sky.Name = 'Skyline'; sky.Parent = root",
         "local SKY = {" + ",".join(f"{{{c['side']},{c['z']},{c['w']},{c['h']},{c['depth']}}}" for c in cols) + "}",
         f"for _, c in SKY do local x = c[1] * (HALF + EDGE + SIDE + c[5] / 2); part(Vector3.new(c[5], c[4], c[3]), CFrame.new(x, c[4] / 2 - 1, c[2] + c[3] / 2), '{T['wall']}', nil, sky); part(Vector3.new(c[5] + 1, 1.5, c[3] + 1), CFrame.new(x, c[4] - 0.25, c[2] + c[3] / 2), '{T['wallTop']}', nil, sky) end",
         "local B = {}  -- prop builders: replace each with a real model (Tools/voxel_forge.py props or kit meshes) and keep the same signature",
         "local function stack(m, cf, s, spec) for _, q in spec do part(Vector3.new(q[1], q[2], q[3]) * s, cf * CFrame.new(0, q[4] * s, 0) * CFrame.Angles(0, math.rad(q[7] or 0), 0), q[5], q[6], m) end end"]
    shapes = {"pine": "{{1.6,6,1.6,3,'#6b4a35'},{9,5,9,7,'#2f6b4f'},{6.5,5,6.5,11.5,'#2f6b4f',nil,45},{4,5,4,16,'#2f6b4f'},{4.4,0.8,4.4,18.6,'#f2f7ff',nil,45}}",
              "dead_tree": "{{1.2,10,1.2,5,'#27314f'},{0.7,5,0.7,10,'#27314f',nil,35},{4,0.6,0.6,9,'#27314f',nil,20}}", "ash_tree": "{{1.2,10,1.2,5,'#1b1515'},{4,0.6,0.6,9,'#1b1515',nil,20}}",
              "snow_rock": "{{6,4,5,2,'#9ab3dc',nil,20},{4,3,4,3.5,'#b9cdea',nil,50},{4.4,0.7,4.4,5.2,'#ffffff',nil,50}}", "basalt": "{{6,5,5,2.5,'#3b3232',nil,20},{4,4,4,4,'#2b2424',nil,50}}",
              "crystal": "{{2,8,2,4,'#7ff3ff',Enum.Material.Neon,15},{1.4,5,1.4,2.5,'#7ff3ff',Enum.Material.Neon,60}}", "ice_spire": "{{7,10,7,5,'#6fa8e8',nil,10},{5,10,5,13,'#8fd0ff',nil,30},{3,8,3,21,'#c8ecff',nil,50}}",
              "ember_spire": "{{7,10,7,5,'#3b3232',nil,10},{5,10,5,13,'#5a2a22',nil,30},{3,8,3,21,'#ff6a2e',Enum.Material.Neon,50}}", "rune_pillar": "{{5,26,5,13,'#27314f'},{5.4,2,5.4,27,'#f2f7ff'},{0.6,14,3,13,'#63e6ff',Enum.Material.Neon}}",
              "snow_mound": "{{9,1.6,7,0.8,'#ffffff',nil,25},{5,1.2,5,1.8,'#f2f7ff',nil,60}}", "brazier": "{{1,6,1,3,'#5a3a2a'},{3.5,1.2,3.5,6.4,'#3b2a22'},{2.4,2.6,2.4,8,'#ff9a3d',Enum.Material.Neon,45}}",
              "watchtower": "{{1,24,1,12,'#7a4a3a'},{9,1,9,24,'#5a3a2a'},{9,5,1,27,'#7a4a3a'},{10,1.2,10,30.5,'#f2f7ff'}}", "lava_crack": "{{7,0.3,1.4,0.1,'#ffb347',Enum.Material.Neon,30},{4,0.3,1,0.1,'#ff6a2e',Enum.Material.Neon,110}}"}

    shapes.update({"bush": "{{5,3,5,1.5,'#3f9b3a'},{3.5,2.4,3.5,3.8,'#4fb84a'}}", "flower": "{{0.3,1.6,0.3,0.8,'#3f9b3a'},{1.4,0.5,1.4,1.8,'#ff8ac2',nil,45}}", "log": "{{6,2.4,2.4,1.2,'#7a4a30',nil,20},{2.6,2.6,2.6,1.2,'#d9b27a',nil,20}}",
                   "grass_rock": "{{5,3.5,4,1.8,'#8c9a8a',nil,25},{3.4,2.6,3.4,3.6,'#a6b4a4',nil,50}}", "lamp": "{{0.6,14,0.6,7,'#3b3b44'},{2.2,2.2,2.2,14.8,'#ffe08a',Enum.Material.Neon}}", "crate": "{{4,4,4,2,'#b07a45',nil,15},{4.3,0.5,4.3,4.2,'#8a5a2e',nil,15}}",
                   "autumn_tree": "{{1.4,9,1.4,4.5,'#6b4a35'},{8,6,8,11,'#e0782e'},{5.5,5,5.5,16,'#f0a040',nil,45}}", "lollipop": "{{0.6,13,0.6,6.5,'#ffffff'},{6,6,1.2,16,'#ff5fa8',nil,0},{4,4,1.4,16,'#ffffff',nil,0}}",
                   "cupcake": "{{4.5,3.5,4.5,1.8,'#c98a5a'},{5,2.5,5,4.8,'#ffb3d9'},{2.6,2,2.6,6.6,'#ff5fa8'}}", "candy_cane": "{{1.2,12,1.2,6,'#ffffff'},{4,1.2,1.2,12.4,'#ff3d5e'},{1.3,1,1.3,3,'#ff3d5e'},{1.3,1,1.3,7,'#ff3d5e'}}",
                   "gumdrop": "{{4,4,4,2,'#7be08a'},{2.6,1.6,2.6,4.4,'#a6f2b0'}}", "donut": "{{8,2.4,8,1.2,'#e89a5a'},{8.4,0.8,8.4,2.6,'#ff8ac2'}}",
                   "lollipop_tower": "{{1.4,34,1.4,17,'#ffffff'},{14,14,2,36,'#ff5fa8'},{9,9,2.4,36,'#ffffff'},{4.5,4.5,2.8,36,'#ff5fa8'}}", "mushroom": "{{1.4,5,1.4,2.5,'#e8f2d8'},{6,2.5,6,6,'#6bd6a0',Enum.Material.Neon},{1.2,0.3,1.2,7.4,'#ffffff'}}",
                   "firefly_jar": "{{2.6,4,2.6,2,'#2c5a3a'},{1.8,2.6,1.8,4,'#d9ff6a',Enum.Material.Neon},{0.5,0.5,0.5,9,'#d9ff6a',Enum.Material.Neon}}", "bunny": "{{3,2.6,3.6,1.3,'#ffffff'},{2,2,2,3.4,'#ffffff'},{0.6,2.2,0.6,5.4,'#ffb3d9',nil,0}}",
                   "berry_bush": "{{5,3,5,1.5,'#2f8a3a'},{1,1,1,3.4,'#e8304f'},{1,1,1,2.6,'#e8304f',nil,40}}"})
    for k in sorted({p["kind"] for p in props}): L.append(f"B['{k}'] = function(m, cf, s) stack(m, cf, s, {shapes[k]}) end")
    L += ["local propsFolder = Instance.new('Folder'); propsFolder.Name = 'Props'; propsFolder.Parent = root",
          "local ITEMS = {" + ",".join(f"{{'{p['kind']}',{p['x']},{p['z']},{p['scale']},{p['yaw']}}}" for p in props) + "}",
          "for _, it in ITEMS do local m = Instance.new('Model'); m.Name = it[1]; m.Parent = propsFolder; B[it[1]](m, CFrame.new(it[2], 0, it[3]) * CFrame.Angles(0, math.rad(it[5]), 0), it[4]) end",
          "local spawn = Instance.new('SpawnLocation'); spawn.Anchored = true; spawn.Size = Vector3.new(8, 1, 8); spawn.CFrame = CFrame.new(0, 0.5, 6); spawn.Parent = root",
          f"local L = game:GetService('Lighting'); L.FogColor = hex('{T['fog']}'); L.FogStart = 180; L.FogEnd = 900; L.ClockTime = 15; L.Brightness = 2.2  -- starting values (mine), tune by eye"]
    open(os.path.join(a.outdir, "build_runway.luau"), "w").write("\n".join(L) + "\n"); print(json.dumps(res))

if __name__ == "__main__": main()
