#!/usr/bin/env python3
"""Keep wikilinks honest after notes are added or removed.
  1. `Name (planned)` becomes [[Name]] when a note called Name now exists.
  2. [[Name]] with no note called Name becomes `Name (planned)` (plain text, no broken link).
  3. Rewrites Knowledge/Planned notes.md: the backlog of mentioned-but-unwritten topics, most mentioned first.
Usage: python3 Tools/links_fix.py [--dry]   then run Tools/hubs.py, Tools/brain.py, Tools/vault_check.py"""
import os, re, sys, collections
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".obsidian", ".git", ".claude", "_template", "node_modules", "__pycache__"}
files, names = [], set()
for r, d, fs in os.walk(V):
    d[:] = [x for x in d if x not in SKIP]
    for f in fs:
        if f.endswith(".md"): files.append(os.path.join(r, f)); names.add(f[:-3])
WL = re.compile(r"\[\[([^\]|#]+)((?:#[^\]|]*)?)(\|[^\]]*)?\]\]"); PL = re.compile(r"([A-Z][^\[\]\n|]*?) \(planned\)")
missing = collections.defaultdict(set); relinked = delinked = 0
for p in files:
    if os.path.basename(p) in ("Planned notes.md",): continue
    t = open(p, encoding="utf-8").read(); parts = re.split(r"(```.*?```)", t, flags=re.S); new = []
    for x in parts:
        if x.startswith("```"): new.append(x); continue
        def up(m):
            global relinked
            n = m.group(1).strip()
            if n in names: relinked += 1; return f"[[{n}]]"
            missing[n].add(os.path.basename(p)[:-3]); return m.group(0)
        x = PL.sub(up, x)
        def down(m):
            global delinked
            tgt = m.group(1).strip(); base = os.path.basename(tgt)
            if base in names or os.path.exists(os.path.join(V, tgt + ".md")) or os.path.exists(os.path.join(V, tgt)) or tgt.startswith("http"): return m.group(0)
            delinked += 1; missing[base].add(os.path.basename(p)[:-3]); return base + " (planned)"
        new.append(WL.sub(down, x))
    t2 = "".join(new)
    if t2 != t and "--dry" not in sys.argv: open(p, "w", encoding="utf-8").write(t2)
L = ["---", "title: Planned notes", "type: index", "region: core", "status: generated", "verified: 2026-12-11", "tags: [index]", "---", "# Planned notes", "",
     "Topics other notes mention as `(planned)` that are not written yet, most mentioned first. Write one with `/research`, then run `python3 Tools/links_fix.py` to turn its mentions into links.", "", "| Planned note | Mentioned by |", "|---|---|"]
for k, v in sorted(missing.items(), key=lambda kv: (-len(kv[1]), kv[0])): L.append(f"| {k} | {len(v)} |")
L += ["", "Back to [[Hubs Index]] and [[Home]]."]
if "--dry" not in sys.argv: open(os.path.join(V, "Knowledge", "Planned notes.md"), "w").write("\n".join(L) + "\n")
print({"relinked": relinked, "delinked": delinked, "still_planned": len(missing)})
