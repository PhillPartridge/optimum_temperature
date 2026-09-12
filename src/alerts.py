# Notes only - nothing implemented yet. Phill is writing this module himself.
#
# Three separate pieces, deliberately not bundled into one step (see design.txt):
#
# 1. should_alert(door_state, advice, now, policy) -> bool
#    Pure decision logic, no network. Needs to check:
#      - cooldown: at least alert_cooldown_minutes since door_state["last_alert_at"]
#      - quiet hours: nothing pushed between quiet_start_hour and quiet_end_hour
#        (anything suppressed should get absorbed into the next 08:00 briefing,
#        not just dropped)
#      - dedup: never repeat identical advice (compare against
#        door_state["last_advice"])
#
# 2. Message content
#    - Rain caveat from weather_code on the crossover hour: 61/63/65
#      slight/moderate/heavy rain, 80/81/82 showers. Appended to the message,
#      NEVER vetoes the advice, e.g.
#      "Open doors - please note heavy rain is forecast."
#
# 3. The actual send - ntfy.sh
#    Not designed yet. Open questions: topic name, public vs authenticated,
#    which HTTP client (get_temp.py's retrying session, or plain requests -
#    a notification probably doesn't need retry/backoff the way weather calls do).
#
# Also still open: door_cache.save_door_state is not called anywhere yet.
# design.txt ties "record advice + timestamp, set is_open optimistically" to the
# alert actually being sent - so that persistence call belongs in here (or
# wherever should_alert's caller lives), not in main.py.


def send_alert(message: str) -> None:
    requests.post("https://ntfy.sh/mytopic", data=message.encode(encoding="utf-8"))
