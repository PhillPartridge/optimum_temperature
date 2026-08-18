import json
from pathlib import Path

DOOR_FILE = Path("door_state.json")


def load_cached_door_state() -> dict:
    if DOOR_FILE.exists():
        return json.loads(DOOR_FILE.read_text())
    return {"is_open": False}


def save_door_state(state: bool) -> None:
    DOOR_FILE.write_text(json.dumps({"is_open": state}))
