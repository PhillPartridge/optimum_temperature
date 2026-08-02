import requests
from constants import Config


def get_coords(city: str) -> tuple[float, float]:
    config = Config()
    request = requests.get(
        config.location_url, params={"name": city, "count": 1, "countryCode": "GB"}
    )
    result = request.json()["results"][0]
    return result["latitude"], result["longitude"]
