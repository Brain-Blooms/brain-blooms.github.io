# AGENT.md: how BrainBloom grows itself

Each run adds exactly ONE new game, then pushes. Planner (Sonnet) picks and verifies; Builder (Haiku subagent) writes the game.

## Run procedure
1. **Sync and pick (planner).** `git pull --ff-only`. Read `backlog.json`, pick the first `todo` item, but prefer the skill with the fewest games in `games.json` (keep skills balanced). Slug must not exist in `games.json`. If fewer than 8 `todo` remain, append ~8 new ideas: calm, no timers, playable in 3-5 minutes by older adults, distinct from existing games, skills spread evenly.
2. **Spec (planner, <= 30 lines)** in `specs/<slug>.md`: name, skill, rules, how difficulty scales across levels 1-10, UI controls, the win condition, what `auto` does, and which reference game to copy (`games/card-pairs.html`, `sequence-memory.html`, `word-scramble.html`).
3. **Build (Haiku subagent)**, prompt: "Read docs/BUILD_GUIDE.md, specs/<slug>.md and the reference game it names. Create staging/<slug>/<slug>.html and staging/<slug>/entry.json exactly as the guide says, then run `python scripts/validate_game.py <slug>` until it prints PASS. Touch no other file. Report PASS or the remaining errors." Allow one retry via SendMessage; after two failures mark the backlog item `blocked` with a `note`, push only `backlog.json`, stop.
4. **Verify (planner).** `python scripts/promote.py <slug>`, `python build.py`, `python scripts/check_js.py`, `python scripts/smoke_test.py <slug>` (all must pass). `git diff --stat` may only show `games/<slug>.html`, `games.json`, `backlog.json`, `specs/<slug>.md`. Skim the script for logic that contradicts the spec.
5. **Ship.** `git add -A && git commit -m "Add <name>" && git push`. GitHub Actions deploys. One game per run, then stop.

## Hard rules
- No network calls, storage, ads or trackers in games. No medical claims, ever (the validator checks the words; also use judgment: no "prevents", "protects against", "improves memory by X%").
- Gentle by design: no countdowns that end a round, no flashing, no scoreboards, large targets, keyboard accessible.
- Never edit `build.py`, `assets/*`, `config.json`, workflows or existing games in a game run. Put problems in `NOTES.md`.
- New games land on the site immediately; the human reviews them afterwards and may remove or fix any game.
