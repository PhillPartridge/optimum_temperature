# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# optimum_temperature

Alerts the user when to open or close doors and windows to keep the house as cool
as possible. Most days it should do nothing at all — that is the point.

## How I want to work on this

I am learning as I go. Getting this finished quickly is not the goal, so:

- Be extremely concise. Sacrifice grammar for the sake of concision.
- **Do not batch up lots of work.** One step at a time, then stop and let me look
  at it. Small diffs I can actually read.
- **Slow down on each decision.** I would rather spend longer on a single choice
  and understand it than move through five choices quickly.
- **Explain the reasoning, not just the change.** Especially in the decision logic
  — that is the part I want to understand properly.
- **Flag trade-offs instead of silently picking.** If there is a real choice to be
  made, tell me what it is and what you would pick and why, and let me decide.
- Do not go and implement later steps of a plan just because the plan is agreed.
  Agreeing the design is not the same as asking for it all to be built.
- Make the plan extremely concise. Sacrifice grammar for the sake of concision.
- At the end of each plan, give me a list of unresolved questions to answer, if any.

## Project conventions

- `plan.txt`, `decision.txt`, `design.txt` are the working notes. Keep them plain text.
- Modules in `src/` import each other flatly (`from constants import Config`), so
  `src` needs to be on the path — `pyproject.toml` sets `pythonpath` for pytest,
  and `main.py` inserts it at startup.
- Cache/state files are JSON, one small module per file (`door_cache.py`,
  `location_cache.py`, `day_plan.py`).
- Config lives in the frozen `Config` dataclass in `src/constants.py`. Magic
  numbers belong there, not inline.

## Fixed decisions

- **Timezone is always `Europe/London`.** English time only — this is not going to
  be used anywhere else, so do not build timezone configurability. All stored
  timestamps should be tz-aware `Europe/London`.
- **Weather model is `ukmo_seamless`** (see README). Note it does *not* provide
  `precipitation_probability` — use `rain` (mm) and `weather_code` instead.
- **Cooling only.** Cooler outside than in means open up. There is no heating mode.
- The daily-max gate (`min_hot_temp`, 28°C) is the main efficiency mechanism:
  below it, the app should exit having made as few API calls as possible.

## Commands

- Install deps: `uv sync`
- Run the app: `uv run python main.py "<City>"` (e.g. `uv run python main.py "Manchester"`)
- Run all tests: `uv run pytest`
- Run one test file: `uv run pytest tests/test_decisions.py`
- Run a single test: `uv run pytest tests/test_decisions.py::test_opens_when_cooler_outside`
- Lint: `uv run ruff check .`

## Architecture

- `main.py` is the only entry point and orchestrator — CLI parsing, wiring the
  modules below together, and printing the alert. Decision and forecast logic
  never belong in `main.py` itself.
- Two-tier caching, both JSON files in the repo root:
  - `day_plan.json` (`day_plan.py`) — derived from a single forecast API call per
    London calendar day (`is_plan_stale` compares dates). Holds `forecast_max`,
    `is_hot_day`, the full `hourly` series, and precomputed `crossovers` (the
    hours today when the advice is predicted to flip). Disposable — safe to
    delete and regenerate.
  - `door_state.json` / `location.json` (`door_cache.py` / `location_cache.py`)
    — real-world state (is the door actually open, last resolved city) that must
    survive plan regeneration, unlike the day plan.
- Efficiency comes from two gates before any *live* weather call, per the
  cron run (see design.txt): `is_hot_day` from the cached plan, then
  `is_near_crossover` (within `crossover_window_minutes` of a predicted
  crossover). Most hourly runs on a hot day should still make 0 API calls.
- `decisions.py` is pure logic, no I/O. `to_open_door` is the single source of
  truth for "should the door be open" — reused both for the live check and for
  building the day's predicted `crossovers` (`build_crossovers`), so the two
  can never disagree except on input data. `_steady_run` smooths single-hour
  forecast blips using `sustained_hours`, so a crossover must hold for several
  consecutive forecast hours before it counts as real.
- `get_temp.py` wraps the `ukmo_seamless` open-meteo model behind a shared
  retrying/caching `requests` session (`_build_session`). `get_internal_temp`
  is currently hardcoded — Nest integration isn't built yet.
- `alerts.py` is unfinished. Its module comments describe the planned
  `should_alert` logic (cooldown, quiet hours, dedup) and the ntfy.sh send,
  none of which is wired into `main.py` yet.
- `plan.txt`, `decision.txt`, `design.txt` carry the reasoning behind decisions
  already made (including ones later reversed, with why) — check these before
  proposing a different approach to something they've already settled.
