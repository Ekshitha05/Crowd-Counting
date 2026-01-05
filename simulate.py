import time
from state import state

def simulate_counts():
    direction = 1  # 1 = entry flow, -1 = exit flow

    while True:
        if direction == 1:
            # More people entering
            state["zone_a"] += 2

            if state["zone_a"] - state["zone_b"] > 120:
                direction = -1  # switch to exit flow

        else:
            # More people exiting
            if state["zone_b"] < state["zone_a"]:
                state["zone_b"] += 3

            if state["zone_a"] - state["zone_b"] < 40:
                direction = 1  # switch back to entry flow

        # Calculate inside
        inside = state["zone_a"] - state["zone_b"]
        inside = max(inside, 0)
        state["zone_c"] = inside

        # Save history for graph
        state["history"].append(inside)

        time.sleep(2)
