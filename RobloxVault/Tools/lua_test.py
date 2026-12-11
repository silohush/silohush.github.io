#!/usr/bin/env python3
"""Run pure-logic Lua/Luau-compatible tests under Lua 5.x via lupa. Usage: python3 Tools/lua_test.py <dir-or-file> [--json out.json]
Test files are *_test.lua and may call: test(name, fn), eq(a, b, msg), truthy(v, msg), throws(fn). They `require` sibling modules via dofile-style loader `load_module(path)`.
HONEST LIMIT: this is Lua 5.x (lupa), not Luau and not Roblox. It proves logic, not Roblox API behavior (DataStoreService, Remotes, Instances).
Keep tested modules free of Roblox globals: inject services (store, clock, wait) as parameters."""
import sys, os, json
from lupa import LuaRuntime

PRE = r'''
RESULTS = {}
function test(name, fn)
  local ok, err = pcall(fn)
  RESULTS[#RESULTS + 1] = {name = name, ok = ok, err = (not ok) and tostring(err) or ""}
end
function eq(a, b, msg)
  if a ~= b then error((msg or "eq") .. ": expected " .. tostring(b) .. " got " .. tostring(a), 2) end
end
function truthy(v, msg) if not v then error(msg or "expected truthy", 2) end end
function throws(fn) local ok = pcall(fn); if ok then error("expected an error", 2) end end
'''

def run_file(path):
    lua = LuaRuntime(unpack_returned_tuples=True); lua.execute(PRE)
    d = os.path.dirname(os.path.abspath(path))
    lua.execute(f'''function load_module(name) local f = assert(loadfile("{d.replace(os.sep, "/")}/" .. name .. ".lua")); return f() end''')
    try: lua.execute(open(path).read())
    except Exception as e: return [{"name": "<load>", "ok": False, "err": str(e)}]
    res = lua.eval("RESULTS"); return [{"name": r["name"], "ok": bool(r["ok"]), "err": r["err"]} for r in res.values()]

if __name__ == "__main__":
    t = sys.argv[1]; files = [t] if os.path.isfile(t) else sorted(os.path.join(r, f) for r, _, fs in os.walk(t) for f in fs if f.endswith("_test.lua"))
    out = {}; bad = 0
    for f in files:
        rs = run_file(f); out[os.path.relpath(f)] = rs
        for r in rs:
            print(("PASS " if r["ok"] else "FAIL ") + os.path.basename(f) + " :: " + r["name"] + ("" if r["ok"] else "  -> " + r["err"])); bad += not r["ok"]
    out["_runtime"] = "lupa/Lua 5.x (not Luau, not Roblox)"
    if "--json" in sys.argv: json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    print(f"{sum(len(v) for k, v in out.items() if k != '_runtime') - bad} passed, {bad} failed"); sys.exit(1 if bad else 0)
