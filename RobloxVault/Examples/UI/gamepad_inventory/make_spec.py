#!/usr/bin/env python3
"""Generates spec.json for a gamepad-first 6x4 inventory with a detail panel. Run: python3 make_spec.py [--bad]"""
import json, sys
bad = "--bad" in sys.argv
tok = {"bg": "#0e1120", "panel": "#1a1f36", "cell": "#242a48", "text": "#eef1ff", "muted": "#9ba4cc" if not bad else "#4a5070", "accent": "#7c5cff"}
els = [
 {"id": "root", "kind": "panel", "pos": [0, 0, 0, 0], "size": [1, 0, 1, 0], "bg": "bg"},
 {"id": "title", "kind": "text", "parent": "root", "pos": [0.02, 0, 0.03, 0], "size": [0.4, 0, 0, 40], "text": "INVENTORY", "text_size": 28, "fg": "text", "bg": "bg"},
 {"id": "grid", "kind": "panel", "parent": "root", "pos": [0.02, 0, 0.14, 0], "size": [0.6, 0, 0.8, 0], "bg": "panel"},
 {"id": "detail", "kind": "panel", "parent": "root", "pos": [0.66, 0, 0.14, 0], "size": [0.32, 0, 0.8, 0], "bg": "panel"},
 {"id": "detail_name", "kind": "text", "parent": "detail", "pos": [0.05, 0, 0.04, 0], "size": [0.9, 0, 0, 34], "text": "Frost Axe of the Long Winter", "text_size": 20, "fg": "text", "bg": "panel", "wraps": True},
 {"id": "detail_hint", "kind": "text", "parent": "detail", "pos": [0.05, 0, 0.9, 0], "size": [0.9, 0, 0, 26], "text": "A: Equip  X: Drop", "text_size": 16, "fg": "muted", "bg": "panel", "wraps": True},
]
cols, rows = 6, 4; foc = {}
for r in range(rows):
    for c in range(cols):
        i = r * cols + c; cid = f"cell_{i}"
        els.append({"id": cid, "kind": "cell", "parent": "grid", "pos": [0.02 + c * 0.16, 0, 0.03 + r * 0.24, 0], "size": [0.14, 0, 0.21, 0], "bg": "cell", "interactive": True, "focusable": True})
        foc[cid] = {k: f"cell_{(r + dr) * cols + c + dc}" for k, dr, dc in (("up", -1, 0), ("down", 1, 0), ("left", 0, -1), ("right", 0, 1)) if 0 <= r + dr < rows and 0 <= c + dc < cols}
if bad: foc["cell_5"].pop("left", None); foc["cell_4"].pop("right", None); foc["cell_11"].pop("up", None)  # deliberately orphan some navigation
spec = {"tokens": tok, "viewports": [
  {"name": "phone_landscape", "w": 844, "h": 390, "touch": True, "safe": [47, 47, 0, 21]},
  {"name": "tablet", "w": 1024, "h": 768, "touch": True},
  {"name": "desktop_1080p", "w": 1920, "h": 1080},
  {"name": "tv_gamepad", "w": 1920, "h": 1080, "gamepad": True, "safe": [96, 96, 54, 54]}],
  "elements": els, "focus": foc, "focus_start": "cell_0"}
json.dump(spec, open("spec_bad.json" if bad else "spec.json", "w"), indent=1)
