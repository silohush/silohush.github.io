#!/usr/bin/env python3
"""VFX preset validator + Luau emitter generator.
Usage: python3 Tools/vfx_check.py check <preset.json> [--json out.json]
       python3 Tools/vfx_check.py luau <preset.json> <out.luau>
Preset: {name, kind: burst|loop, concurrent: {tier: N instances}, backgrounds: ["#hex"...], stages: [{name, role, rate|burst, lifetime:[min,max], size:[a,b], color:"#hex", tiers: {low|mid|high: scale}, required_on_low: bool}]}
Roblox hard limits used (official docs, read 2026-12): ParticleEmitter Rate <= 400/s desktop and 100/s mobile-class devices, Lifetime <= 20 s, FlipbookFramerate <= 30.
Budgets per tier are assumptions ("mine"): low 150, mid 400, high 1200 live particles on screen. Profile in Studio before trusting them."""
import json, sys, math
BUDGET = {"low": 150, "mid": 400, "high": 1200}; RATE_CAP = {"low": 100, "mid": 400, "high": 400}

def lum(c):
    f = lambda v: (v / 255) / 12.92 if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)); return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)
def cr(a, b): la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + .05) / (lb + .05)

def live(stage, tier):
    sc = stage["tiers"][tier]
    if "burst" in stage: return stage["burst"] * sc
    return stage["rate"] * sc * stage["lifetime"][1]

def check(p):
    res = {"preset": p["name"], "tiers": {}, "checks": {}}
    for t in ("low", "mid", "high"):
        tot = 0; stages_on = 0; ok_rate = True
        for s in p["stages"]:
            sc = s["tiers"][t]
            if sc > 0: stages_on += 1
            tot += live(s, t) * p["concurrent"][t]
            if "rate" in s and s["rate"] * sc > RATE_CAP[t]: ok_rate = False
            if s["lifetime"][1] > 20: ok_rate = False
        res["tiers"][t] = {"live_particles_worst_case": round(tot), "budget": BUDGET[t], "within_budget": tot <= BUDGET[t], "stages_active": stages_on, "rates_within_limits": ok_rate}
    C = res["checks"]
    C["all_tiers_within_budget"] = all(v["within_budget"] for v in res["tiers"].values())
    C["rates_and_lifetimes_within_roblox_limits"] = all(v["rates_within_limits"] for v in res["tiers"].values())
    C["low_tier_keeps_required_stages"] = all(s["tiers"]["low"] > 0 for s in p["stages"] if s.get("required_on_low"))
    C["tiers_monotonic"] = all(s["tiers"]["low"] <= s["tiers"]["mid"] <= s["tiers"]["high"] for s in p["stages"])
    worst = min((cr(s["color"], bg), s["name"], bg) for s in p["stages"] if s.get("role") in ("core", "telegraph") for bg in p["backgrounds"])
    res["min_contrast_core_vs_background"] = {"ratio": round(worst[0], 2), "stage": worst[1], "background": worst[2]}
    C["core_visible_on_all_backgrounds"] = worst[0] >= 1.5
    C["has_anticipation_core_and_cleanup_roles"] = {"anticipation", "core", "cleanup"} <= {s.get("role") for s in p["stages"]}
    res["pass"] = all(bool(v) for v in C.values()); res["checks"] = {k: bool(v) for k, v in C.items()}; res["profiled_in_studio"] = False; return res

def emit_luau(p):
    L = [f"-- Generated from {p['name']} by Tools/vfx_check.py. UNVERIFIED in Studio.", "local module = {}", "",
         "local function rgb(hex) return Color3.fromHex(hex) end", "",
         "function module.build(parent: Instance, tier: string)", "\tlocal scale = {}"]
    for s in p["stages"]:
        L.append(f"\tscale[\"{s['name']}\"] = ({json.dumps(s['tiers'])})[tier] or 0")
    L.append("\tlocal made = {}")
    for s in p["stages"]:
        r = s.get("rate", 0); b = s.get("burst", 0)
        L += [f"\tdo -- stage {s['name']} ({s['role']})", f"\t\tif scale[\"{s['name']}\"] > 0 then", "\t\t\tlocal e = Instance.new(\"ParticleEmitter\")", f"\t\t\te.Name = \"{s['name']}\"",
              f"\t\t\te.Lifetime = NumberRange.new({s['lifetime'][0]}, {s['lifetime'][1]})", f"\t\t\te.Size = NumberSequence.new({s['size'][0]}, {s['size'][1]})",
              f"\t\t\te.Color = ColorSequence.new(rgb(\"{s['color']}\"))", f"\t\t\te.Rate = {r} * scale[\"{s['name']}\"]", "\t\t\te.Enabled = false", "\t\t\te.Parent = parent",
              f"\t\t\tmade[\"{s['name']}\"] = {{emitter = e, burst = math.floor({b} * scale[\"{s['name']}\"])}}", "\t\tend", "\tend"]
    L += ["\treturn made", "end", "", "function module.play(made, duration: number)", "\tfor _, m in made do", "\t\tif m.burst > 0 then m.emitter:Emit(m.burst) else m.emitter.Enabled = true end", "\tend",
          "\ttask.delay(duration, function() for _, m in made do m.emitter.Enabled = false end end)", "end", "", "return module"]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        r = check(json.load(open(a[1]))); print(json.dumps(r, indent=1))
        if "--json" in a: json.dump(r, open(a[a.index("--json") + 1], "w"), indent=1)
        sys.exit(0 if r["pass"] else 1)
    elif a[0] == "luau": open(a[2], "w").write(emit_luau(json.load(open(a[1])))); print("wrote", a[2])
