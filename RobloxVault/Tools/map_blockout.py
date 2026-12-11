#!/usr/bin/env python3
"""Seeded playable blockout generator and verifier (grid based).
Usage: python3 Tools/map_blockout.py <cave|dungeon|arena> <outdir> [--seed N] [--w 64] [--h 48] [--cell 4] [--min-width-studs 8]
Outputs: layout.json (grid, spawn, goal, metrics, checks), overview.png (top-down), build_blockout.luau (Parts builder, unverified in Studio).
Checks: goal reachable from spawn, route length, passage clearance along the route (repairs by carving), dead-end count, connected floor ratio, landmark spacing.
Repair loop: if clearance fails, widen the route and recheck (recorded in `repairs`)."""
import argparse, json, os
from collections import deque
import numpy as np

def neighbors(h, w, y, x):
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w: yield ny, nx

def bfs(g, start):
    h, w = g.shape; d = -np.ones((h, w), int); d[start] = 0; q = deque([start])
    while q:
        y, x = q.popleft()
        for ny, nx in neighbors(h, w, y, x):
            if g[ny, nx] and d[ny, nx] < 0: d[ny, nx] = d[y, x] + 1; q.append((ny, nx))
    return d

def largest(g):
    h, w = g.shape; seen = np.zeros_like(g, bool); best = []
    for y in range(h):
        for x in range(w):
            if g[y, x] and not seen[y, x]:
                comp = []; q = deque([(y, x)]); seen[y, x] = True
                while q:
                    cy, cx = q.popleft(); comp.append((cy, cx))
                    for ny, nx in neighbors(h, w, cy, cx):
                        if g[ny, nx] and not seen[ny, nx]: seen[ny, nx] = True; q.append((ny, nx))
                if len(comp) > len(best): best = comp
    out = np.zeros_like(g, bool)
    for y, x in best: out[y, x] = True
    return out

def cave(h, w, rng, fill=0.46, steps=5):
    g = rng.random((h, w)) > fill
    g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = False
    for _ in range(steps):
        n = sum(np.roll(np.roll(~g, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
        g = np.where(n >= 5, False, np.where(n <= 3, True, g)); g[0, :] = g[-1, :] = g[:, 0] = g[:, -1] = False
    return largest(g)

def dungeon(h, w, rng, rooms=9):
    g = np.zeros((h, w), bool); rs = []
    for _ in range(rooms * 6):
        rw, rh = rng.integers(7, 14), rng.integers(6, 11); x, y = rng.integers(2, w - rw - 2), rng.integers(2, h - rh - 2)
        if all(x + rw + 2 < a or a + aw + 2 < x or y + rh + 2 < b or b + ah + 2 < y for a, b, aw, ah in rs):
            rs.append((x, y, rw, rh)); g[y:y + rh, x:x + rw] = True
        if len(rs) >= rooms: break
    rs.sort()
    for (x1, y1, w1, h1), (x2, y2, w2, h2) in zip(rs, rs[1:]):
        cx1, cy1, cx2, cy2 = x1 + w1 // 2, y1 + h1 // 2, x2 + w2 // 2, y2 + h2 // 2
        g[cy1 - 1:cy1 + 2, min(cx1, cx2):max(cx1, cx2) + 1] = True; g[min(cy1, cy2):max(cy1, cy2) + 1, cx2 - 1:cx2 + 2] = True
    return g

def arena(h, w, rng):
    g = np.zeros((h, w), bool); cy, cx = h // 2, w // 2; yy, xx = np.ogrid[:h, :w]
    g[((yy - cy) / (h * .42)) ** 2 + ((xx - cx) / (w * .42)) ** 2 <= 1] = True
    for _ in range(8):
        r = rng.integers(2, 4); py, px = rng.integers(cy - h // 4, cy + h // 4), rng.integers(cx - w // 4, cx + w // 4)
        if abs(py - cy) + abs(px - cx) > 6: g[py - r:py + r, px - r:px + r] = False  # pillars / cover
    return largest(g)

def path_between(g, a, b, cl=None, need=0):
    """Cheapest route; cells with clearance below `need` cost extra so the route prefers wide passages."""
    import heapq
    h, w = g.shape; dist = {a: 0.0}; prev = {}; pq = [(0.0, a)]
    while pq:
        c, u = heapq.heappop(pq)
        if u == b: break
        if c > dist.get(u, 1e18): continue
        for v in neighbors(h, w, *u):
            if not g[v]: continue
            pen = 0.0 if cl is None else max(0, need - int(cl[v])) * 8.0
            nc = c + 1 + pen
            if nc < dist.get(v, 1e18): dist[v] = nc; prev[v] = u; heapq.heappush(pq, (nc, v))
    if b not in dist: return None
    path = [b]
    while path[-1] != a: path.append(prev[path[-1]])
    return path[::-1]

def clearance(g):
    """Chebyshev distance to nearest wall, in cells."""
    h, w = g.shape; d = np.full((h, w), 99, int); q = deque()
    for y in range(h):
        for x in range(w):
            if not g[y, x]: d[y, x] = 0; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and d[ny, nx] > d[y, x] + 1: d[ny, nx] = d[y, x] + 1; q.append((ny, nx))
    return d

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("kind", choices=["cave", "dungeon", "arena"]); ap.add_argument("outdir")
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--w", type=int, default=64); ap.add_argument("--h", type=int, default=48)
    ap.add_argument("--cell", type=float, default=4.0); ap.add_argument("--min-width-studs", type=float, default=8.0)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True); rng = np.random.default_rng(a.seed)
    for attempt in range(30):
        g = {"cave": cave, "dungeon": dungeon, "arena": arena}[a.kind](a.h, a.w, rng)
        if g.sum() > a.h * a.w * .2: break
    ys, xs = np.where(g); spawn = (int(ys[np.argmin(xs + ys)]), int(xs[np.argmin(xs + ys)]))
    d = bfs(g, spawn); goal = tuple(int(v) for v in np.unravel_index(np.argmax(d), d.shape))
    need = int(np.ceil(a.min_width_studs / a.cell / 2 + .5))  # cells of clearance radius to fit the width (centre cell counts 1)
    repairs = []; path = path_between(g, spawn, goal, clearance(g), need)
    for rep in range(6):
        cl = clearance(g); worst = min(int(cl[p]) for p in path)
        if worst >= need: break
        for (y, x) in path:
            for dy in range(-need + 1, need):
                for dx in range(-need + 1, need):
                    ny, nx = y + dy, x + dx
                    if 1 <= ny < a.h - 1 and 1 <= nx < a.w - 1: g[ny, nx] = True
        repairs.append(f"carved route to clearance {need} cells (pass {rep + 1}, worst was {worst})")
        d = bfs(g, spawn); path = path_between(g, spawn, goal, clearance(g), need)
    cl = clearance(g); worst = min(int(cl[p]) for p in path)
    dead = 0
    for y, x in zip(*np.where(g)):
        if sum(g[ny, nx] for ny, nx in neighbors(a.h, a.w, y, x)) == 1: dead += 1
    # landmarks: three points spaced along the route
    landmarks = [path[int(len(path) * f)] for f in (.25, .5, .75)]
    ls = [abs(p[0] - q[0]) + abs(p[1] - q[1]) for i, p in enumerate(landmarks) for q in landmarks[i + 1:]]
    res = {"kind": a.kind, "seed": a.seed, "cell_studs": a.cell, "size_cells": [a.h, a.w], "size_studs": [a.h * a.cell, a.w * a.cell],
           "spawn": spawn, "goal": goal, "route_cells": len(path), "route_studs": round(len(path) * a.cell, 1),
           "floor_cells": int(g.sum()), "floor_ratio": round(float(g.sum()) / (a.h * a.w), 3), "dead_end_cells": dead,
           "route_min_clearance_cells": worst, "required_clearance_cells": need, "landmarks": landmarks, "repairs": repairs,
           "checks": {"goal_reachable": bool(d[goal] >= 0), "route_long_enough": len(path) >= 0.4 * max(a.h, a.w),
                      "route_passage_fits_player": worst >= need, "floor_ratio_in_range": bool(.15 <= g.sum() / (a.h * a.w) <= .8),
                      "landmarks_spaced": bool(min(ls) >= 6)}}
    res["pass"] = all(res["checks"].values()); res["grid"] = ["".join("." if v else "#" for v in row) for row in g]
    json.dump(res, open(os.path.join(a.outdir, "layout.json"), "w"), indent=0)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 9 * a.h / a.w), facecolor="#0b1020"); ax.imshow(g, cmap="bone", vmin=-.3, vmax=1.2, origin="upper")
    ax.plot([p[1] for p in path], [p[0] for p in path], color="#00e5ff", lw=1.2, label="shortest route")
    ax.scatter(spawn[1], spawn[0], c="lime", s=60, label="spawn", zorder=5); ax.scatter(goal[1], goal[0], c="red", s=60, label="goal", zorder=5)
    for p in landmarks: ax.scatter(p[1], p[0], marker="*", c="gold", s=90, zorder=5)
    ax.legend(loc="upper right", fontsize=7); ax.set_title(f"{a.kind} seed {a.seed}  {a.w * a.cell:.0f}x{a.h * a.cell:.0f} studs  route {res['route_studs']} studs", color="white", fontsize=9); ax.axis("off")
    fig.savefig(os.path.join(a.outdir, "overview.png"), dpi=100, facecolor=fig.get_facecolor(), bbox_inches="tight")
    luau = f'''-- Generated by Tools/map_blockout.py ({a.kind}, seed {a.seed}). UNVERIFIED in Studio. Run in the command bar or a Script in an empty place.
local CELL, WALL_H = {a.cell}, 16
local GRID = {json.dumps(res["grid"])}
local folder = Instance.new("Folder"); folder.Name = "Blockout_{a.kind}_{a.seed}"; folder.Parent = workspace
local floor = Instance.new("Part"); floor.Anchored = true; floor.Name = "Floor"; floor.Material = Enum.Material.Slate; floor.Color = Color3.fromRGB(60, 62, 70)
floor.Size = Vector3.new(#GRID[1] * CELL, 1, #GRID * CELL); floor.Position = Vector3.new(#GRID[1] * CELL / 2, -0.5, #GRID * CELL / 2); floor.Parent = folder
for z, row in ipairs(GRID) do
\tlocal x = 1
\twhile x <= #row do
\t\tif row:sub(x, x) == "#" then
\t\t\tlocal x2 = x
\t\t\twhile x2 < #row and row:sub(x2 + 1, x2 + 1) == "#" do x2 += 1 end
\t\t\tlocal wall = Instance.new("Part"); wall.Anchored = true; wall.Material = Enum.Material.Rock; wall.Color = Color3.fromRGB(38, 40, 48)
\t\t\twall.Size = Vector3.new((x2 - x + 1) * CELL, WALL_H, CELL)
\t\t\twall.Position = Vector3.new(((x - 1 + x2) / 2) * CELL, WALL_H / 2, (z - 0.5) * CELL); wall.Parent = folder
\t\t\tx = x2 + 1
\t\telse x += 1 end
\tend
end
local spawn = Instance.new("SpawnLocation"); spawn.Anchored = true; spawn.Position = Vector3.new({(spawn[1] + .5) * a.cell if False else (spawn[1] + 0.5) * a.cell}, 1, {(spawn[0] + 0.5) * a.cell}); spawn.Position = Vector3.new({(spawn[1] + 0.5) * a.cell}, 1, {(spawn[0] + 0.5) * a.cell}); spawn.Parent = folder
local goal = Instance.new("Part"); goal.Name = "Goal"; goal.Anchored = true; goal.Material = Enum.Material.Neon; goal.Color = Color3.fromRGB(255, 80, 80)
goal.Size = Vector3.new(4, 8, 4); goal.Position = Vector3.new({(goal[1] + 0.5) * a.cell}, 4, {(goal[0] + 0.5) * a.cell}); goal.Parent = folder
'''
    open(os.path.join(a.outdir, "build_blockout.luau"), "w").write(luau)
    print(json.dumps({k: res[k] for k in ("kind", "route_studs", "route_min_clearance_cells", "required_clearance_cells", "repairs", "checks", "pass")}))

if __name__ == "__main__":
    main()
