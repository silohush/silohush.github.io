#!/usr/bin/env python3
"""UI layout and accessibility checker + wireframe renderer for Roblox-style specs (Scale + Offset, AnchorPoint).
Usage: python3 Tools/ui_check.py <spec.json> <outdir>
Checks per viewport: elements inside the safe area, interactive overlap, touch target size (touch viewports), text contrast (WCAG ratio),
text fit at +30% text expansion (rough width model), gamepad focus graph reaches every focusable (gamepad viewports).
Outputs: report.json and one wireframe PNG per viewport. NOT a Roblox render: fonts, UIStroke, gradients and real text metrics need Studio.
Thresholds: contrast 4.5 body text, 3.0 large text (>=24 px) per WCAG; touch minimum 44 px is a common guideline and an untested assumption here."""
import json, os, sys
from PIL import Image, ImageDraw

def lum(c):
    def f(v):
        v /= 255; return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)); return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
def contrast(a, b):
    la, lb = lum(a), lum(b); hi, lo = max(la, lb), min(la, lb); return (hi + .05) / (lo + .05)

def resolve(e, par, tokens):
    px, py, pw, ph = par
    sx, ox, sy, oy = e["size"]; w = sx * pw + ox; h = sy * ph + oy
    qx, ox2, qy, oy2 = e["pos"]; ax, ay = e.get("anchor", [0, 0])
    if e.get("aspect"):  # UIAspectRatioConstraint, fit inside the requested box
        w = min(w, h * e["aspect"]); h = w / e["aspect"]
    x = px + qx * pw + ox2 - ax * w; y = py + qy * ph + oy2 - ay * h
    return (x, y, w, h)

def run(spec, outdir):
    os.makedirs(outdir, exist_ok=True); tok = spec["tokens"]; rep = {"viewports": []}; allok = True
    for vp in spec["viewports"]:
        W, H = vp["w"], vp["h"]; s = vp.get("safe", [0, 0, 0, 0]); safe = (s[0], s[2], W - s[0] - s[1], H - s[2] - s[3])
        rects = {}; issues = []
        for e in spec["elements"]:
            par = rects[e["parent"]] if e.get("parent") else safe
            rects[e["id"]] = resolve(e, par, tok)
        interactive = [e for e in spec["elements"] if e.get("interactive")]
        for e in spec["elements"]:
            x, y, w, h = rects[e["id"]]
            if x < safe[0] - .5 or y < safe[1] - .5 or x + w > safe[0] + safe[2] + .5 or y + h > safe[1] + safe[3] + .5: issues.append(f"{e['id']} leaves safe area")
            if e.get("interactive") and vp.get("touch") and min(w, h) < 44: issues.append(f"{e['id']} touch target {min(w,h):.0f}px < 44")
            if e.get("text"):
                fg = tok[e["fg"]]; bg = tok[e["bg"]]; cr = contrast(fg, bg)
                if e.get("text_stroke"): cr = max(cr, contrast(fg, tok[e["text_stroke"]]))  # outlined text reads against its outline (assumption, not a WCAG rule)
                need = 3.0 if e.get("text_size", 16) >= 24 else 4.5
                if cr < need: issues.append(f"{e['id']} contrast {cr:.2f} < {need}")
                est = len(e["text"]) * e.get("text_size", 16) * .55 * 1.3
                if est > w and not e.get("wraps") and not e.get("text_scaled"): issues.append(f"{e['id']} text may overflow at +30% ({est:.0f}px > {w:.0f}px)")
        for i, a in enumerate(interactive):
            for b in interactive[i + 1:]:
                ra, rb = rects[a["id"]], rects[b["id"]]
                if ra[0] < rb[0] + rb[2] and rb[0] < ra[0] + ra[2] and ra[1] < rb[1] + rb[3] and rb[1] < ra[1] + ra[3]: issues.append(f"{a['id']} overlaps {b['id']}")
        if vp.get("gamepad"):
            foc = [e for e in spec["elements"] if e.get("focusable")]; ids = {e["id"] for e in foc}; edges = spec.get("focus", {})
            seen = set(); stack = [spec.get("focus_start", foc[0]["id"])]
            while stack:
                n = stack.pop()
                if n in seen: continue
                seen.add(n); stack += [t for t in edges.get(n, {}).values() if t in ids]
            if seen != ids: issues.append(f"gamepad focus reaches {len(seen)}/{len(ids)} focusables; unreachable: {sorted(ids - seen)[:6]}")
        im = Image.new("RGB", (W, H), tok.get("bg", "#101425")); d = ImageDraw.Draw(im)
        d.rectangle([safe[0], safe[1], safe[0] + safe[2], safe[1] + safe[3]], outline="#444a66")
        for e in spec["elements"]:
            x, y, w, h = rects[e["id"]]; d.rectangle([x, y, x + w, y + h], fill=tok.get(e.get("bg", "panel"), "#222"), outline=tok.get("accent", "#7c5cff") if e.get("interactive") else "#2a3050")
            if e.get("text"): d.text((x + 6, y + 4), e["text"], fill=tok[e["fg"]])
        im.save(os.path.join(outdir, f"{vp['name']}.png"))
        ok = not issues; allok &= ok; rep["viewports"].append({"name": vp["name"], "size": [W, H], "ok": ok, "issues": issues})
    rep["pass"] = allok; rep["rendered_in_studio"] = False
    json.dump(rep, open(os.path.join(outdir, "report.json"), "w"), indent=1); return rep

if __name__ == "__main__":
    r = run(json.load(open(sys.argv[1])), sys.argv[2])
    for v in r["viewports"]: print(("OK   " if v["ok"] else "FAIL ") + v["name"], v["issues"][:4])
    sys.exit(0 if r["pass"] else 1)
