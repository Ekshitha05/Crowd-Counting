from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import random, csv, threading, time
import cv2

app = FastAPI()

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# ---------------- GLOBAL DATA ----------------
logged_in = False

# Threshold requirement
threshold = 1000
last_total_count = 0  # IMPORTANT: for crossing detection

users = [
    {"id": 1, "name": "Ekshi", "status": "active"},
    {"id": 2, "name": "Ajay", "status": "active"},
    {"id": 3, "name": "Mike", "status": "inactive"},
    {"id": 4, "name": "John", "status": "inactive"},
    {"id": 5, "name": "Sarah", "status": "active"},
    {"id": 6, "name": "Yamuna", "status": "active"},
    {"id": 7, "name": "Siri", "status": "inactive"},
    {"id": 8, "name": "Sowmya", "status": "active"},
    {"id": 9, "name": "Kusu", "status": "inactive"},
    {"id": 10, "name": "Bunny", "status": "inactive"},
    {"id": 11, "name": "Nikshith", "status": "active"},
    {"id": 12, "name": "Mona", "status": "active"},
    {"id": 13, "name": "Geetha", "status": "active"},
    {"id": 14, "name": "Latha", "status": "active"},
    {"id": 15, "name": "Krish", "status": "active"},
    {"id": 16, "name": "Radha", "status": "active"},
    {"id": 17, "name": "Sita", "status": "inactive"}
]

# Cameras
cameras_db = [
    {"id": 1, "name": "Cam1"},
    {"id": 2, "name": "Cam2"},
    {"id": 3, "name": "Cam3"}
]

# Live camera counts (updated by backend video threads)
camera_counts = {
    1: 120,
    2: 150,
    3: 180
}

# ---------------- VIDEO PROCESSING (BACKEND ONLY) ----------------
def process_video(cam_id, video_path):
    cap = cv2.VideoCapture(video_path)

    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        # Natural increase / decrease
        delta = random.choice([-3, -2, -1, 0, 1, 2, 3])
        camera_counts[cam_id] = max(0, camera_counts[cam_id] + delta)

        time.sleep(1)  # update every second


# ---------------- START VIDEO THREADS ON APP STARTUP ----------------
@app.on_event("startup")
def start_video_threads():
    threading.Thread(
        target=process_video, args=(1, "videos/cam1.mp4"), daemon=True
    ).start()

    threading.Thread(
        target=process_video, args=(2, "videos/cam2.mp4"), daemon=True
    ).start()

    threading.Thread(
        target=process_video, args=(3, "videos/cam3.mp4"), daemon=True
    ).start()


# ---------------- AUTH ----------------
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login(password: str = Form(...)):
    global logged_in
    if password == "ekshi":
        logged_in = True
        return RedirectResponse("/dashboard", status_code=302)
    return RedirectResponse("/", status_code=302)


# ---------------- DASHBOARD ----------------
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    if not logged_in:
        return RedirectResponse("/", 302)

    total_people = sum(camera_counts.values())

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "users": len(users),
            "cams": len(cameras_db),
            "count": total_people
        }
    )


# ---------------- USERS ----------------
@app.get("/users", response_class=HTMLResponse)
def users_page(request: Request):
    if not logged_in:
        return RedirectResponse("/", 302)

    return templates.TemplateResponse(
        "users.html",
        {"request": request, "users": users}
    )


# ---------------- CAMERA ZONES ----------------
@app.get("/cameras", response_class=HTMLResponse)
def cameras_page(request: Request):
    if not logged_in:
        return RedirectResponse("/", 302)

    cam_data = []
    for cam in cameras_db:
        total = camera_counts.get(cam["id"], 0)

        cam_data.append({
            "id": cam["id"],
            "name": cam["name"],
            "zone_a": int(total * 0.4),
            "zone_b": int(total * 0.35),
            "zone_c": int(total * 0.25),
            "total": total
        })

    return templates.TemplateResponse(
        "cameras.html",
        {"request": request, "cameras": cam_data}
    )


@app.post("/add_camera")
def add_camera(name: str = Form(...)):
    new_id = cameras_db[-1]["id"] + 1
    cameras_db.append({"id": new_id, "name": name})
    camera_counts[new_id] = random.randint(80, 150)
    return RedirectResponse("/cameras", 302)


@app.get("/delete_camera/{cam_id}")
def delete_camera(cam_id: int):
    global cameras_db
    cameras_db = [c for c in cameras_db if c["id"] != cam_id]
    camera_counts.pop(cam_id, None)
    return RedirectResponse("/cameras", 302)


# ---------------- ANALYTICS ----------------
@app.get("/analytics", response_class=HTMLResponse)
def analytics(request: Request):
    if not logged_in:
        return RedirectResponse("/", 302)

    data = [random.randint(100, 250) for _ in range(7)]

    return templates.TemplateResponse(
        "analytics.html",
        {"request": request, "data": data}
    )


# ---------------- EXPORT (PDF REPORT) ----------------
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime

@app.get("/export")
def export_pdf():
    file_name = "Crowd_Analytics_Report.pdf"
    c = canvas.Canvas(file_name, pagesize=A4)
    width, height = A4

    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 50,
                         "Crowd Monitoring Analytics Report")

    # Date
    c.setFont("Helvetica", 10)
    c.drawRightString(width - 40, height - 80,
                      f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")

    y = height - 130

    # Summary
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Overall Summary")
    y -= 20

    total_people = sum(camera_counts.values())

    c.setFont("Helvetica", 11)
    c.drawString(60, y, f"Total Cameras Active: {len(cameras_db)}")
    y -= 15
    c.drawString(60, y, f"Total People Detected: {total_people}")
    y -= 30

    # Camera-wise details
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Camera-wise Crowd Details")
    y -= 25

    c.setFont("Helvetica-Bold", 11)
    c.drawString(60, y, "Camera")
    c.drawString(160, y, "Zone A")
    c.drawString(240, y, "Zone B")
    c.drawString(320, y, "Zone C")
    c.drawString(400, y, "Total")
    y -= 15

    c.setFont("Helvetica", 11)

    for cam in cameras_db:
        total = camera_counts.get(cam["id"], 0)
        zone_a = int(total * 0.4)
        zone_b = int(total * 0.35)
        zone_c = int(total * 0.25)

        c.drawString(60, y, cam["name"])
        c.drawString(170, y, str(zone_a))
        c.drawString(250, y, str(zone_b))
        c.drawString(330, y, str(zone_c))
        c.drawString(410, y, str(total))

        y -= 15
        if y < 100:
            c.showPage()
            y = height - 100
            c.setFont("Helvetica", 11)

    # Footer
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(
        width / 2, 40,
        "System generated report – Crowd Monitoring & Analytics Platform"
    )

    c.save()

    return FileResponse(
        file_name,
        filename=file_name,
        media_type="application/pdf"
    )


# ---------------- SETTINGS (THRESHOLD CROSSING LOGIC) ----------------
@app.get("/settings", response_class=HTMLResponse)
def settings(request: Request):
    if not logged_in:
        return RedirectResponse("/", 302)

    global last_total_count

    total_people = sum(camera_counts.values())

    # Siren ONLY when crossing threshold (1000 → 1001)
    alert = last_total_count <= threshold and total_people > threshold

    # Update last count
    last_total_count = total_people

    return templates.TemplateResponse(
        "settings.html",
        {
            "request": request,
            "threshold": threshold,
            "alert": alert
        }
    )


@app.post("/settings")
def update_threshold(t: int = Form(...)):
    global threshold
    threshold = t
    return RedirectResponse("/settings", 302)


# ---------------- LOGOUT ----------------
@app.get("/logout")
def logout():
    global logged_in
    logged_in = False
    return RedirectResponse("/", 302)
