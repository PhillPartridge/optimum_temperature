from constants import Config, Rules
import openmeteo_requests

import requests_cache
from retry_requests import retry


def _build_session():
    """Cached, retrying session shared by every call to the weather API."""
    config = Config()
    cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
    return retry(
        cache_session,
        retries=config.api_retry_limit,
        backoff_factor=config.api_backoff_factor,
    )


def get_hourly_forecast(latitude: float, longitude: float) -> list[dict]:
    """Today's hourly forecast: one API call, which is all a normal day needs.

    Returns a row per hour so the whole day can be planned up front, rather than
    polling for the moment the outside temperature crosses the inside one.
    """
    config = Config()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "models": config.weather_model,
        "hourly": ["temperature_2m", "rain", "weather_code"],
        "timezone": config.timezone,
        "forecast_days": 1,
    }
    response = _build_session().get(config.weather_url, params=params)
    hourly = response.json()["hourly"]

    return [
        {
            "time": time,
            "temp": temp,
            "rain_mm": rain,
            "weather_code": code,
        }
        for time, temp, rain, code in zip(
            hourly["time"],
            hourly["temperature_2m"],
            hourly["rain"],
            hourly["weather_code"],
        )
    ]


def get_external_temp(latitude: float, longitude: float) -> float:
    config = Config()
    openmeteo = openmeteo_requests.Client(session=_build_session())

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "models": config.weather_model,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "rain",
        ],
        "timezone": config.timezone,
        "forecast_days": 1,
        "wind_speed_unit": "mph",
    }
    responses = openmeteo.weather_api(config.weather_url, params=params)

    # temperature_2m is first in the "current" list above
    return float(responses[0].Current().Variables(0).Value())


def get_forecast_max_temp(latitude: float, longitude: float) -> float:
    config = Config()
    openmeteo = openmeteo_requests.Client(session=_build_session())

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "models": config.weather_model,
        "daily": ["temperature_2m_max"],
        "timezone": config.timezone,
        "forecast_days": 1,
    }
    responses = openmeteo.weather_api(config.weather_url, params=params)
    daily = responses[0].Daily()
    return float(daily.Variables(0).ValuesAsNumpy()[0])


def is_temp_high_enough(forecast_max_temp: float, rules: Rules = Rules()) -> bool:
    return forecast_max_temp >= rules.min_hot_temp


def get_internal_temp() -> int:
    # hardcoded value for now, the nest integration will be the last thing I do
    return 20
