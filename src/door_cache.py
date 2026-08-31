import json
from datetime import datetime
from pathlib import Path

DOOR_FILE = Path("door_state.json")

DEFAULT_STATE = {
    "is_open": False,
    "changed_at": None,
    "last_alert_at": None,
    "last_advice": None,
    "acknowledged": True,
}


def load_cached_door_state() -> dict:
    if DOOR_FILE.exists():
        return json.loads(DOOR_FILE.read_text())
    return dict(DEFAULT_STATE)


def save_door_state(is_open: bool, now: datetime) -> None:
    state = load_cached_door_state()
    if is_open != state["is_open"]:
        state["changed_at"] = now.isoformat()
    state["is_open"] = is_open
    DOOR_FILE.write_text(json.dumps(state))
