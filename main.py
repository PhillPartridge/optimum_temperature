import argparse
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from constants import LONDON
from day_plan import load_day_plan, save_day_plan
from decisions import (
    build_plan,
    is_door_open,
    is_near_crossover,
    is_plan_stale,
    to_open_door,
)
from get_coords import get_coords
from get_temp import get_external_temp, get_hourly_forecast, get_internal_temp


def main():
    parser = argparse.ArgumentParser(
        description="Alerts you when to open or close doors to keep the house cool"
    )
    parser.add_argument("city", help="Your city, e.g. 'Manchester'")
    args = parser.parse_args()

    now = datetime.now(LONDON)
    latitude, longitude = get_coords(args.city)

    plan = load_day_plan()
    if is_plan_stale(plan, now):
        hourly = get_hourly_forecast(latitude, longitude)
        plan = build_plan(hourly, get_internal_temp(), now)
        save_day_plan(plan)

    if not plan["is_hot_day"]:
        print(f"Forecast max is {plan['forecast_max']:.1f}C, not hot enough today. Nothing to do.")
        return

    if not is_near_crossover(plan["crossovers"], now):
        print("Not near a predicted crossover yet. Nothing to do.")
        return

    external_temp = get_external_temp(latitude, longitude)
    internal_temp = get_internal_temp()
    door_open = is_door_open()

    should_open = to_open_door(internal_temp, external_temp, door_open)

    print(f"Inside {internal_temp:.1f}C, outside {external_temp:.1f}C, door open: {door_open}")

    if should_open == door_open:
        print("No change needed.")
        return

    if should_open:
        print("ALERT: open the doors and windows.")
    else:
        print("ALERT: close the doors and windows.")


if __name__ == "__main__":
    main()
