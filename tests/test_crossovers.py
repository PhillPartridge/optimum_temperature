from datetime import datetime

from constants import LONDON, Rules
from decisions import (
    build_crossovers,
    build_plan,
    is_near_crossover,
    is_plan_stale,
    next_crossover,
    parse_hour,
)

RULES = Rules()


def hourly(*temps: float, start_hour: int = 0) -> list[dict]:
    """Build a forecast series from bare temperatures, one per hour."""
    return [
        {
            "time": f"2026-08-30T{start_hour + offset:02d}:00",
            "temp": temp,
            "rain_mm": 0.0,
            "weather_code": 0,
        }
        for offset, temp in enumerate(temps)
    ]


def london(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 8, 30, hour, minute, tzinfo=LONDON)


def test_a_flat_cold_day_has_one_crossover():
    # doors start shut overnight, and it is cool enough to open all day
    crossovers = build_crossovers(hourly(15.0, 15.0, 15.0, 15.0), internal_temp=25.0)

    assert [c["advice"] for c in crossovers] == ["open"]


def test_a_day_that_never_justifies_opening_has_none():
    crossovers = build_crossovers(hourly(30.0, 31.0, 32.0, 33.0), internal_temp=25.0)

    assert crossovers == []


def test_morning_close_and_evening_open():
    # cool early, hot through the middle, cooling off again by the end
    temps = hourly(16.0, 17.0, 22.0, 24.0, 25.0, 24.0, 18.0, 17.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    assert [(c["time"][-5:], c["advice"]) for c in crossovers] == [
        ("00:00", "open"),
        ("02:00", "close"),
        ("06:00", "open"),
    ]


def test_a_one_hour_spike_is_ignored():
    # 22.0 for a single hour is forecast noise, not a reason to shut up the house
    temps = hourly(15.0, 15.0, 22.0, 15.0, 15.0, 15.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    assert [c["advice"] for c in crossovers] == ["open"]


def test_a_sustained_change_is_believed():
    # the same spike held for two hours is real, and we act on it
    temps = hourly(15.0, 15.0, 22.0, 22.0, 15.0, 15.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    assert [c["advice"] for c in crossovers] == ["open", "close", "open"]


def test_a_longer_sustain_rule_collapses_the_whole_day():
    # every run here is two hours long, so demanding three leaves nothing worth
    # acting on and the day stays as it started - shut
    temps = hourly(15.0, 15.0, 22.0, 22.0, 15.0, 15.0)
    crossovers = build_crossovers(
        temps, internal_temp=20.0, rules=Rules(sustained_hours=3)
    )

    assert crossovers == []


def test_next_crossover_skips_ones_already_passed():
    temps = hourly(16.0, 17.0, 22.0, 24.0, 25.0, 24.0, 18.0, 17.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    assert next_crossover(crossovers, london(3))["time"][-5:] == "06:00"


def test_next_crossover_returns_none_once_the_day_is_done():
    temps = hourly(16.0, 17.0, 22.0, 24.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    assert next_crossover(crossovers, london(23)) is None


def test_near_a_crossover_within_the_window():
    temps = hourly(16.0, 17.0, 22.0, 24.0, 25.0, 24.0, 18.0, 17.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    # the close is at 02:00, so an hour beforehand counts as near
    assert is_near_crossover(crossovers, london(1, 30)) is True


def test_not_near_a_crossover_in_the_dead_middle():
    temps = hourly(16.0, 17.0, 22.0, 24.0, 25.0, 24.0, 18.0, 17.0)
    crossovers = build_crossovers(temps, internal_temp=20.0)

    # 04:00 sits between the 02:00 close and the 06:00 open - no call needed
    assert is_near_crossover(crossovers, london(4)) is False


def test_forecast_times_are_treated_as_london_time():
    assert parse_hour("2026-08-30T13:00") == london(13)


def test_a_missing_plan_is_stale():
    assert is_plan_stale({}, london(8)) is True


def test_a_plan_from_a_different_day_is_stale():
    assert is_plan_stale({"date": "2026-08-29"}, london(8)) is True


def test_a_plan_from_today_is_not_stale():
    assert is_plan_stale({"date": "2026-08-30"}, london(8)) is False


def test_build_plan_bundles_forecast_and_crossovers():
    temps = hourly(16.0, 17.0, 22.0, 24.0, 25.0, 24.0, 18.0, 17.0)

    plan = build_plan(temps, internal_temp=20.0, now=london(7))

    assert plan["date"] == "2026-08-30"
    assert plan["forecast_max"] == 25.0
    assert plan["is_hot_day"] is False  # 25.0 is below the default 28.0 gate
    assert plan["briefing_sent"] is False
    assert plan["hourly"] == temps
    assert plan["crossovers"] == build_crossovers(temps, internal_temp=20.0)


def test_build_plan_flags_a_hot_day():
    temps = hourly(29.0, 30.0, 31.0)

    plan = build_plan(temps, internal_temp=20.0, now=london(7))

    assert plan["is_hot_day"] is True
