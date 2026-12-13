# Brain games site: plan (draft, 2026-12-13)

## Verdict
Possible, and a good fit. It reuses the UtilNest machine almost one to one: static site on GitHub Pages, a planner (Sonnet) writes a short spec, a builder (Haiku) writes one game, scripts validate it, the workflow deploys. Separate GitHub org and repo, so it never touches the utils site.

## Two honest corrections before we build
1. **No claim that games prevent dementia.** Evidence is mixed. Some trials of cognitive training (for example speed-of-processing training in the ACTIVE study) show benefits, but "plays our game, avoids dementia" is not provable, and saying it could break advertising rules and mislead people. Wording: "keep your mind active and enjoy it", plus a visible line "not a medical test or treatment". The site never scores anyone as "at risk".
2. **"Left brain / right brain" is a myth** as a way to pick games. Better: train different *skills*, which also use both hemispheres. Each game is tagged with one skill, and the site shows a weekly "balance" so people mix them.

## Audience and design rules
Adults 40+ and older, many non-technical. So:
- Big text, big buttons, high contrast, light/dark, keyboard and touch both work.
- No timers by default (optional "challenge mode"), no flashing, no punishing fail screens, no sign-up, no ads in the first versions.
- Sessions of 3-5 minutes. Difficulty adapts automatically (up after 3 wins, down after 2 misses).
- All progress is stored only in the browser (localStorage). Nothing is sent anywhere. Export/import of progress as a file for moving devices.

## Skills and first games (build order)
| Skill | Games |
|---|---|
| Memory | Card pairs, Sequence memory (Simon-style), What was missing?, Remember the shopping list |
| Attention | Spot the difference, Find the odd one, Focus tap (go / no-go) |
| Processing speed | Quick match (shape/colour), Number tap in order |
| Problem solving | Sliding tiles, Mini sudoku, Pattern next, Tower of Hanoi |
| Language | Word scramble, Missing letter, Category words, Proverb completion |
| Visual-spatial | Mirror drawing/shapes, Rotate to match, Maze, Jigsaw |
| Calm / mood | Colouring, Breathing pacer, Daily gratitude tick |

Start with 12 games (2 per skill), then 1-4 new games per day from the agent.

## Site features (small set)
- Home: "Today's 3 games" picked for skill balance, big Play buttons.
- Streak and gentle weekly summary (days played, skills covered). No leaderboards.
- Per-game page: what it trains in plain words, how to play, a tip for family members.
- Caregiver page: how to play together, seeing a doctor if worried (link to national dementia helpline pages, no diagnosis).
- Languages: English first, text kept in one file per game so translation is easy later.

## Architecture (copy of the UtilNest loop)
```
games/<slug>.html      one self-contained game fragment (vanilla JS, no libraries)
games.json             registry: slug, name, skill, difficulty range, description, how-to
backlog.json           ideas queue (agent refills when < 8 todo)
specs/<slug>.md        short spec the builder follows
scripts/validate_game.py   checks structure, no network calls, accessibility basics, uses shared engine API
scripts/promote.py     staging -> games, registry, backlog done
assets/engine.js       shared: adaptive difficulty, scoring, storage, sound on/off, keyboard focus helpers
build.py               fails on thin or broken pages
.github/workflows/deploy.yml, agent.yml
```
The shared `engine.js` is the key difference from utils. It keeps every game consistent (big buttons, progress saving, difficulty), so Haiku only writes the game rules and drawing, which is cheaper and safer.

## The agent
- Runs a few times a day, adds exactly one game per run (same hard cap and gate as the UtilNest plan).
- Planner picks the next game from the backlog (balanced across skills), writes a spec, Haiku builds it, scripts validate.
- **New automatic check a game needs:** a headless browser smoke test (Playwright) that opens the game, plays a scripted round and fails on console errors or a stuck screen. Utils were simple to verify; a game that loads but cannot be won is the main new risk.
- Hard rules: no network calls, no medical claims, no flashing above 3 per second, minimum 18px text, every control reachable by keyboard.
- Fun can't be judged by the agent, so you play each new game for a minute before it goes public, or the agent publishes to a "new" shelf first and you promote the good ones.

## Cost
Same as UtilNest: hosting free, about 0.05% of the weekly Pro pool per game with Haiku building. If the scheduled agent runs on the API instead, a game is roughly 100-150k Haiku tokens, around $0.02-0.05.

## Phases
1. **Setup (1 session):** new org, repo `<org>.github.io`, copy the UtilNest shell, theme for older users, `engine.js`.
2. **First 6 games by hand with the loop** to tune specs, engine and the validator.
3. **Smoke-test script + deploy workflow**, then 6 more games.
4. **Content pages** (about, caregiver, privacy, medical disclaimer), sitemap, Search Console.
5. **Enable the scheduled agent** with the token gate.
6. **Later:** translations, printable puzzle packs, optional gentle ads, optional family sharing link.

## Risks
- Medical-claim creep (the agent must never write benefit claims; validator greps for words like "prevent", "cure", "treat", "reduce risk").
- Game quality (frustrating or broken games): mitigated by smoke test, engine, and your play check.
- Audience is hard to reach by search; SEO angle is "free brain games for seniors / memory games online". Family members (adult children) are often the ones who find and share it.
- Privacy: tracking progress about a health-adjacent topic. Keep it local only and say so.

## Decisions needed from you
1. Site name and org name (ideas: BrainBloom, MindNest, SharpDays, Evergreen Minds). Check org name availability on GitHub.
2. Ads later or never? (I'd start with none.)
3. English only at first, or also another language?
4. OK to run in a new folder `D:\brain-games` with its own repo?
