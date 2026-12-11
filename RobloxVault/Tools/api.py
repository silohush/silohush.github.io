#!/usr/bin/env python3
"""Offline Roblox engine API lookup and a static check of Luau against it.
Data: Tools/data/roblox_api.json, a compact copy of Roblox's official Full-API-Dump (classes, members, defaults, tags, enums).

  python3 Tools/api.py update                      download the current official dump and rebuild the compact file
  python3 Tools/api.py ParticleEmitter [--all]     members of a class (--all adds inherited ones), with types and defaults
  python3 Tools/api.py ParticleEmitter.Rate        one member in detail
  python3 Tools/api.py enum EasingStyle            items of an enum
  python3 Tools/api.py search flipbook             classes, members and enums whose name contains the word
  python3 Tools/api.py check <file|dir> [...]      scan .luau/.lua files and ```lua blocks in .md files

`check` reports, with file and line:
  ERROR  unknown Enum or EnumItem, unknown class in Instance.new, unknown service in GetService,
         assignment to or method/event use of a member that the variable's class does not have
  WARN   deprecated member or enum item, non-creatable class in Instance.new, member a normal script cannot use (security),
         wait()/spawn()/delay() globals, Instance.new with a parent argument
The variable types come from simple patterns (Instance.new, GetService, `name: Class` annotations), so a clean result is evidence, not proof.
It checks names only. It does not run code and is not a Luau type checker."""
import os, re, sys, json, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data", "roblox_api.json")
CDN = "https://setup.rbxcdn.com/"

def update():
    # the current Studio build id comes from the client-settings endpoint (setup.rbxcdn.com/versionQTStudio is frozen at a 2023 build)
    info = json.loads(urllib.request.urlopen("https://clientsettingscdn.roblox.com/v2/client-version/WindowsStudio64", timeout=30).read().decode())
    ver = info["clientVersionUpload"]
    raw = json.loads(urllib.request.urlopen(f"{CDN}{ver}-Full-API-Dump.json", timeout=180).read().decode())
    out = {"source": f"{CDN}{ver}-Full-API-Dump.json", "studio_version": info["version"], "build": ver, "classes": {}, "enums": {}}
    for c in raw["Classes"]:
        mem = {}
        for m in c["Members"]:
            kind = m["MemberType"][0]  # P F E C
            tags = [t for t in (m.get("Tags") or []) if isinstance(t, str)]
            sec = m.get("Security"); sec = sec if isinstance(sec, str) else (sec or {})
            secs = sec if isinstance(sec, str) else "/".join(sorted({v for v in sec.values() if v != "None"}))
            if kind == "P": typ = m["ValueType"]["Name"]
            elif kind == "F": typ = "(" + ", ".join(f"{p['Name']}: {p['Type']['Name']}" for p in m.get("Parameters", [])) + ") -> " + (m["ReturnType"]["Name"] if isinstance(m.get("ReturnType"), dict) else "Tuple")
            elif kind == "E": typ = "(" + ", ".join(f"{p['Name']}: {p['Type']['Name']}" for p in m.get("Parameters", [])) + ")"
            else: typ = "callback"
            e = [kind, typ]
            e.append(m.get("Default", "") if kind == "P" else "")
            e.append(",".join(tags)); e.append(secs if secs != "None" else "")
            mem[m["Name"]] = e
        out["classes"][c["Name"]] = {"super": c.get("Superclass", ""), "tags": [t for t in (c.get("Tags") or []) if isinstance(t, str)], "members": mem}
    for e in raw["Enums"]:
        out["enums"][e["Name"]] = {i["Name"]: [i["Value"], "Deprecated" in (i.get("Tags") or [])] for i in e["Items"]}
    os.makedirs(os.path.dirname(DATA), exist_ok=True); json.dump(out, open(DATA, "w"), separators=(",", ":"))
    print(json.dumps({"studio_version": info["version"], "build": ver, "classes": len(out["classes"]), "enums": len(out["enums"]), "bytes": os.path.getsize(DATA)}))

_api = None
def api():
    global _api
    if _api is None:
        if not os.path.exists(DATA): sys.exit("no API data; run: python3 Tools/api.py update")
        _api = json.load(open(DATA))
    return _api
def chain(cls):
    C = api()["classes"]; out = []
    while cls and cls in C: out.append(cls); cls = C[cls]["super"]
    return out
def find_member(cls, name):
    C = api()["classes"]
    for c in chain(cls):
        if name in C[c]["members"]: return c, C[c]["members"][name]
    return None, None
KIND = {"P": "property", "F": "method", "E": "event", "C": "callback"}
def fmt(name, m):
    k, typ, default, tags, sec = m; s = f"  {KIND[k]:8} {name}: {typ}" if k == "P" else f"  {KIND[k]:8} {name}{typ}"
    if k == "P" and default != "": s += f"   default {default}"
    if tags: s += f"   [{tags}]"
    if sec: s += f"   <{sec}>"
    return s
def show(q, all_=False):
    C = api()["classes"]
    if "." in q:
        cls, name = q.split(".", 1); owner, m = find_member(cls, name)
        if not m: print(f"{q}: not found" + ("" if cls in C else f" (no class {cls})")); return 1
        print(f"{cls}.{name}  (declared on {owner})"); print(fmt(name, m)); return 0
    if q not in C:
        near = [c for c in C if q.lower() in c.lower()][:20]; print(f"no class {q}." + (f" Similar: {', '.join(near)}" if near else "")); return 1
    print(f"{q}  inherits {' > '.join(chain(q)[1:]) or 'nothing'}   tags {C[q]['tags'] or 'none'}   (Studio {api()['studio_version']})")
    for c in (chain(q) if all_ else [q]):
        if all_: print(f" -- from {c}")
        for n, m in sorted(C[c]["members"].items(), key=lambda kv: ("PFEC".index(kv[1][0]), kv[0])): print(fmt(n, m))
    return 0
def show_enum(n):
    E = api()["enums"]
    if n not in E:
        near = [e for e in E if n.lower() in e.lower()][:20]; print(f"no enum {n}." + (f" Similar: {', '.join(near)}" if near else "")); return 1
    print(f"Enum.{n}")
    for k, (v, dep) in sorted(E[n].items(), key=lambda kv: kv[1][0]): print(f"  {v:4} {k}" + ("   [Deprecated]" if dep else ""))
    return 0
def search(w):
    w = w.lower(); A = api(); n = 0
    for c, d in A["classes"].items():
        if w in c.lower(): print(f"class  {c}"); n += 1
        for m, e in d["members"].items():
            if w in m.lower(): print(f"member {c}.{m}  ({KIND[e[0]]}{', ' + e[3] if e[3] else ''})"); n += 1
    for e, items in A["enums"].items():
        if w in e.lower(): print(f"enum   {e}"); n += 1
        for i in items:
            if w in i.lower(): print(f"item   Enum.{e}.{i}"); n += 1
    if not n: print("nothing found")
    return 0

# ---------------- check ----------------
GLOBAL_TYPES = {"workspace": "Workspace", "game": "DataModel"}
SKIP_SEC = {"RobloxScriptSecurity", "RobloxSecurity", "NotAccessibleSecurity", "LocalUserSecurity"}
def blocks(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    if path.endswith(".md"):
        for m in re.finditer(r"```(?:lua|luau)[^\n]*\n(.*?)```", t, re.S):
            yield t[:m.start(1)].count("\n") + 1, m.group(1)
    else: yield 1, t
def strip(line):  # drop comments and string contents (keep quotes so patterns on names still work where needed)
    line = re.sub(r"--.*$", "", line)
    return line
def check_code(code, line0, rel, out):
    A = api(); C, E = A["classes"], A["enums"]; types = dict(GLOBAL_TYPES)
    for i, raw in enumerate(code.split("\n")):
        ln = line0 + i; line = strip(raw); nostr = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', '""', line)
        for m in re.finditer(r"\bEnum\.(\w+)(?:\.(\w+))?", nostr):
            en, it = m.group(1), m.group(2)
            if en not in E: out.append(("ERROR", rel, ln, f"unknown Enum.{en}"))
            elif it and it not in E[en] and it not in ("GetEnumItems", "FromName", "FromValue"): out.append(("ERROR", rel, ln, f"unknown Enum.{en}.{it}"))
            elif it and it in E[en] and E[en][it][1]: out.append(("WARN", rel, ln, f"deprecated Enum.{en}.{it}"))
        for m in re.finditer(r"Instance\.new\(\s*[\"'](\w+)[\"']\s*(,)?", line):
            cn = m.group(1)
            if cn not in C: out.append(("ERROR", rel, ln, f"Instance.new: unknown class {cn}"))
            elif "NotCreatable" in C[cn]["tags"]: out.append(("WARN", rel, ln, f"Instance.new: {cn} is not creatable"))
            elif "Deprecated" in C[cn]["tags"]: out.append(("WARN", rel, ln, f"Instance.new: {cn} is deprecated"))
            if m.group(2): out.append(("WARN", rel, ln, "Instance.new with a parent argument (set Parent last instead)"))
        for m in re.finditer(r"GetService\(\s*[\"'](\w+)[\"']\s*\)", line):
            if m.group(1) not in C: out.append(("ERROR", rel, ln, f"GetService: unknown service {m.group(1)}"))
        for m in re.finditer(r"(?<![\w.:])(wait|spawn|delay)\s*\(", nostr): out.append(("WARN", rel, ln, f"global {m.group(1)}() is deprecated; use task.{m.group(1)}"))
        # variable types
        for m in re.finditer(r"(?:local\s+)?(\w+)(?:\s*:\s*\w+)?\s*=\s*Instance\.new\(\s*[\"'](\w+)[\"']", line): types[m.group(1)] = m.group(2)
        for m in re.finditer(r"(?:local\s+)?(\w+)\s*=\s*game:GetService\(\s*[\"'](\w+)[\"']\s*\)", line): types[m.group(1)] = m.group(2)
        for m in re.finditer(r"\b(\w+)\s*:\s*(\w+)\b(?!\s*\()", nostr):
            if m.group(2) in C and not re.search(r"[.:]\s*$", nostr[:m.start()]): types[m.group(1)] = m.group(2)
        for m in re.finditer(r"local\s+(\w+)\s*=\s*.*::\s*(\w+)\s*$", nostr):
            if m.group(2) in C: types[m.group(1)] = m.group(2)
        for m in re.finditer(r"local\s+(\w+)\s*=\s*(?!Instance\.new|game:GetService)", nostr):
            if not re.search(r"::\s*\w+\s*$", nostr) and not re.search(rf"local\s+{m.group(1)}\s*:\s*\w+", nostr): types.pop(m.group(1), None) if m.group(1) not in GLOBAL_TYPES else None
        # uses
        for m in re.finditer(r"(?<![\w.:\"'])(\w+)([.:])(\w+)\s*(\(|=(?!=)|:Connect|:Once|:Wait|:ConnectParallel)?", nostr):
            var, sep, mem, tail = m.groups()
            if var not in types or not tail: continue
            cls = types[var]
            if cls not in C: continue
            owner, e = find_member(cls, mem)
            if sep == ":" and tail == "(":
                if not e: out.append(("ERROR", rel, ln, f"{cls} has no method {mem} (variable {var})"))
                elif e[0] != "F": out.append(("ERROR", rel, ln, f"{cls}.{mem} is a {KIND[e[0]]}, not a method"))
            elif sep == "." and tail == "=":
                if not e: out.append(("ERROR", rel, ln, f"{cls} has no property {mem} (variable {var})"))
                elif e[0] == "P" and "ReadOnly" in e[3]: out.append(("ERROR", rel, ln, f"{cls}.{mem} is read-only"))
                elif e[0] == "F": out.append(("ERROR", rel, ln, f"{cls}.{mem} is a method; assignment is wrong"))
            elif sep == "." and tail.startswith(":"):
                if not e: out.append(("ERROR", rel, ln, f"{cls} has no event {mem} (variable {var})"))
                elif e[0] != "E": out.append(("ERROR", rel, ln, f"{cls}.{mem} is a {KIND[e[0]]}, not an event"))
            elif sep == "." and tail == "(":
                if e and e[0] == "F": out.append(("ERROR", rel, ln, f"{cls}.{mem} is a method; call it with a colon"))
            if e:
                if "Deprecated" in e[3]: out.append(("WARN", rel, ln, f"{cls}.{mem} is deprecated"))
                if e[4] and set(e[4].split("/")) & SKIP_SEC: out.append(("WARN", rel, ln, f"{cls}.{mem} needs {e[4]}; normal scripts cannot use it"))
def check(paths):
    out = []; files = 0; nblocks = 0
    for p in paths:
        walk = [(os.path.dirname(p), [], [os.path.basename(p)])] if os.path.isfile(p) else os.walk(p)
        for root, dirs, fs in walk:
            dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", "__pycache__", "node_modules")]
            for f in sorted(fs):
                if not f.endswith((".md", ".luau", ".lua")): continue
                fp = os.path.join(root, f); files += 1
                for line0, code in blocks(fp): nblocks += 1; check_code(code, line0, os.path.relpath(fp), out)
    errs = [o for o in out if o[0] == "ERROR"]; warns = [o for o in out if o[0] == "WARN"]
    for sev, rel, ln, msg in sorted(out, key=lambda o: (o[0] != "ERROR", o[1], o[2])): print(f"{sev:5} {rel}:{ln}: {msg}")
    print(json.dumps({"files": files, "code_blocks": nblocks, "errors": len(errs), "warnings": len(warns), "api_version": api()["studio_version"]}))
    return 1 if errs else 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    if a[0] == "update": update(); sys.exit(0)
    if a[0] == "enum": sys.exit(show_enum(a[1]))
    if a[0] == "search": sys.exit(search(a[1]))
    if a[0] == "check": sys.exit(check(a[1:]))
    sys.exit(show(a[0], "--all" in a))
