import json

from constants import STATE_DIR

CACHE_FILE = STATE_DIR / "location.json"


def load_cached_location() -> dict:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text())
    return {}


def save_cached_location(city: str, lat: float, lon: float) -> None:
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps({"city": city, "latitude": lat, "longitude": lon}))
