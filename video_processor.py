# video_processor.py
import time
from state import state

def update_limit():
    state["limit_exceeded"] = state["inside"] > state["max_limit"]

print("🎥 Video processing started")

while True:
    # ---- ENTRY ----
    state["entered"] += 1
    state["inside"] += 1
    state["zoneA"] += 1
    update_limit()
    time.sleep(2)

    # ---- EXIT ----
    if state["inside"] > 0:
        state["exited"] += 1
        state["inside"] -= 1
        state["zoneB"] += 1
    update_limit()
    time.sleep(2)

    # ---- INSIDE / ROAMING ----
    state["zoneC"] += 1
    update_limit()
    time.sleep(2)






