#!/usr/bin/env python3
"""R15 pose-to-pose animation authoring: JSON keyframes -> Luau that builds a KeyframeSequence in Studio, plus timing checks and a stick-figure contact sheet.
  python3 Tools/anim_pose.py <clip.json> <outdir>
Clip: {name, loop, priority, action_joint?, grounded?, fit_root?, keyframes:[{t, pose:{PartName:[rx,ry,rz degrees]}, marker?}]}  (root offsets are solved by the tool so feet stay planted)
Part names are R15 parts (the Motor6D that moves that part is rotated): LowerTorso UpperTorso Head Left/RightUpperArm LowerArm Hand Left/RightUpperLeg LowerLeg Foot.
Checks: loop closure, joint limits (rough human limits, assumption), max angular speed, anticipation before the action, hold after impact, marker on the impact frame.
The Luau uses KeyframeSequence, Keyframe, Pose, KeyframeMarker and KeyframeSequenceProvider:RegisterKeyframeSequence (from memory of the API; UNVERIFIED in Studio)."""
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw
TREE = {"LowerTorso": None, "UpperTorso": "LowerTorso", "Head": "UpperTorso", "LeftUpperArm": "UpperTorso", "LeftLowerArm": "LeftUpperArm", "LeftHand": "LeftLowerArm",
        "RightUpperArm": "UpperTorso", "RightLowerArm": "RightUpperArm", "RightHand": "RightLowerArm", "LeftUpperLeg": "LowerTorso", "LeftLowerLeg": "LeftUpperLeg", "LeftFoot": "LeftLowerLeg",
        "RightUpperLeg": "LowerTorso", "RightLowerLeg": "RightUpperLeg", "RightFoot": "RightLowerLeg"}
# joint offset from parent joint, and bone tip, in studs (approximate block rig; x right, y up, z back)
OFF = {"LowerTorso": (0, 2.0, 0), "UpperTorso": (0, .4, 0), "Head": (0, 1.6, 0), "LeftUpperArm": (-1.5, 1.3, 0), "RightUpperArm": (1.5, 1.3, 0), "LeftLowerArm": (0, -.8, 0), "RightLowerArm": (0, -.8, 0),
       "LeftHand": (0, -.8, 0), "RightHand": (0, -.8, 0), "LeftUpperLeg": (-.5, 0, 0), "RightUpperLeg": (.5, 0, 0), "LeftLowerLeg": (0, -.8, 0), "RightLowerLeg": (0, -.8, 0), "LeftFoot": (0, -.9, 0), "RightFoot": (0, -.9, 0)}
TIP = {"Head": (0, 1.0, 0), "LeftHand": (0, -.4, 0), "RightHand": (0, -.4, 0), "LeftFoot": (0, -.3, -.5), "RightFoot": (0, -.3, -.5)}
# Sign convention (Roblox forward is -Z): +X swings a hanging limb forward, so elbows bend with +X and knees bend with -X; a torso leans forward with -X.
LIMIT = {"LowerArm": ((-5, 150), (-20, 20), (-20, 20)), "LowerLeg": ((-150, 5), (-10, 10), (-10, 10)), "Head": ((-60, 60), (-80, 80), (-45, 45)), "UpperTorso": ((-60, 60), (-60, 60), (-40, 40))}

def rot(rx, ry, rz):
    a, b, c = (math.radians(v) for v in (rx, ry, rz)); Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Rx @ Ry @ Rz

def fk(pose, root=(0, 0, 0)):
    world = {}; segs = []
    def go(name):
        par = TREE[name]; Rp, pp = world[par] if par else (np.eye(3), np.array(root, float))
        R = Rp @ rot(*pose.get(name, (0, 0, 0))); p = pp + Rp @ np.array(OFF[name]); world[name] = (R, p)
        if par: segs.append((pp, p))
        if name in TIP: segs.append((p, p + R @ np.array(TIP[name])))
    for n in TREE: go(n)
    return world, segs

def feet(pose, root=(0, 0, 0)):
    w, _ = fk(pose, root); return np.array([w[f][1] + w[f][0] @ np.array(TIP[f]) for f in ("LeftFoot", "RightFoot")])

def fit_root(c):
    """Repair: move the root each keyframe so the feet stay where they stand in the rest pose (no floating, no sliding)."""
    rest = feet({}).mean(0); rest_low = feet({})[:, 1].min()
    for k in c["keyframes"]:
        f = feet(k["pose"]); d = rest - f.mean(0); d[1] = rest_low - f[:, 1].min(); k["root"] = [round(float(v), 3) for v in d]
    return c

def check(c):
    K = c["keyframes"]; res = {"checks": {}, "metrics": {}}; parts = sorted({p for k in K for p in k["pose"]})
    get = lambda k, p: np.array(k["pose"].get(p, (0, 0, 0)), float)
    if c.get("loop"): res["checks"]["loop_closed"] = all(np.allclose(get(K[0], p), get(K[-1], p), atol=.5) for p in parts)
    bad = []
    for k in K:
        for p, v in k["pose"].items():
            for key, lim in LIMIT.items():
                if p.endswith(key):
                    for ax in range(3):
                        if not lim[ax][0] <= v[ax] <= lim[ax][1]: bad.append(f"{p}[{'xyz'[ax]}]={v[ax]} at t={k['t']}")
    res["checks"]["joint_limits"] = not bad; res["limit_violations"] = bad[:8]
    sp = 0.0
    for a, b in zip(K, K[1:]):
        dt = b["t"] - a["t"]
        for p in parts: sp = max(sp, float(np.abs(get(b, p) - get(a, p)).max() / max(dt, 1e-6)))
    res["metrics"]["max_angular_speed_deg_s"] = round(sp); res["checks"]["speed_readable"] = sp <= 1400
    if c.get("grounded", True):
        rest = feet({}); worst_y = 0.0; worst_xz = 0.0
        for k in K:
            f = feet(k["pose"], k.get("root", (0, 0, 0))); worst_y = max(worst_y, abs(float(f[:, 1].min() - rest[:, 1].min()))); worst_xz = max(worst_xz, float(np.abs(f.mean(0) - rest.mean(0))[[0, 2]].max()))
        res["metrics"]["foot_height_error_studs"] = round(worst_y, 3); res["metrics"]["foot_drift_studs"] = round(worst_xz, 3)
        res["checks"]["feet_on_ground"] = worst_y <= .08; res["checks"]["feet_do_not_slide"] = worst_xz <= .15
    res["checks"]["times_increasing"] = all(b["t"] > a["t"] for a, b in zip(K, K[1:]))
    j = c.get("action_joint")
    if j:  # the fastest move of the action joint is the strike: need a wind-up the other way before it, a marker on it, a hold after it
        v = [(float((get(b, j) - get(a, j))[0]) / (b["t"] - a["t"])) for a, b in zip(K, K[1:])]; i = int(np.argmax(np.abs(v)))
        res["metrics"]["strike_segment"] = [K[i]["t"], K[i + 1]["t"]]
        res["checks"]["anticipation_before_strike"] = i > 0 and v[i - 1] * v[i] < 0
        res["checks"]["marker_on_impact"] = bool(K[i + 1].get("marker"))
        res["checks"]["hold_after_impact"] = i + 2 < len(K) and (K[i + 2]["t"] - K[i + 1]["t"]) >= 2 / 30 and float(np.abs(get(K[i + 2], j) - get(K[i + 1], j)).max()) <= 12
        res["metrics"]["impact_time"] = K[i + 1]["t"]
    res["checks"] = {k: bool(v) for k, v in res["checks"].items()}; res["pass"] = all(res["checks"].values()); res["played_in_studio"] = False; return res

def sheet(c, path):
    K = c["keyframes"]; W = 230; im = Image.new("RGB", (W * len(K), 520), (24, 26, 34)); d = ImageDraw.Draw(im)
    for i, k in enumerate(K):
        _, segs = fk(k["pose"], k.get("root", (0, 0, 0)))
        for row, (ax, flip) in enumerate(((0, 1), (2, -1))):  # front view (x), side view (z)
            ox, oy = i * W + W / 2, 60 + row * 250 + 190; d.line([i * W + 10, oy, i * W + W - 10, oy], fill=(60, 64, 80))
            for a, b in segs: d.line([ox + a[ax] * 34 * flip, oy - a[1] * 34, ox + b[ax] * 34 * flip, oy - b[1] * 34], fill=(120, 220, 255) if row == 0 else (255, 190, 90), width=5)
        d.text((i * W + 8, 8), f"t={k['t']:.2f}s" + (f"  [{k['marker']}]" if k.get("marker") else ""), fill=(230, 230, 240)); d.text((i * W + 8, 26), "front / side", fill=(130, 135, 150))
    im.save(path)

def luau(c):
    L = [f"-- Generated by Tools/anim_pose.py from '{c['name']}'. UNVERIFIED in Studio. Select an R15 rig (Model with Humanoid) and run in the command bar.",
         "local rig = game:GetService('Selection'):Get()[1]; assert(rig and rig:FindFirstChildOfClass('Humanoid'), 'select an R15 rig first')",
         "local TREE = " + "{" + ", ".join(f"{k} = '{v}'" for k, v in TREE.items() if v) + "}",
         "local ORDER = {" + ", ".join(f"'{k}'" for k in TREE) + "}",
         "local KEYS = {"]
    for k in c["keyframes"]:
        pose = ", ".join(f"{p} = {{{v[0]}, {v[1]}, {v[2]}}}" for p, v in k["pose"].items())
        r_ = k.get("root", (0, 0, 0)); L.append(f"\t{{t = {k['t']}, root = {{{r_[0]}, {r_[1]}, {r_[2]}}}, marker = {json.dumps(k.get('marker')) if k.get('marker') else 'nil'}, pose = {{{pose}}}}},")
    L += ["}", "local seq = Instance.new('KeyframeSequence'); seq.Name = '" + c["name"] + f"'; seq.Loop = {'true' if c.get('loop') else 'false'}; seq.Priority = Enum.AnimationPriority.{c.get('priority', 'Action')}",
          "for _, k in KEYS do", "\tlocal kf = Instance.new('Keyframe'); kf.Time = k.t", "\tlocal poses = {}",
          "\tlocal rootPose = Instance.new('Pose'); rootPose.Name = 'HumanoidRootPart'; kf:AddPose(rootPose)",
          "\tfor _, name in ORDER do", "\t\tlocal p = Instance.new('Pose'); p.Name = name; local r = k.pose[name] or {0, 0, 0}",
          "\t\tlocal cf = CFrame.Angles(math.rad(r[1]), math.rad(r[2]), math.rad(r[3]))", "\t\tif name == 'LowerTorso' then cf = CFrame.new(k.root[1], k.root[2], k.root[3]) * cf end",
          "\t\tp.CFrame = cf; p.EasingStyle = Enum.PoseEasingStyle.CubicV2; p.EasingDirection = Enum.PoseEasingDirection.InOut; poses[name] = p",
          "\t\tif TREE[name] then poses[TREE[name]]:AddSubPose(p) else rootPose:AddSubPose(p) end", "\tend",
          "\tif k.marker then local m = Instance.new('KeyframeMarker'); m.Name = k.marker; kf:AddMarker(m) end", "\tseq:AddKeyframe(kf)", "end",
          "seq.Parent = rig  -- keep it: right-click > save, or open it in the Animation Editor to polish and publish",
          "local id = game:GetService('AnimationClipProvider'):RegisterAnimationClip(seq)  -- temporary id, works only in Studio (KeyframeSequenceProvider:RegisterKeyframeSequence is the older, deprecated route)",
          "local anim = Instance.new('Animation'); anim.AnimationId = id", "local animator = rig:FindFirstChildOfClass('Humanoid'):FindFirstChildOfClass('Animator') or (function() local a = Instance.new('Animator'); a.Parent = rig:FindFirstChildOfClass('Humanoid'); return a end)()",
          "local track = animator:LoadAnimation(anim); track:Play(); print('playing', seq.Name)\n-- In Edit mode nothing advances by itself: step it, then reset joints by hand (set each Motor6D.Transform to CFrame.identity). During a Play test the loop below is not needed.\nfor _ = 1, 60 do animator:StepAnimations(1 / 30) end\nprint('length', track.Length)"]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    c = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    raw = check(c)  # before the repair, for the record
    if c.get("fit_root", True) and c.get("grounded", True): c = fit_root(c)
    r = check(c); r["before_root_fit"] = {k: raw["metrics"].get(k) for k in ("foot_height_error_studs", "foot_drift_studs")}
    sheet(c, os.path.join(out, c["name"] + "_sheet.png")); open(os.path.join(out, c["name"] + ".luau"), "w").write(luau(c)); json.dump(r, open(os.path.join(out, c["name"] + ".report.json"), "w"), indent=1)
    print(c["name"], "PASS" if r["pass"] else "FAIL", {k: v for k, v in r["checks"].items() if not v}, r["metrics"]); sys.exit(0 if r["pass"] else 1)
