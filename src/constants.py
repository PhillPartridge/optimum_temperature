from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    nest_api: str = ""
    home_latitude: float = 53.957270899745204
    home_longitude: float = 1.1102892903621082
    weather_url: str = "https://api.open-meteo.com/v1/forecast"
    location_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    api_retry_limit: int = 5
    api_backoff_factor: float = 0.2
