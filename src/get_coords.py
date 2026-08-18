import requests
from constants import Config
from location_cache import load_cached_location, save_cached_location


def get_coords(city: str) -> tuple[float, float]:
    config = Config()
    cached = load_cached_location()

    if cached.get("city") == city:
        return cached["latitude"], cached["longitude"]

    if city == "":
        raise Exception("Location is empty and/or there is no saved location")

    request = requests.get(
        config.location_url, params={"name": city, "count": 1, "countryCode": "GB"}
    )
    result = request.json()["results"][0]
    lat, lon = result["latitude"], result["longitude"]

    save_cached_location(city, lat, lon)
    return lat, lon
