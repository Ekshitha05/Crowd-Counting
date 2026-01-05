from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from threading import Thread
import time

# ---- GLOBAL STATE ----
state = {
    "zone_a": 0,
    "zone_b": 0,
    "zone_c": 0,
    "limit": 100,
    "alert_played": False,
    "history": []
}

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/data")
def get_data():
    print("📊 DATA REQUEST:", state)  # 👈 DEBUG LINE

    play_siren = False

    if state["zone_c"] > state["limit"] and not state["alert_played"]:
        play_siren = True
        state["alert_played"] = True

    if state["zone_c"] <= state["limit"]:
        state["alert_played"] = False

    return JSONResponse({
        "zoneA": state["zone_a"],
        "zoneB": state["zone_b"],
        "zoneC": state["zone_c"],
        "limit": state["limit"],
        "playSiren": play_siren,
        "history": state["history"][-20:]
    })


@app.post("/set_limit/{limit}")
def set_limit(limit: int):
    state["limit"] = limit
    state["alert_played"] = False
    return {"status": "ok"}


# 🔄 SIMULATION THREAD
def simulate_counts():
    direction = 1
    while True:
        if state["zone_c"] >= state["limit"] - 5:
            direction = -1
        elif state["zone_c"] <= 5:
            direction = 1

        state["zone_c"] += direction * 2
        state["zone_c"] = max(0, state["zone_c"])

        state["zone_a"] = int(state["zone_c"] * 0.4)
        state["zone_b"] = int(state["zone_c"] * 0.3)

        state["history"].append(state["zone_c"])
        if len(state["history"]) > 50:
            state["history"].pop(0)

        print("🔄 SIM UPDATE:", state)  # 👈 DEBUG LINE
        time.sleep(0.8)


# 🚀 START THREAD (CRITICAL)
Thread(target=simulate_counts, daemon=True).start()
print("✅ Simulation thread started")
