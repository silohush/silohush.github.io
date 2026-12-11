#!/usr/bin/env python3
"""Create a job folder from Projects/_template. Usage: python3 Tools/new_project.py "<brief>" [--slug name]
Safe to rerun: an existing folder is never overwritten. Prints the folder path."""
import os, re, sys, shutil, datetime
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main():
    brief = sys.argv[1]; slug = sys.argv[sys.argv.index("--slug") + 1] if "--slug" in sys.argv else re.sub(r"[^a-z0-9]+", "-", brief.lower()).strip("-")[:40]
    rid = f"{datetime.date.today().isoformat()}-{slug}"; dst = os.path.join(V, "Projects", rid)
    if os.path.exists(dst): print(dst, "(exists, left untouched)"); return
    shutil.copytree(os.path.join(V, "Projects", "_template"), dst)
    for d in ("source", "exports", "previews", "evidence"): os.makedirs(os.path.join(dst, d), exist_ok=True)
    for root, _, fs in os.walk(dst):
        for f in fs:
            if f.endswith(".md"):
                p = os.path.join(root, f); t = open(p).read().replace("{{RUN_ID}}", rid).replace("{{BRIEF}}", brief).replace("{{DATE}}", datetime.date.today().isoformat()); open(p, "w").write(t)
    for f in os.listdir(dst):
        if f.endswith(".md"): os.rename(os.path.join(dst, f), os.path.join(dst, f"{rid} {f}"))
    print(dst)
if __name__ == "__main__": main()
