#!/usr/bin/env python3
"""Search the vault's notes by words and print the best matches with their paths.
Usage: python3 Tools/find.py "slash trail hit frame" [--hub vfx] [--type recipe] [-n 12] [--json]
Scoring: title x6, tags x3, headings x2, body x1, weighted by rarity of the word. Plural and -ing endings are folded."""
import os, re, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hubs
STOP = set("the a an and or of to in for on with by is are be as at it this that from how what when do not use".split())
def toks(s):
    out = []
    for w in re.findall(r"[a-z0-9]+", s.lower()):
        if w in STOP or len(w) < 2: continue
        for suf in ("ing", "es", "s"):
            if len(w) > len(suf) + 3 and w.endswith(suf): w = w[:-len(suf)]; break
        out.append(w)
    return out
def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): print(__doc__); sys.exit(2)
    q = toks(a[0]); opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    hub, typ, n = opt("--hub"), opt("--type"), int(opt("-n", 12))
    notes = hubs.scan(); docs = {}
    for s, x in notes.items():
        body = x["text"]; heads = " ".join(re.findall(r"^#+\s*(.+)$", body, re.M))
        docs[s] = (toks(s), toks(x["tags"]), toks(heads), toks(body))
    N = len(docs); df = {}
    for s, parts in docs.items():
        for w in set(parts[3]) | set(parts[0]): df[w] = df.get(w, 0) + 1
    res = []
    for s, (ti, ta, he, bo) in docs.items():
        x = notes[s]
        if hub and x["group"] != hub: continue
        if typ and hubs.kind_of(s, x["type"]) != typ: continue
        sc = 0.0; hit = 0
        for w in q:
            idf = math.log(1 + N / (1 + df.get(w, 0)))
            f = 6 * ti.count(w) + 3 * ta.count(w) + 2 * he.count(w) + min(bo.count(w), 8) / (1 + len(bo) / 600)
            if f: hit += 1
            sc += idf * f
        if hit: res.append((sc * (hit / len(q)) ** 2, s))
    res.sort(reverse=True)
    if "--json" in a:
        print(json.dumps([{"note": s, "path": notes[s]["rel"], "score": round(sc, 2), "hub": notes[s]["group"], "status": notes[s]["status"]} for sc, s in res[:n]], indent=1)); return
    if not res: print("no match; try fewer or different words"); return
    for sc, s in res[:n]:
        x = notes[s]; print(f"{sc:7.1f}  {x['rel']}\n         [{x['group']}, {x['status'] or 'no status'}] {x['use'][:140]}")
if __name__ == "__main__": main()
