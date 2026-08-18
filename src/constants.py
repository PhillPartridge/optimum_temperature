from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    nest_api: str = ""
    weather_url: str = "https://api.open-meteo.com/v1/forecast"
    location_url: str = "https://geocoding-api.open-meteo.com/v1/search"
    api_retry_limit: int = 5
    api_backoff_factor: float = 0.2
