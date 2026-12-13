#!/usr/bin/env python3
"""Safety/quality gate for game fragments. Standard library only.

- Rejects network access, dynamic code execution and external scripts inside games/*.html.
- Runs `node --check` on each inline <script> when node is installed (skipped otherwise).
Exit code 1 on any problem.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNED = [
    (r"\bfetch\s*\(", "fetch()"),
    (r"XMLHttpRequest", "XMLHttpRequest"),
    (r"\beval\s*\(", "eval()"),
    (r"new\s+Function\s*\(", "new Function()"),
    (r"document\.write", "document.write"),
    (r"\blocalStorage\b|\bsessionStorage\b", "web storage"),
    (r"\bimport\s*\(", "dynamic import()"),
    (r"new\s+WebSocket\s*\(", "new WebSocket()"),
    (r"https?://", "http(s) URL in script"),
]

node = shutil.which("node")
if not node:  # fall back to an fnm-installed Node on Windows dev machines
    import glob as _g
    found = sorted(_g.glob(os.path.expanduser("~/AppData/Roaming/fnm/node-versions/*/installation/node.exe")))
    node = found[-1] if found else None
problems = []
files = sorted(glob.glob(os.path.join(ROOT, "games", "*.html")))

for path in files:
    name = os.path.basename(path)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if re.search(r"<script[^>]*\bsrc\s*=", text, re.I):
        problems.append(f"{name}: <script src> is not allowed")
    if not re.search(r"Bloom\.game\(", text) or not re.search(r"auto\s*:", text):
        problems.append(f"{name}: must call Bloom.game(...) with an auto: hook")
    for i, m in enumerate(re.finditer(r"<script[^>]*>(.*?)</script>", text, re.S | re.I)):
        code = m.group(1)
        for pattern, label in BANNED:
            if re.search(pattern, code):
                problems.append(f"{name}: banned construct in script: {label}")
        if node and code.strip():
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
                tmp.write(code)
            try:
                r = subprocess.run([node, "--check", tmp.name], capture_output=True, text=True)
                if r.returncode:
                    problems.append(f"{name}: JavaScript syntax error:\n{r.stderr.strip()}")
            finally:
                os.unlink(tmp.name)

if node:  # the site-wide script must also be syntactically valid
    for js in sorted(glob.glob(os.path.join(ROOT, "assets", "*.js"))):
        r = subprocess.run([node, "--check", js], capture_output=True, text=True)
        if r.returncode:
            problems.append(f"{os.path.basename(js)}: JavaScript syntax error:\n{r.stderr.strip()}")

if problems:
    print("CHECK FAILED:\n  - " + "\n  - ".join(problems), file=sys.stderr)
    sys.exit(1)
print(f"Checked {len(files)} fragments" + ("" if node else " (node not found: syntax check skipped)") + " - OK")
