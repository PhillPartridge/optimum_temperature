from constants import Config
import openmeteo_requests

import requests_cache
from retry_requests import retry
from openmeteo_sdk.WeatherApiResponse import WeatherApiResponse


def get_external_temp(latitude: float, longitude: float) -> list[WeatherApiResponse]:
    config = Config()
    cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
    retry_session = retry(
        cache_session,
        retries=config.api_retry_limit,
        backoff_factor=config.api_backoff_factor,
    )
    openmeteo = openmeteo_requests.Client(session=retry_session)

    url = config.openmeteo_url
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "models": "ukmo_seamless",
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "rain",
        ],
        "timezone": "Europe/London",
        "forecast_days": 1,
        "wind_speed_unit": "mph",
    }
    responses = openmeteo.weather_api(url, params=params)
    return responses


def get_internal_temp() -> int:
    # hardcoded value for now, the nest integration will be the last thing I do
    return 20
