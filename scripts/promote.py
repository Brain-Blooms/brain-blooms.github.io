#!/usr/bin/env python3
"""python scripts/promote.py <slug>...  Moves staged games into games/, adds registry entries, marks backlog done."""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg_p, bl_p = os.path.join(ROOT, "games.json"), os.path.join(ROOT, "backlog.json")
reg = json.load(open(reg_p, encoding="utf-8")); bl = json.load(open(bl_p, encoding="utf-8"))
for slug in sys.argv[1:]:
    d = os.path.join(ROOT, "staging", slug)
    entry = json.load(open(os.path.join(d, "entry.json"), encoding="utf-8"))
    if any(g["slug"] == slug for g in reg): sys.exit(f"{slug} already in games.json")
    shutil.move(os.path.join(d, slug + ".html"), os.path.join(ROOT, "games", slug + ".html"))
    reg.append(entry)
    for b in bl:
        if b["slug"] == slug: b["status"] = "done"
    shutil.rmtree(d, ignore_errors=True)
    print("promoted", slug)
json.dump(reg, open(reg_p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
json.dump(bl, open(bl_p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
