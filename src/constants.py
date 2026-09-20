import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo

# this only ever runs in England, so the timezone is fixed rather than configurable
LONDON = ZoneInfo("Europe/London")

# State lives outside the repo. A bare relative path resolves against the working
# directory, and cron runs with that set to $HOME, so the app would quietly keep a
# second set of files there and forget the door state on every run.
# ~/.local/state is the XDG home for facts a program keeps between runs and cannot
# recompute - which is exactly what door_state.json holds.
_STATE_HOME = os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state"
STATE_DIR = Path(_STATE_HOME) / "optimum_temperature"


@dataclass(frozen=True)
class Config:
    """How we talk to the outside world. Changes when a provider does."""

    nest_api: str = ""
    weather_url: str = "https://api.open-meteo.com/v1/forecast"
    location_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    api_retry_limit: int = 5
    api_backoff_factor: float = 0.2

    timezone: str = LONDON.key
    weather_model: str = "ukmo_seamless"


@dataclass(frozen=True)
class Rules:
    """What we believe about the house. Changes when we learn something."""

    # below this forecast max for the day there is nothing worth doing
    min_hot_temp: float = 28.0
    # don't keep advising "open" once the house is already this cool
    min_internal_temp: float = 18.0
    # temps within this of each other count as "near enough", so we stay put
    temp_deadband: float = 1.0
    # consecutive hours the forecast must hold before a crossover is believed
    sustained_hours: int = 2
    # how close to a predicted crossover before we spend a live API call
    crossover_window_minutes: int = 60


@dataclass(frozen=True)
class AlertPolicy:
    """When it is acceptable to disturb the user."""

    quiet_start_hour: int = 22
    quiet_end_hour: int = 8
    alert_cooldown_minutes: int = 60
