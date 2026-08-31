import json
from pathlib import Path

DAY_PLAN_FILE = Path("day_plan.json")


def load_day_plan() -> dict:
    if DAY_PLAN_FILE.exists():
        return json.loads(DAY_PLAN_FILE.read_text())
    return {}


def save_day_plan(plan: dict) -> None:
    DAY_PLAN_FILE.write_text(json.dumps(plan))
