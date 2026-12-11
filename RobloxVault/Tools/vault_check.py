#!/usr/bin/env python3
"""Vault integrity check: frontmatter, broken wikilinks, orphans, skills, capability index.
Usage: python3 Tools/vault_check.py [--strict]   exit 1 on errors."""
import os, re, sys, json
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".obsidian", ".git", "node_modules", ".claude", "_template"}
notes = {}  # stem -> path
for root, dirs, files in os.walk(V):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for f in files:
        if f.endswith(".md"):
            notes.setdefault(f[:-3], []).append(os.path.join(root, f))
errors, warns = [], []
links_to = {k: 0 for k in notes}
WL = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
def frontmatter(t):
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    return m.group(1) if m else None
for stem, paths in notes.items():
    if len(paths) > 1: warns.append(f"duplicate note name {stem}: {paths}")
    for p in paths:
        rel = os.path.relpath(p, V)
        t = open(p, encoding="utf-8").read()
        fm = frontmatter(t)
        in_skill = False
        if fm is None and rel != "CLAUDE.md":
            errors.append(f"{rel}: no frontmatter")
        elif fm is not None and not in_skill:
            if not re.search(r"^title:", fm, re.M): errors.append(f"{rel}: no title")
            if not re.search(r"^(type|region):", fm, re.M): warns.append(f"{rel}: no type/region")
        body = re.sub(r"```.*?```", "", t, flags=re.S)
        for m in WL.finditer(body):
            tgt = m.group(1).strip()
            if tgt.startswith("http"): continue
            name = os.path.basename(tgt)
            if name in notes or os.path.exists(os.path.join(V, tgt)) or os.path.exists(os.path.join(V, tgt + ".md")):
                if name in links_to: links_to[name] += 1
            else:
                errors.append(f"{rel}: broken link [[{tgt}]]")
# skills
sk = os.path.join(V, ".claude", "skills")
for d in sorted(os.listdir(sk)) if os.path.isdir(sk) else []:
    p = os.path.join(sk, d, "SKILL.md")
    if not os.path.exists(p): errors.append(f"skill {d}: SKILL.md missing"); continue
    t = open(p).read(); fm = frontmatter(t) or ""
    if not re.search(rf"^name:\s*{re.escape(d)}\s*$", fm, re.M): errors.append(f"skill {d}: name must equal folder")
    if not re.search(r"^description:\s*\S", fm, re.M): errors.append(f"skill {d}: no description")
    for m in re.finditer(r"`((?:Tools|Knowledge|Styles|Examples|Benchmarks|Projects)/[^`\s]+)`", t):
        path = m.group(1).rstrip(".,)")
        if "<" in path or "*" in path: continue
        if not os.path.exists(os.path.join(V, path)): errors.append(f"skill {d}: path not found {path}")
# capability index rows
ci = os.path.join(V, "Knowledge", "Capability Index.md")
if os.path.exists(ci):
    for m in re.finditer(r"`((?:Tools|Examples)/[^`\s]+)`", open(ci).read()):
        path = m.group(1).rstrip(".,)")
        if "<" in path or "*" in path: continue
        if not os.path.exists(os.path.join(V, path)): errors.append(f"Capability Index: path not found {path}")
orph = [k for k, c in links_to.items() if c == 0 and k not in ("Home", "CLAUDE")]
for o in orph: warns.append(f"orphan (no inbound links): {o}")
print(json.dumps({"notes": len(notes), "errors": len(errors), "warnings": len(warns)}))
for e in errors: print("ERROR", e)
for w in warns: print("warn ", w)
sys.exit(1 if errors or (warns and "--strict" in sys.argv) else 0)
