#!/usr/bin/env python3
"""Plays every built game to a WIN in a headless browser. Fails on console errors, stuck rounds or no win.
Usage: python scripts/smoke_test.py [slug...]   (needs a built _site, `pip install playwright`;
on CI also `playwright install chromium`). Locally it uses installed Edge/Chrome."""
import json, os, sys, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = os.path.join(ROOT, os.environ.get("OUT_DIR", "_site"))
games = [g["slug"] for g in json.load(open(os.path.join(ROOT, "games.json"), encoding="utf-8"))]
only = sys.argv[1:] or games

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

failed = []
with sync_playwright() as p:
    try: browser = p.chromium.launch()
    except Exception:
        browser = p.chromium.launch(channel="msedge") if os.name == "nt" else p.chromium.launch(channel="chrome")
    for slug in only:
        page = browser.new_page(viewport={"width": 390, "height": 800})  # phone-sized: buttons must stay usable
        errs = []
        page.on("console", lambda m, e=errs: e.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda x, e=errs: e.append(str(x)))
        page.goto(f"http://127.0.0.1:{port}/games/{slug}/")
        try:
            for round_no in range(2):  # two rounds proves "Play again" works too
                res = page.evaluate("() => Bloom._auto()")
                if not res.get("won"): errs.append(f"round {round_no+1}: auto-play did not win")
                page.wait_for_selector("#play-again", timeout=5000)
                if round_no == 0: page.click("#play-again")
        except Exception as ex:
            errs.append("stuck or crashed: " + str(ex)[:200])
        print(("FAIL " if errs else "ok   ") + slug + ("  " + "; ".join(errs) if errs else ""))
        if errs: failed.append(slug)
        page.close()
    browser.close()
sys.exit(1 if failed else 0)
