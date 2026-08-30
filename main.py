import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from get_coords import get_coords
from get_temp import (
    get_external_temp,
    get_forecast_max_temp,
    get_internal_temp,
    is_temp_high_enough,
)
from decisions import is_door_open, to_open_door


def main():
    parser = argparse.ArgumentParser(
        description="Alerts you when to open or close doors to keep the house cool"
    )
    parser.add_argument("city", help="Your city, e.g. 'Manchester'")
    args = parser.parse_args()

    latitude, longitude = get_coords(args.city)

    forecast_max = get_forecast_max_temp(latitude, longitude)
    if not is_temp_high_enough(forecast_max):
        print(f"Forecast max is {forecast_max:.1f}C, not hot enough today. Nothing to do.")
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
