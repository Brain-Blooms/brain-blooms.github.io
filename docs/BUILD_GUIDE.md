# Build guide for a BrainBloom game (read this, the spec, and one reference game)

Create exactly two files in `staging/<slug>/`:
1. `<slug>.html`: a fragment with an optional `<style>` and ONE `<script>`. NO `<html>`, `<head>`, `id="game"` (the page provides `<div id="game">`, `#result`, headings, how-to text).
2. `entry.json`: registry entry (fields below).

Reference games: `games/card-pairs.html` (grid + clicks), `games/sequence-memory.html` (timed playback), `games/word-scramble.html` (build an answer).

## Engine API (`window.Bloom`, already loaded, do not redefine)
- `Bloom.game(slug, start, {auto})`: registers the game. `start(round)` is called for every round.
  - `round.root`: element to fill (already empty). `round.level`: 1..10, adapts automatically. Scale difficulty with it.
  - `round.end(won, note)`: call exactly once. Shows the result and a "Play again" button. `note` is one short sentence.
  - `auto(round)`: REQUIRED. Plays a WINNING round by calling `.click()` on the real controls (it may read your own closure variables). It must work at level 1.
- Helpers: `Bloom.el(tag, attrs, kids)` (attrs: class, text, onclick..., aria-*), `Bloom.shuffle`, `Bloom.pick`, `Bloom.rand(a,b)`, `Bloom.sleep(ms)`, `Bloom.say(text)` (screen reader announce).
- Shared CSS classes: `.bb-btn` (big button, `.alt` for secondary), `.bb-tile` (big square button; add `.good`, `.bad`, `.lit`), `.bb-grid`, `.bb-row`, `.bb-info` (status line above the game). CSS variables: `--ink --bg --card --accent --good --bad --warm --muted --line`.

## Rules (the validator and smoke test enforce most of them)
- Plain JavaScript in one IIFE. No libraries, no `fetch`/XHR, no `localStorage` (the engine saves progress), no URLs, no `eval`.
- Everything works with mouse, touch AND keyboard: use `<button>` elements. Min 56px targets, 20px+ text. Use `aria-label` where a symbol is the only content.
- No timers that cause a loss. No flashing faster than once per second. Never rely on colour alone (add a symbol or text).
- Win/lose must be gentle: a loss just ends the round; the engine lowers the level after 2 losses.
- Difficulty must change with `round.level` (1 = very easy, 10 = hard).
- Mobile first: must fit a 390px wide screen.

## entry.json fields (all required)
```
slug, name, skill (Memory | Attention | Speed | Problem solving | Language | Visual-spatial | Calm)
title        <= 60 chars, includes the main search phrase, e.g. "Card Pairs: free memory matching game"
description  70-160 chars, says it is free and what you do
how          array of 3-6 short steps (strings)
trains       2-4 sentences: which everyday skill it exercises, in plain words
tip          2-3 sentences: how a family member can play along
```
`how + trains + tip` together must be at least 90 words.
**Forbidden words anywhere in the text** (no medical claims): prevent, cure, treat, treatment, diagnos, heal, "reduce your risk", "clinically proven". Say "exercises" / "keeps you engaged" instead.

## Check your work
`python scripts/validate_game.py <slug>` must print PASS. Fix errors and re-run.
