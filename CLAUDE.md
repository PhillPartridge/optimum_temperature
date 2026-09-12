# optimum_temperature

Alerts the user when to open or close doors and windows to keep the house as cool
as possible. Most days it should do nothing at all — that is the point.

## How I want to work on this

I am learning as I go. Getting this finished quickly is not the goal, so:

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
