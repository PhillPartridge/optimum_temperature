import json

from constants import STATE_DIR

DAY_PLAN_FILE = STATE_DIR / "day_plan.json"


def load_day_plan() -> dict:
    if DAY_PLAN_FILE.exists():
        return json.loads(DAY_PLAN_FILE.read_text())
    return {}


def save_day_plan(plan: dict) -> None:
    DAY_PLAN_FILE.parent.mkdir(parents=True, exist_ok=True)
    DAY_PLAN_FILE.write_text(json.dumps(plan))
