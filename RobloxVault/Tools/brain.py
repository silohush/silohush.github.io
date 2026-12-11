#!/usr/bin/env python3
"""Configure the vault to look like a brain.
Outputs: .obsidian/{app,appearance,core-plugins,graph}.json, .obsidian/snippets/brain.css,
         `Brain Map.canvas` (notes placed inside a brain silhouette, links drawn as neurons),
         `Brain Preview.png` (rendering of the same layout; what the canvas is meant to look like).
Notes are grouped by topic hub (Tools/hubs.py): each hub sits at a fixed point in the brain and its notes cluster around it.
Also tags every note with `brain/<hub>` so graph colour groups work with a plain tag query.
Usage: python3 Tools/brain.py [--no-tags] [--seed N]
Honest limits: Obsidian is not installed where this was written, so the .obsidian files and the CSS are unverified in the app.
Obsidian's graph view is force-directed and cannot pin nodes, so only the Canvas (and the PNG) have an exact brain silhouette."""
import os, re, sys, json, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hubs
GROUPS = hubs.GROUPS
import numpy as np
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".obsidian", ".git", ".claude", "_template", "node_modules"}
SEED = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 11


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
    notes = hubs.scan()
    for n in notes.values(): n["lobe"] = n["group"]
    return notes

def tag_notes(notes):
    for stem, n in notes.items():
        t = open(n["path"], encoding="utf-8").read(); tag = f"brain/{n['group']}"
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
CARD_W, CARD_H = 230, 64
HUB_W, HUB_H = 380, 120
def is_hub(notes, s): return notes[s]["type"] == "hub"
def place(notes, rng):
    """Hub at its fixed centre; member notes sampled around it in a growing disc, kept inside the silhouette and off each other."""
    n = len(notes); S = max(70.0, 6.2 * math.sqrt(n))  # canvas px per brain unit; grows with the vault so cards never crowd
    by = {}
    for s, x in notes.items(): by.setdefault(x["group"], []).append(s)
    pos, rects = {}, []
    def fits(x, y, w, h, gap=1.0):
        hw, hh = w / S / 2, h / S / 2
        if not all(lobe_of_point(x + dx, y + dy) is not None for dx in (-hw, hw) for dy in (-hh, hh)): return False
        for px, py, pw, ph in rects:
            if abs(x - px) * S < (w + pw) / 2 + 24 * gap and abs(y - py) * S < (h + ph) / 2 + 20 * gap: return False
        return True
    # hubs first so nothing takes their seat
    for g, (title, col, (cx, cy), *_rest) in GROUPS.items():
        hub = f"Hub - {title}"
        if hub in notes:
            pos[hub] = (cx, cy); rects.append((cx, cy, HUB_W, HUB_H))
    for g in sorted(by, key=lambda k: -len(by[k])):
        cx, cy = GROUPS[g][2]
        names = sorted((s for s in by[g] if s not in pos), key=lambda s: (-len(notes[s]["links"]), s))
        R = 3.0
        for s in names:
            ok = False
            for attempt in range(9000):
                if attempt and attempt % 60 == 0: R *= 1.04
                r = R * math.sqrt(rng.random()); th = rng.uniform(0, 2 * math.pi)
                x, y = cx + r * math.cos(th) * 1.25, cy + r * math.sin(th) * 0.8
                if fits(x, y, CARD_W, CARD_H):
                    pos[s] = (x, y); rects.append((x, y, CARD_W, CARD_H)); ok = True; break
            if not ok: raise SystemExit(f"could not place {s} in {g}")
    return pos, S

def canvas(notes, pos, S):
    nodes, edges, ids = [], [], {}
    for i, (s, (x, y)) in enumerate(sorted(pos.items())):
        col = GROUPS[notes[s]["group"]][1]; nid = f"n{i}"; ids[s] = nid
        w, h = (HUB_W, HUB_H) if is_hub(notes, s) else (CARD_W, CARD_H)
        nodes.append({"id": nid, "type": "file", "file": notes[s]["rel"].replace(os.sep, "/"), "x": int(x * S - w / 2), "y": int(-y * S - h / 2), "width": w, "height": h, "color": col})
    for g, (title, col, (cx, cy), _r, scope, _s) in GROUPS.items():
        if not any(notes[s]["group"] == g for s in pos): continue
        nodes.append({"id": f"lbl_{g}", "type": "text", "text": f"# {title.upper()}", "x": int(cx * S - 260), "y": int(-cy * S - HUB_H / 2 - 150), "width": 520, "height": 110, "color": col})
    seen = set(); k = 0
    for s, n in notes.items():
        for t in sorted(n["links"]):
            if t in pos and t != s and (min(s, t), max(s, t)) not in seen:
                seen.add((min(s, t), max(s, t)))
                (x1, y1), (x2, y2) = pos[s], pos[t]; dx, dy = x2 - x1, y2 - y1
                if abs(dx) * 0.4 > abs(dy): fs, ts = ("right", "left") if dx > 0 else ("left", "right")
                else: fs, ts = ("top", "bottom") if dy > 0 else ("bottom", "top")
                edges.append({"id": f"e{k}", "fromNode": ids[s], "toNode": ids[t], "fromSide": fs, "toSide": ts, "color": GROUPS[n["group"]][1], "toEnd": "none"}); k += 1
    return {"nodes": nodes, "edges": edges}

# ---------- Obsidian config ----------
def rgbint(h): return int(h.lstrip("#"), 16)
def write_config():
    o = os.path.join(V, ".obsidian"); os.makedirs(os.path.join(o, "snippets"), exist_ok=True)
    def J(n, d): json.dump(d, open(os.path.join(o, n), "w"), indent=2)
    J("app.json", {"alwaysUpdateLinks": True, "showFrontmatter": True, "newFileLocation": "folder", "newFileFolderPath": "Projects", "useMarkdownLinks": False, "propertiesInDocument": "visible"})
    J("appearance.json", {"theme": "obsidian", "cssTheme": "", "enabledCssSnippets": ["brain"], "accentColor": "#7c5cff", "baseFontSize": 16})
    J("core-plugins.json", ["file-explorer", "global-search", "switcher", "graph", "backlink", "canvas", "outgoing-link", "tag-pane", "properties", "page-preview", "command-palette", "outline", "word-count", "file-recovery"])
    J("graph.json", {"collapse-filter": True, "search": "-path:Projects/_template -path:Benchmarks/briefs", "showTags": False, "showAttachments": False, "hideUnresolved": True, "showOrphans": True,
        "collapse-color-groups": False,
        "colorGroups": [{"query": "tag:#hub", "color": {"a": 1, "rgb": rgbint("#ffffff")}}] + [{"query": f"tag:#brain/{g}", "color": {"a": 1, "rgb": rgbint(v[1])}} for g, v in GROUPS.items()],
        "collapse-display": False, "showArrow": False, "textFadeMultiplier": -0.6, "nodeSizeMultiplier": 1.25, "lineSizeMultiplier": 0.45,
        "collapse-forces": False, "centerStrength": 0.5, "repelStrength": 12, "linkStrength": 1, "linkDistance": 120, "scale": 0.35, "close": False})
    css = """/* Brain look. Written by Tools/brain.py. UNVERIFIED in Obsidian (not installed where it was written). Toggle: Settings > Appearance > CSS snippets > brain. */
.theme-dark {
  --graph-line: rgba(130, 110, 255, 0.35);
  --graph-node: #9a8aff;
  --graph-node-focused: #ffffff;
  --graph-node-tag: #36d6ff;
  --graph-node-attachment: #ff7a45;
  --graph-node-unresolved: rgba(255, 255, 255, 0.25);
  --graph-text: #e8e3ff;
}
.workspace-leaf-content[data-type="graph"] .view-content {
  background: radial-gradient(ellipse at 50% 48%, #1b1040 0%, #0a0618 52%, #000000 100%);
}
.workspace-leaf-content[data-type="graph"] canvas {
  filter: saturate(1.35) drop-shadow(0 0 5px rgba(150, 120, 255, 0.85));
}
.workspace-leaf-content[data-type="canvas"] .canvas-wrapper { background: radial-gradient(ellipse at 50% 48%, #190d3a 0%, #09051a 55%, #000 100%); }
.workspace-leaf-content[data-type="canvas"] .canvas-node-container { box-shadow: 0 0 14px 1px var(--canvas-color, rgba(124, 92, 255, .6)); border-radius: 10px; }
.workspace-leaf-content[data-type="canvas"] .canvas-edges path { filter: drop-shadow(0 0 3px currentColor); stroke-width: 2px; opacity: .55; }
"""
    open(os.path.join(o, "snippets", "brain.css"), "w").write(css)

# ---------- preview render ----------
def render(notes, pos, edges_pairs, out):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.colors import to_rgba
    import matplotlib.patheffects as pe
    rng = np.random.default_rng(SEED); fig = plt.figure(figsize=(16, 10), dpi=130, facecolor="black"); ax = fig.add_axes([0, 0, 1, 1], facecolor="black")
    ax.set_xlim(-10, 110); ax.set_ylim(-20, 68); ax.set_aspect("equal"); ax.axis("off")
    cen = {g: v[2] for g, v in GROUPS.items()}; gcol = {g: v[1] for g, v in GROUPS.items()}
    def nearest_group(x, y): return min(cen, key=lambda g: (cen[g][0] - x) ** 2 + (cen[g][1] - y) ** 2 * 1.6)
    # neuron cloud: faint points inside the silhouette, tinted by the nearest hub
    cloud = []
    while len(cloud) < 7000:
        x, y = rng.uniform(0, 100), rng.uniform(-14, 62)
        if lobe_of_point(x, y): cloud.append((x, y, nearest_group(x, y)))
    cx = np.array([c[0] for c in cloud]); cy = np.array([c[1] for c in cloud]); cols = np.array([to_rgba(gcol[c[2]], 1) for c in cloud])
    mix = np.array(to_rgba("#6f5cff", 1)); cols = cols * .55 + mix * .45
    for sz, al in ((30, .018), (10, .05), (2.6, .38)):
        k = cols.copy(); k[:, 3] = al; ax.scatter(cx, cy, s=sz, c=k, linewidths=0)
    for poly in POLY.values():
        for lw, al in ((7, .05), (3, .12), (1.0, .55)): ax.plot(*np.vstack([poly, poly[:1]]).T, color="#9a8aff", lw=lw, alpha=al)
    # fine filaments between nearby cloud points
    idx = rng.choice(len(cx), 1500, replace=False); segs = []; scol = []
    for i in idx:
        d = np.hypot(cx - cx[i], cy - cy[i]); j = np.argsort(d)[rng.integers(2, 7)]
        t = np.linspace(0, 1, 12); mx, my = (cx[i] + cx[j]) / 2 + rng.normal(0, 1.2), (cy[i] + cy[j]) / 2 + rng.normal(0, 1.2)
        segs.append(np.column_stack([(1 - t) ** 2 * cx[i] + 2 * (1 - t) * t * mx + t ** 2 * cx[j], (1 - t) ** 2 * cy[i] + 2 * (1 - t) * t * my + t ** 2 * cy[j]])); scol.append(tuple(cols[i][:3]) + (.22,))
    ax.add_collection(LineCollection(segs, colors=scol, linewidths=.45))
    # links: hub spokes straight and thin; note-to-note links curved and brighter
    t = np.linspace(0, 1, 24); spoke, cross, ccol, scol2 = [], [], [], []
    for a, b in edges_pairs:
        (x1, y1), (x2, y2) = pos[a], pos[b]; ha, hb = is_hub(notes, a), is_hub(notes, b)
        if ha or hb:
            h = a if ha else b
            spoke.append([(x1, y1), (x2, y2)]); scol2.append(to_rgba(gcol[notes[h]["group"]], .30))
        else:
            mx, my = (x1 + x2) / 2 + rng.normal(0, 2.2), (y1 + y2) / 2 + rng.normal(0, 2.2)
            cross.append(np.column_stack([(1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t ** 2 * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t ** 2 * y2])); ccol.append(to_rgba(gcol[notes[a]["group"]], .42))
    ax.add_collection(LineCollection(cross, colors=[c[:3] + (.07,) for c in ccol], linewidths=1.8)); ax.add_collection(LineCollection(cross, colors=ccol, linewidths=.42))
    ax.add_collection(LineCollection(spoke, colors=scol2, linewidths=.38))
    # note nodes
    X = np.array([pos[s] for s in pos if not is_hub(notes, s)]); C = [gcol[notes[s]["group"]] for s in pos if not is_hub(notes, s)]
    for sz, al in ((120, .05), (38, .14), (9, .9)): ax.scatter(X[:, 0], X[:, 1], s=sz, c=C, alpha=al, linewidths=0)
    ax.scatter(X[:, 0], X[:, 1], s=1.6, c="white", linewidths=0, alpha=.9)
    # hubs: starburst, glow, bold label (as in the reference picture)
    for s in pos:
        if not is_hub(notes, s): continue
        x, y = pos[s]; col = gcol[notes[s]["group"]]
        for _ in range(46):
            a = rng.uniform(0, 6.283); L = rng.gamma(2.2, 1.1)
            ax.plot([x, x + L * math.cos(a)], [y, y + L * math.sin(a)], color=col, lw=.5, alpha=.5)
        for sz, al in ((2600, .05), (1100, .09), (360, .22), (110, .7)): ax.scatter([x], [y], s=sz, color=col, alpha=al, linewidths=0)
        ax.scatter([x], [y], s=34, color="white", linewidths=0)
        ax.text(x, y + 3.1, s[6:], color="white", fontsize=13, fontweight="bold", ha="center", va="bottom", family="DejaVu Sans",
                path_effects=[pe.withStroke(linewidth=3, foreground="black", alpha=.75)])
    # HUD flavour: dashed arc, header, legend
    th = np.linspace(2.45, 3.85, 60); ax.plot(51 + 61 * np.cos(th), 28 + 47 * np.sin(th), color="#5fd6ff", lw=1.6, alpha=.5, linestyle=(0, (2, 6)))
    nh = sum(1 for s in pos if is_hub(notes, s))
    ax.text(-8, 65.5, f"ROBLOX VAULT   {len(pos)} NOTES   {nh} HUBS   {len(edges_pairs)} SYNAPSES", color="#9fb4ff", fontsize=9, family="monospace")
    from matplotlib.patches import FancyBboxPatch
    ax.add_patch(FancyBboxPatch((88.5, -18.2), 19.5, 14.6, boxstyle="round,pad=0.2,rounding_size=1.2", fc="#0c0a16", ec="#3a3560", lw=1, alpha=.92))
    ax.text(90, -5.9, "Knowledge Graph", color="white", fontsize=9, fontweight="bold")
    ax.scatter([90.9], [-8.6], s=95, color="#c77dff", alpha=.5, linewidths=0); ax.scatter([90.9], [-8.6], s=22, color="white", linewidths=0); ax.text(92.8, -9.1, "Topic Hub", color="#d6d2ee", fontsize=8)
    ax.scatter([90.9], [-11.4], s=16, color="#36d6ff", linewidths=0); ax.text(92.8, -11.9, "Note", color="#d6d2ee", fontsize=8)
    ax.plot([90, 91.8], [-14.2, -14.2], color="#b79cff", lw=1); ax.text(92.8, -14.7, "Link", color="#d6d2ee", fontsize=8)
    fig.savefig(out, facecolor="black"); plt.close(fig)

def main():
    rng = random.Random(SEED); notes = scan()
    if "--no-tags" not in sys.argv: tag_notes(notes)
    pos, S = place(notes, rng); cv = canvas(notes, pos, S)
    json.dump(cv, open(os.path.join(V, "Brain Map.canvas"), "w"), indent=1)
    pairs = sorted({(min(s, t), max(s, t)) for s, n in notes.items() for t in n["links"] if t in pos and t != s})
    write_config(); render(notes, pos, pairs, os.path.join(V, "Brain Preview.png"))
    counts = {g: sum(1 for n in notes.values() if n["group"] == g) for g in GROUPS}
    print(json.dumps({"notes": len(notes), "synapses": len(pairs), "canvas_px_per_unit": round(S, 1), "groups": counts}))

if __name__ == "__main__": main()
