from datetime import datetime, timedelta

from constants import LONDON, Rules
from door_cache import load_cached_door_state

# the doors are always shut overnight, so every plan starts from closed. this
# keeps a day's plan a function of the forecast alone, and nothing else.
OVERNIGHT_STATE = False


def to_open_door(
    internal_temp: float,
    external_temp: float,
    is_open: bool,
    rules: Rules = Rules(),
) -> bool:
    # the house is already cool enough - keep it that way, however cold it is out
    if internal_temp <= rules.min_internal_temp:
        return False

    delta: float = internal_temp - external_temp

    # cooler outside than in, so opening up lets the heat out
    if delta >= rules.temp_deadband:
        return True

    # hotter outside than in, opening up would only warm the house
    if delta <= -rules.temp_deadband:
        return False

    # within the deadband, stay as we are rather than flapping
    return is_open


def is_door_open() -> bool:
    door_state: dict = load_cached_door_state()
    if not door_state:
        return False
    return door_state["is_open"]


def parse_hour(time_string: str) -> datetime:
    """Forecast times come back as local wall-clock, so pin them to London."""
    return datetime.fromisoformat(time_string).replace(tzinfo=LONDON)


def _steady_run(advice: list[bool], sustained_hours: int) -> list[bool]:
    """Absorb any run of advice too short to be worth acting on.

    A single hour the wrong side of the line is forecast noise, not a reason to
    get up and shut the windows. Smoothing the series *before* looking for
    changes means the changes we do find already alternate open/close properly.
    """
    steady = list(advice)

    index = 1
    while index < len(steady):
        if steady[index] == steady[index - 1]:
            index += 1
            continue

        run_end = index
        while run_end < len(steady) and steady[run_end] == steady[index]:
            run_end += 1

        if run_end - index < sustained_hours:
            for hour in range(index, run_end):
                steady[hour] = steady[index - 1]

        index = run_end

    return steady


def build_crossovers(
    hourly: list[dict],
    internal_temp: float,
    rules: Rules = Rules(),
) -> list[dict]:
    """The moments today when the advice changes, worked out from the forecast.

    Internal temp is held constant across the day - we cannot know what the house
    will be doing at 3pm. That makes these times approximate, which is why the
    live check near each one exists to pin down the real moment.
    """
    # the overnight state leads the series, so that a change during the very
    # first hour is spotted like any other
    state = OVERNIGHT_STATE
    advice: list[bool] = [state]
    for hour in hourly:
        state = to_open_door(internal_temp, hour["temp"], state, rules)
        advice.append(state)

    steady = _steady_run(advice, rules.sustained_hours)

    return [
        {
            "time": hourly[index - 1]["time"],
            "advice": "open" if steady[index] else "close",
            "external": hourly[index - 1]["temp"],
        }
        for index in range(1, len(steady))
        if steady[index] != steady[index - 1]
    ]


def next_crossover(crossovers: list[dict], now: datetime) -> dict | None:
    for crossover in crossovers:
        if parse_hour(crossover["time"]) > now:
            return crossover
    return None


def is_near_crossover(
    crossovers: list[dict],
    now: datetime,
    rules: Rules = Rules(),
) -> bool:
    """Is it worth spending a live API call yet?"""
    window = timedelta(minutes=rules.crossover_window_minutes)
    return any(
        abs(parse_hour(crossover["time"]) - now) <= window for crossover in crossovers
    )


def is_temp_high_enough(forecast_max_temp: float, rules: Rules = Rules()) -> bool:
    return forecast_max_temp >= rules.min_hot_temp


def is_plan_stale(plan: dict, now: datetime) -> bool:
    """A plan is only good for the London calendar day it was built on."""
    return plan.get("date") != now.date().isoformat()


def build_plan(
    hourly: list[dict],
    internal_temp: float,
    now: datetime,
    rules: Rules = Rules(),
) -> dict:
    """Turn today's forecast into the one thing main.py needs to check per run."""
    forecast_max = max(hour["temp"] for hour in hourly)

    return {
        "date": now.date().isoformat(),
        "forecast_max": forecast_max,
        "is_hot_day": is_temp_high_enough(forecast_max, rules),
        "generated_at": now.isoformat(),
        "briefing_sent": False,
        "hourly": hourly,
        "crossovers": build_crossovers(hourly, internal_temp, rules),
    }
