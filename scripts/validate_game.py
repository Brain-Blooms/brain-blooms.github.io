#!/usr/bin/env python3
"""Validate a staged game: python scripts/validate_game.py <slug>. Prints PASS or the problems."""
import json, os, re, shutil, subprocess, sys, tempfile, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug = sys.argv[1] if len(sys.argv) > 1 else ""
d = os.path.join(ROOT, "staging", slug)
cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
errs = []
frag_p, entry_p = os.path.join(d, slug + ".html"), os.path.join(d, "entry.json")
if not os.path.exists(frag_p): errs.append(f"missing {frag_p}")
if not os.path.exists(entry_p): errs.append(f"missing {entry_p}")
if errs:
    print("FAIL\n" + "\n".join(errs)); sys.exit(1)

try:
    e = json.load(open(entry_p, encoding="utf-8"))
except Exception as ex:
    print("FAIL\nentry.json is not valid JSON: " + str(ex)); sys.exit(1)
for k in ["slug", "name", "skill", "title", "description", "how", "trains", "tip"]:
    if not e.get(k): errs.append(f"entry.json: missing {k}")
if e.get("slug") != slug: errs.append("entry.json slug must equal the folder name")
if e.get("skill") not in cfg["skills"]: errs.append(f"skill must be one of {list(cfg['skills'])}")
if not isinstance(e.get("how"), list) or len(e.get("how", [])) < 3: errs.append("how must be a list of at least 3 short steps")
if len(e.get("title", "")) > 60: errs.append("title over 60 chars")
if not 70 <= len(e.get("description", "")) <= 160: errs.append("description must be 70-160 chars")
text = " ".join([str(e.get(k, "")) for k in ["title", "description", "trains", "tip"]] + [str(x) for x in e.get("how", [])]).lower()
for bad in cfg["banned_words"]:
    if bad in text: errs.append(f'banned medical-claim word "{bad.strip()}" in entry text')
prose = len(re.findall(r"\w+", " ".join([str(x) for x in e.get("how", [])] + [e.get("trains", ""), e.get("tip", "")])))
if prose < 90: errs.append(f"how+trains+tip is {prose} words, need at least 90")

frag = open(frag_p, encoding="utf-8").read()
if not re.search(r"Bloom\.game\(\s*['\"]" + re.escape(slug) + r"['\"]", frag): errs.append(f'fragment must call Bloom.game("{slug}", ...)')
if not re.search(r"auto\s*:", frag): errs.append("fragment needs an auto: hook that plays a winning round via real clicks")
if re.search(r"<script[^>]*\bsrc\s*=", frag, re.I): errs.append("<script src> not allowed")
for pat, label in [(r"\bfetch\s*\(", "fetch"), (r"XMLHttpRequest", "XMLHttpRequest"), (r"\beval\s*\(", "eval"),
                   (r"new\s+Function\s*\(", "new Function"), (r"document\.write", "document.write"),
                   (r"localStorage|sessionStorage", "web storage (use Bloom only)"), (r"https?://", "URL"),
                   (r"setInterval\s*\([^)]*,\s*(?:[0-9]|[1-3][0-9]{2})\s*\)", "interval under 400ms (flashing)")]:
    if re.search(pat, frag): errs.append(f"banned: {label}")
if "id=\"game\"" in frag: errs.append('do not add id="game": the page provides it')

node = shutil.which("node") or next(iter(sorted(glob.glob(os.path.expanduser("~/AppData/Roaming/fnm/node-versions/*/installation/node.exe")))[::-1]), None)
if node:
    for m in re.finditer(r"<script[^>]*>(.*?)</script>", frag, re.S | re.I):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
            t.write(m.group(1))
        r = subprocess.run([node, "--check", t.name], capture_output=True, text=True); os.unlink(t.name)
        if r.returncode: errs.append("JS syntax error: " + r.stderr.strip()[:400])
print("PASS" if not errs else "FAIL\n" + "\n".join("- " + x for x in errs))
sys.exit(1 if errs else 0)
