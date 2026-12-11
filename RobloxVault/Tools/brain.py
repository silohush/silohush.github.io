#!/usr/bin/env python3
"""Configure the vault to look like a brain.
Outputs: .obsidian/{app,appearance,core-plugins,graph}.json, .obsidian/snippets/brain.css,
         `Brain Map.canvas` (notes placed inside a brain silhouette, links drawn as neurons),
         `Brain Preview.png` (rendering of the same layout; what the canvas is meant to look like).
Also tags every note with `brain/<lobe>` so graph colour groups work with a plain tag query.
Usage: python3 Tools/brain.py [--no-tags] [--seed N]
Honest limits: Obsidian is not installed where this was written, so the .obsidian files and the CSS are unverified in the app.
Obsidian's graph view is force-directed and cannot pin nodes, so only the Canvas (and the PNG) have an exact brain silhouette."""
import os, re, sys, json, random, math
import numpy as np
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".obsidian", ".git", ".claude", "_template", "node_modules"}
SEED = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 11

LOBES = {  # name: (hex colour, label, role)
    "frontal":    ("#7c5cff", "FRONTAL  planning", "gameplay, process, benchmarks"),
    "parietal":   ("#4d7bff", "PARIETAL  space", "3D, world"),
    "occipital":  ("#36d6ff", "OCCIPITAL  vision", "UI, VFX, styles"),
    "temporal":   ("#e04dff", "TEMPORAL  memory", "audio, references, research, lessons"),
    "cerebellum": ("#ff7a45", "CEREBELLUM  timing", "animation"),
    "stem":       ("#f2efff", "STEM  core", "home, tools, projects"),
}
REGION2LOBE = {"gameplay": "frontal", "process": "frontal", "benchmarks": "frontal", "3d": "parietal", "world": "parietal", "ui": "occipital", "vfx": "occipital", "styles": "occipital",
               "audio": "temporal", "references": "temporal", "animation": "cerebellum", "core": "stem", "projects": "stem", "tools": "stem"}
TYPE2LOBE = {"ledger": "temporal", "sources": "temporal", "log": "temporal", "research": "temporal", "compatibility": "stem"}

# ---------- silhouette (side view, facing left; x 0..100, y -14..62) ----------
CEREBRUM = [(3, 27), (6, 36), (13, 46), (24, 54), (38, 59), (54, 61), (69, 59), (82, 53), (92, 44), (97, 33), (96, 23), (90, 15), (80, 11), (70, 10), (62, 8), (52, 4), (42, 2),
            (33, 5), (30, 11), (25, 14), (17, 16), (9, 19)]
CEREBELLUM = [(72, 9), (78, 4), (88, 2), (96, 6), (97, 12), (90, 15), (80, 11)]
STEM = [(58, 7), (62, 1), (66, -7), (68, -14), (75, -14), (76, -5), (74, 4), (70, 9)]

def catmull(pts, n=18):
    P = np.array(pts, float); out = []
    for i in range(len(P)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)

from matplotlib.path import Path
POLY = {"cerebrum": catmull(CEREBRUM), "cerebellum": catmull(CEREBELLUM, 10), "stem": catmull(STEM, 10)}
PATH = {k: Path(v) for k, v in POLY.items()}

def lobe_of_point(x, y):
    if PATH["stem"].contains_point((x, y)): return "stem"
    if PATH["cerebellum"].contains_point((x, y)) and not PATH["cerebrum"].contains_point((x, y)): return "cerebellum"
    if not PATH["cerebrum"].contains_point((x, y)): return None
    if x < 37: return "frontal"
    if y < 27 and x < 74: return "temporal"
    if x >= 70: return "occipital"
    return "parietal"

def inside_lobe(x, y, lobe, margin=0.0):
    if lobe_of_point(x, y) != lobe: return False
    return True

# ---------- notes ----------
def scan():
    notes = {}
    for root, dirs, files in os.walk(V):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if not f.endswith(".md") or f == "CLAUDE.md": continue
            p = os.path.join(root, f); t = open(p, encoding="utf-8").read(); stem = f[:-3]
            m = re.match(r"^---\n(.*?)\n---\n", t, re.S); fm = m.group(1) if m else ""
            g = lambda k: (re.search(rf"^{k}:\s*(.+)$", fm, re.M) or [0, ""])[1].strip().strip('"')
            region, typ = g("region"), g("type")
            rel = os.path.relpath(p, V)
            if not region:
                region = {"Knowledge/Animation": "animation", "Knowledge/VFX": "vfx", "Knowledge/UI": "ui", "Knowledge/3D": "3d", "Knowledge/Audio": "audio", "Knowledge/World": "world", "Knowledge/Gameplay": "gameplay"}.get(os.path.dirname(rel), "core")
            lobe = TYPE2LOBE.get(typ) or REGION2LOBE.get(region, "stem")
            body = re.sub(r"```.*?```", "", t, flags=re.S)
            links = {os.path.basename(x.strip()) for x in re.findall(r"\[\[([^\]|#]+)", body)}
            notes[stem] = {"path": p, "rel": rel, "lobe": lobe, "links": links, "type": typ}
    return notes

def tag_notes(notes):
    for stem, n in notes.items():
        t = open(n["path"], encoding="utf-8").read(); tag = f"brain/{n['lobe']}"
        m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
        if not m: continue
        fm = m.group(1)
        if re.search(r"brain/\w+", fm):
            fm2 = re.sub(r"brain/\w+", tag, fm)
        elif re.search(r"^tags:\s*\[(.*)\]\s*$", fm, re.M):
            fm2 = re.sub(r"^tags:\s*\[(.*)\]\s*$", lambda mm: "tags: [" + (mm.group(1).strip() + ", " if mm.group(1).strip() else "") + tag + "]", fm, flags=re.M)
        elif re.search(r"^tags:\s*$", fm, re.M):
            fm2 = re.sub(r"^tags:\s*$", f"tags:\n  - {tag}", fm, flags=re.M)
        else:
            fm2 = fm + f"\ntags: [{tag}]"
        if fm2 != fm: open(n["path"], "w", encoding="utf-8").write(t.replace(fm, fm2, 1))

# ---------- layout ----------
CARD_W, CARD_H, S = 230, 64, 70  # canvas px; px per unit
def place(notes, rng):
    by = {}
    for s, n in notes.items(): by.setdefault(n["lobe"], []).append(s)
    pos = {}; placed = []
    bounds = {"frontal": (0, 40, 8, 62), "parietal": (36, 76, 26, 62), "occipital": (68, 98, 12, 56), "temporal": (24, 76, 0, 30), "cerebellum": (70, 98, 0, 16), "stem": (56, 78, -15, 10)}
    # hubs near their lobe centre first
    for lobe, names in by.items():
        names.sort(key=lambda s: -len(notes[s]["links"]))
        x0, x1, y0, y1 = bounds[lobe]; scale = 1.0
        for s in names:
            ok = False
            for attempt in range(6000):
                if attempt and attempt % 1500 == 0: scale *= .85
                x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
                if not inside_lobe(x, y, lobe): continue
                # keep cards fully inside the silhouette: test the card corners
                hw, hh = CARD_W / S / 2, CARD_H / S / 2
                if not all(lobe_of_point(x + dx, y + dy) is not None for dx in (-hw, hw) for dy in (-hh, hh)): continue
                if all(abs(x - px) * S >= (CARD_W + 26) * scale or abs(y - py) * S >= (CARD_H + 22) * scale for px, py in placed):
                    pos[s] = (x, y); placed.append((x, y)); ok = True; break
            if not ok: raise SystemExit(f"could not place {s} in {lobe}")
    return pos

def canvas(notes, pos):
    nodes, edges, ids = [], [], {}
    for i, (s, (x, y)) in enumerate(sorted(pos.items())):
        col = LOBES[notes[s]["lobe"]][0]; nid = f"n{i}"; ids[s] = nid
        nodes.append({"id": nid, "type": "file", "file": notes[s]["rel"].replace(os.sep, "/"), "x": int(x * S - CARD_W / 2), "y": int(-y * S - CARD_H / 2), "width": CARD_W, "height": CARD_H, "color": col})
    for lobe, (c, label, role) in LOBES.items():
        pts = np.array([pos[s] for s in pos if notes[s]["lobe"] == lobe]); cx, cy = pts.mean(0)
        nodes.append({"id": f"lbl_{lobe}", "type": "text", "text": f"## {label}\n{role}", "x": int(cx * S - 190), "y": int(-(pts[:, 1].max() + 4.2) * S - 40), "width": 380, "height": 80, "color": c})
    seen = set(); k = 0
    for s, n in notes.items():
        for t in n["links"]:
            if t in pos and t != s and (min(s, t), max(s, t)) not in seen:
                seen.add((min(s, t), max(s, t)))
                (x1, y1), (x2, y2) = pos[s], pos[t]; dx, dy = x2 - x1, y2 - y1
                if abs(dx) * 0.4 > abs(dy): fs, ts = ("right", "left") if dx > 0 else ("left", "right")
                else: fs, ts = ("top", "bottom") if dy > 0 else ("bottom", "top")
                edges.append({"id": f"e{k}", "fromNode": ids[s], "toNode": ids[t], "fromSide": fs, "toSide": ts, "color": LOBES[n["lobe"]][0], "toEnd": "none"}); k += 1
    return {"nodes": nodes, "edges": edges}

# ---------- Obsidian config ----------
def rgbint(h): return int(h.lstrip("#"), 16)
def write_config():
    o = os.path.join(V, ".obsidian"); os.makedirs(os.path.join(o, "snippets"), exist_ok=True)
    def J(n, d): json.dump(d, open(os.path.join(o, n), "w"), indent=2)
    J("app.json", {"alwaysUpdateLinks": True, "showFrontmatter": True, "newFileLocation": "folder", "newFileFolderPath": "Projects", "useMarkdownLinks": False, "propertiesInDocument": "visible"})
    J("appearance.json", {"theme": "obsidian", "cssTheme": "", "enabledCssSnippets": ["brain"], "accentColor": "#7c5cff", "baseFontSize": 16})
    J("core-plugins.json", ["file-explorer", "global-search", "switcher", "graph", "backlink", "canvas", "outgoing-link", "tag-pane", "properties", "page-preview", "command-palette", "outline", "word-count", "file-recovery"])
    J("graph.json", {"collapse-filter": True, "search": "-path:Projects/_template", "showTags": False, "showAttachments": False, "hideUnresolved": False, "showOrphans": True,
        "collapse-color-groups": False,
        "colorGroups": [{"query": f"tag:#brain/{l}", "color": {"a": 1, "rgb": rgbint(c)}} for l, (c, _, _) in LOBES.items()],
        "collapse-display": False, "showArrow": False, "textFadeMultiplier": -1.2, "nodeSizeMultiplier": 1.35, "lineSizeMultiplier": 0.55,
        "collapse-forces": False, "centerStrength": 0.62, "repelStrength": 14, "linkStrength": 1, "linkDistance": 140, "scale": 0.55, "close": False})
    css = """/* Brain look. Written by Tools/brain.py. UNVERIFIED in Obsidian (not installed where it was written). Toggle: Settings > Appearance > CSS snippets > brain. */
.theme-dark {
  --graph-line: rgba(130, 110, 255, 0.35);
  --graph-node: #9a8aff;
  --graph-node-focused: #ffffff;
  --graph-node-tag: #36d6ff;
  --graph-node-attachment: #ff7a45;
  --graph-node-unresolved: rgba(255, 255, 255, 0.25);
  --graph-text: #c9c2ff;
}
.workspace-leaf-content[data-type="graph"] .view-content {
  background: radial-gradient(ellipse at 50% 48%, #1b1040 0%, #0a0618 52%, #000000 100%);
}
.workspace-leaf-content[data-type="graph"] canvas {
  filter: saturate(1.35) drop-shadow(0 0 5px rgba(150, 120, 255, 0.85));
}
.workspace-leaf-content[data-type="canvas"] .canvas-wrapper { background: radial-gradient(ellipse at 50% 48%, #190d3a 0%, #09051a 55%, #000 100%); }
.workspace-leaf-content[data-type="canvas"] .canvas-node-container { box-shadow: 0 0 14px 1px var(--canvas-color, rgba(124, 92, 255, .6)); border-radius: 10px; }
.workspace-leaf-content[data-type="canvas"] .canvas-edges path { filter: drop-shadow(0 0 3px currentColor); stroke-width: 2px; }
"""
    open(os.path.join(o, "snippets", "brain.css"), "w").write(css)

# ---------- preview render ----------
def render(notes, pos, edges_pairs, out):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    rng = np.random.default_rng(SEED); fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="black"); ax = fig.add_axes([0, 0, 1, 1], facecolor="black")
    ax.set_xlim(-8, 108); ax.set_ylim(-20, 72); ax.set_aspect("equal"); ax.axis("off")
    cer = POLY["cerebrum"]
    # body glow: many faint nodes sampled inside the silhouette (neuron cloud)
    cloud = []
    allp = np.vstack([POLY["cerebrum"], POLY["cerebellum"], POLY["stem"]]); 
    while len(cloud) < 5200:
        x, y = rng.uniform(0, 100), rng.uniform(-14, 62); l = lobe_of_point(x, y)
        if l: cloud.append((x, y, l))
    cx = np.array([c[0] for c in cloud]); cy = np.array([c[1] for c in cloud]); cc = np.array([LOBES[c[2]][0] for c in cloud])
    from matplotlib.colors import to_rgba
    cols = np.array([to_rgba(c, 1) for c in cc])
    for sz, al in ((26, .02), (10, .05), (3, .35)):
        k = cols.copy(); k[:, 3] = al; ax.scatter(cx, cy, s=sz, c=k, linewidths=0)
    # silhouette rim
    for poly in POLY.values():
        for lw, al in ((6, .06), (3, .12), (1.1, .5)): ax.plot(*np.vstack([poly, poly[:1]]).T, color="#9a8aff", lw=lw, alpha=al)
    # fine neural filaments: curved links between nearby cloud points
    idx = rng.choice(len(cx), 900, replace=False); segs = []; scol = []
    for i in idx:
        d = np.hypot(cx - cx[i], cy - cy[i]); j = np.argsort(d)[rng.integers(2, 6)]
        t = np.linspace(0, 1, 12); mx, my = (cx[i] + cx[j]) / 2 + rng.normal(0, 1.2), (cy[i] + cy[j]) / 2 + rng.normal(0, 1.2)
        px = (1 - t) ** 2 * cx[i] + 2 * (1 - t) * t * mx + t ** 2 * cx[j]; py = (1 - t) ** 2 * cy[i] + 2 * (1 - t) * t * my + t ** 2 * cy[j]
        segs.append(np.column_stack([px, py])); scol.append(to_rgba(cc[i], .22))
    ax.add_collection(LineCollection(segs, colors=scol, linewidths=.5))
    # note-to-note links as bright neural pathways
    for a, b in edges_pairs:
        (x1, y1), (x2, y2) = pos[a], pos[b]; col = LOBES[notes[a]["lobe"]][0]
        mx, my = (x1 + x2) / 2 + rng.normal(0, 3), (y1 + y2) / 2 + rng.normal(0, 3); t = np.linspace(0, 1, 30)
        px = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t ** 2 * x2; py = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t ** 2 * y2
        hub = max(len(notes[a]["links"]), len(notes[b]["links"])) > 22; f = .3 if hub else 1.0
        for lw, al in ((3.2, .05), (1.4, .16), (.5, .75)): ax.plot(px, py, color=col, lw=lw, alpha=al * f, solid_capstyle="round")
    # note nodes with dendrites + glow
    for s, (x, y) in pos.items():
        col = LOBES[notes[s]["lobe"]][0]; deg = len(notes[s]["links"]); r = 0.5 + min(deg, 30) * .05
        for _ in range(rng.integers(5, 9)):
            a = rng.uniform(0, 6.28); L = rng.uniform(1.2, 3.4); xs = [x, x + L * .55 * math.cos(a) + rng.normal(0, .3), x + L * math.cos(a)]; ys = [y, y + L * .55 * math.sin(a) + rng.normal(0, .3), y + L * math.sin(a)]
            ax.plot(xs, ys, color=col, lw=.45, alpha=.55)
        for sz, al in ((520 * r, .05), (170 * r, .12), (46 * r, .5), (11 * r, 1)): ax.scatter([x], [y], s=sz, color=col, alpha=al, linewidths=0)
        ax.scatter([x], [y], s=4 * r, color="white", linewidths=0, alpha=.95)
    # hub labels (like the HUD tags in the reference)
    hubs = sorted(pos, key=lambda s: -len(notes[s]["links"]))[:9]
    for s in hubs: ax.text(pos[s][0] + 1.2, pos[s][1] + 1.6, s[:26], color="#e8e3ff", fontsize=5.5, alpha=.85, family="monospace")
    for lobe, (c, label, role) in LOBES.items():
        pts = np.array([pos[s] for s in pos if notes[s]["lobe"] == lobe]); cxl = pts[:, 0].mean(); cyl = pts[:, 1].max() + 3.4
        if lobe == "stem": cxl, cyl = 86, -12
        if lobe == "cerebellum": cxl, cyl = 90, -2.5
        ax.text(cxl, cyl, label, color=c, fontsize=7.5, ha="center", family="monospace", alpha=.95)
    # HUD arc + ticks (reference flavour)
    th = np.linspace(2.4, 3.9, 60); ax.plot(-1 + 60 * np.cos(th) + 52, 28 + 46 * np.sin(th), color="#5fd6ff", lw=1.4, alpha=.5, linestyle=(0, (2, 6)))
    ax.text(-6, 70, f"ROBLOX VAULT  /  {len(pos)} NOTES  /  {len(edges_pairs)} SYNAPSES", color="#9fb4ff", fontsize=8, family="monospace")
    fig.savefig(out, facecolor="black"); plt.close(fig)

def main():
    rng = random.Random(SEED); notes = scan()
    if "--no-tags" not in sys.argv: tag_notes(notes)
    pos = place(notes, rng); cv = canvas(notes, pos)
    json.dump(cv, open(os.path.join(V, "Brain Map.canvas"), "w"), indent=1)
    pairs = sorted({(min(s, t), max(s, t)) for s, n in notes.items() for t in n["links"] if t in pos and t != s})
    write_config(); render(notes, pos, pairs, os.path.join(V, "Brain Preview.png"))
    counts = {l: sum(1 for n in notes.values() if n["lobe"] == l) for l in LOBES}
    print(json.dumps({"notes": len(notes), "synapses": len(pairs), "lobes": counts}))

if __name__ == "__main__": main()
