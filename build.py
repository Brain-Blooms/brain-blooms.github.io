#!/usr/bin/env python3
"""Builds the BrainBloom static site into OUT_DIR (default _site). Standard library only.

Inputs: config.json, games.json (registry), games/<slug>.html (fragment: <style> + <script>),
        pages/*.html, assets/. Fails (exit 1) on thin or badly formed game pages.
"""
import html
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, os.environ.get("OUT_DIR", "_site"))
cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
games = json.load(open(os.path.join(ROOT, "games.json"), encoding="utf-8"))
SITE_URL = os.environ.get("SITE_URL", cfg["site_url"]).rstrip("/") + "/"
NAME = cfg["site_name"]
esc = html.escape
errors = []


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def words(s):
    return len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", s)))


def shell(title, desc, body, rel, root, jsonld="", extra_head=""):
    canon = SITE_URL + rel
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">
<link rel="stylesheet" href="{root}assets/style.css">
<script>try{{var d=document.documentElement,t=localStorage.getItem("bb.theme"),s=localStorage.getItem("bb.size");if(t)d.setAttribute("data-theme",t);if(s)d.setAttribute("data-size",s)}}catch(e){{}}</script>
{extra_head}{jsonld}
</head>
<body>
<a class="sr" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{root}">Brain<span>Bloom</span> 🌸</a>
<nav class="top" aria-label="Main"><a href="{root}">Games</a><a href="{root}families/">For families</a><a href="{root}about/">About</a></nav>
<button class="tool-btn" id="size-btn" type="button">Larger text</button>
<button class="tool-btn" id="theme-btn" type="button">Dark / light</button>
</div></header>
<main id="main"><div class="wrap">
{body}
</div></main>
<footer class="bottom"><div class="wrap">
<p>BrainBloom is for enjoyment and is not a medical test or treatment. If you are worried about memory, please talk to a doctor. Your progress is saved only in this browser.</p>
<p><a href="{root}about/">About</a> · <a href="{root}families/">For families</a> · <a href="{root}privacy/">Privacy</a></p>
</div></footer>
<script src="{root}assets/app.js"></script>
</body>
</html>
"""


def card(g, root):
    return (f'<article class="card" data-slug="{g["slug"]}" data-skill="{esc(g["skill"])}">'
            f'<span class="tag">{cfg["skills"][g["skill"]]["icon"]} {esc(g["skill"])}</span>'
            f'<h3>{esc(g["name"])}</h3><p>{esc(g["description"])}</p>'
            f'<span class="badge-done" hidden>✓ Played</span>'
            f'<a class="bb-btn" href="{root}games/{g["slug"]}/">Play</a></article>')


# ---------- game pages ----------
need = ["slug", "name", "skill", "title", "description", "how", "trains", "tip"]
slugs = set()
for g in games:
    for k in need:
        if not g.get(k):
            errors.append(f'{g.get("slug","?")}: registry field "{k}" missing')
    if g.get("skill") not in cfg["skills"]:
        errors.append(f'{g.get("slug")}: unknown skill {g.get("skill")}')
    if g["slug"] in slugs:
        errors.append(f'duplicate slug {g["slug"]}')
    slugs.add(g["slug"])
    frag_path = os.path.join(ROOT, "games", g["slug"] + ".html")
    if not os.path.exists(frag_path):
        errors.append(f'{g["slug"]}: games/{g["slug"]}.html missing')
        continue
    frag = open(frag_path, encoding="utf-8").read()
    how_list = g["how"] if isinstance(g["how"], list) else [g["how"]]
    prose = " ".join(how_list + [g["trains"], g["tip"]])
    if words(prose) < 90:
        errors.append(f'{g["slug"]}: how/trains/tip text too thin ({words(prose)} words, need 90)')
    low = (prose + " " + g["description"] + " " + g["title"]).lower()
    for bad in cfg["banned_words"]:
        if bad in low:
            errors.append(f'{g["slug"]}: banned medical-claim word "{bad.strip()}" in text')
    if len(g["title"]) > 60:
        errors.append(f'{g["slug"]}: title over 60 chars')
    if not 70 <= len(g["description"]) <= 160:
        errors.append(f'{g["slug"]}: description must be 70-160 chars (is {len(g["description"])})')

    root = "../../"
    steps = "".join(f"<li>{esc(s)}</li>" for s in (g["how"] if isinstance(g["how"], list) else [g["how"]]))
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": g["name"],
                     "description": g["description"], "applicationCategory": "GameApplication",
                     "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}})
    body = f"""<p><a href="{root}">← All games</a></p>
<h1>{esc(g["name"])}</h1>
<p class="lead">{esc(g["description"])}</p>
<section class="stage-wrap" aria-label="Game">
<div class="stage-top"><span id="level-badge">Level 1 of 10</span><span class="tag">{cfg["skills"][g["skill"]]["icon"]} {esc(g["skill"])}</span></div>
<p id="bb-status" class="sr" role="status" aria-live="polite"></p>
<div id="game"></div>
<div id="result" hidden></div>
</section>
<section class="prose">
<h2>How to play</h2><ol>{steps}</ol>
<h2>What it exercises</h2><p>{esc(g["trains"])}</p>
<h2>A tip for playing together</h2><p>{esc(g["tip"])}</p>
</section>
<p class="notice">For enjoyment only. Not a medical test or treatment.</p>
<script src="{root}assets/engine.js"></script>
{frag}"""
    write(f'games/{g["slug"]}/index.html',
          shell(g["title"] + " | " + NAME, g["description"], body, f'games/{g["slug"]}/', root,
                f'<script type="application/ld+json">{ld}</script>'))

# ---------- home ----------
root = ""
by_skill = {}
for g in games:
    by_skill.setdefault(g["skill"], []).append(g)
pills = "".join(f'<span class="skill" data-skill-pill="{esc(s)}">{v["icon"]} {esc(s)}</span>' for s, v in cfg["skills"].items())
chips = '<button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
    f'<button class="chip" type="button" data-filter="{esc(s)}" aria-pressed="false">{cfg["skills"][s]["icon"]} {esc(s)}</button>'
    for s in cfg["skills"] if s in by_skill)
home_data = json.dumps([{"slug": g["slug"], "skill": g["skill"]} for g in games]).replace("</", "<\\/")
body = f"""<section class="hero">
<h1>Keep your mind busy, the friendly way</h1>
<p>Short, calming brain games. No sign-up, no timers, no pressure. Just a few happy minutes a day.</p>
<div class="stats"><span class="stat" id="stat-streak">0 day streak</span><span class="stat" id="stat-week">0 of the last 7 days played</span><span class="stat">{len(games)} games</span></div>
</section>
<h2>Today's three</h2>
<p class="lead">One game from each of three different skills. They change every day.</p>
<div class="cards" id="today-list"></div>
<h2>Skills you have used this week</h2>
<div class="skillbar">{pills}</div>
<h2>All games</h2>
<div class="chips" role="group" aria-label="Filter by skill">{chips}</div>
<div class="cards" id="all-games">{"".join(card(g, root) for g in games)}</div>
<p class="notice">BrainBloom is for enjoyment only. It is not a medical test or treatment, and it cannot say anything about your health. See <a href="families/">For families</a>.</p>
<script type="application/json" id="home-data">{home_data}</script>"""
ld = json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE_URL})
write("index.html", shell(f"{NAME}: free brain games for seniors and everyone", cfg["tagline"], body, "", root,
                          f'<script type="application/ld+json">{ld}</script>'))

# ---------- static pages ----------
page_titles = {"about": "About BrainBloom", "privacy": "Privacy", "families": "For families and carers"}
for name, title in page_titles.items():
    src = open(os.path.join(ROOT, "pages", name + ".html"), encoding="utf-8").read().replace("__ROOT__", "../")
    write(f"{name}/index.html", shell(f"{title} | {NAME}", cfg["tagline"], src, f"{name}/", "../"))
write("404.html", shell(f"Page not found | {NAME}", "Page not found", '<h1>Page not found</h1><p><a href="/">Back to all games</a></p>', "404.html", "/"))

# ---------- assets, sitemap, robots ----------
shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"), dirs_exist_ok=True)
urls = [""] + [f'games/{g["slug"]}/' for g in games] + [f"{n}/" for n in page_titles]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"<url><loc>{SITE_URL}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")

if errors:
    print("BUILD FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"Built {len(games)} games, {len(urls)} URLs into {OUT}")
