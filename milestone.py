from ultralytics import YOLO
import cv2
from deep_sort_realtime.deepsort_tracker import DeepSort
import time

# ======================
# LOAD YOLO + DEEPSORT
# ======================
model = YOLO("yolov8n.pt")
tracker = DeepSort(max_age=40, n_init=3)

# ======================
# FIXED VIDEO PATH
# ======================
VIDEO_PATH = r"C:\Users\ekshi\OneDrive\Documents\CrowdCount\input_video.mp4"
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("❌ ERROR: Video NOT opening!")
    print("Tried path:", VIDEO_PATH)
    exit()

# ======================
# PERSON TRACKING DATA
# ======================
unique_seen_people = set()
active_people = set()
entry_times = {}
exit_times = {}
entry_count = 0
exit_count = 0
person_last_position = {}

# ======================
# MAIN LOOP
# ======================
while True:
    ret, frame = cap.read()
    if not ret:
        print("🎉 Video Completed")
        break

    # ======================
    # ↓↓↓ VIDEO COMPRESSION (480p) ↓↓↓
    # ======================
    frame = cv2.resize(frame, (640, 480))
    start = time.time()

    # YOLO prediction
    results = model.predict(frame, conf=0.45)
    detections = []

    # Collect only person detections
    for box in results[0].boxes:
        cls = int(box.cls[0])
        label = results[0].names[cls]
        if label != "person":
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        w, h = x2 - x1, y2 - y1
        detections.append(([x1, y1, w, h], 0.9, "person"))

    # Track persons with DeepSORT
    tracks = tracker.update_tracks(detections, frame=frame)
    current_ids = set()

    # ======================
    # ACTIVE TRACKING
    # ======================
    for tr in tracks:
        if not tr.is_confirmed():
            continue

        tid = tr.track_id
        current_ids.add(tid)

        # bounding box
        l, t, r, b = map(int, tr.to_ltrb())
        cx, cy = (l + r) // 2, (t + b) // 2
        person_last_position[tid] = (l, t)

        # ENTRY event
        if tid not in unique_seen_people:
            unique_seen_people.add(tid)
            entry_times[tid] = time.strftime("%H:%M:%S")
            entry_count += 1

            # GREEN ENTRY arrow
            cv2.putText(frame, "↑ ENTRY", (l, t - 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 3)

        # Draw the person rectangle
        cv2.rectangle(frame, (l, t), (r, b), (0, 255, 0), 2)
        cv2.putText(frame, f"ID:{tid}", (l, t - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    # ======================
    # EXIT event detection
    # ======================
    lost_ids = active_people - current_ids
    for lost_id in lost_ids:
        exit_count += 1
        exit_times[lost_id] = time.strftime("%H:%M:%S")

        if lost_id in person_last_position:
            lx, ly = person_last_position[lost_id]

            # RED EXIT arrow
            cv2.putText(frame, "↓ EXIT", (lx, ly - 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3)

    active_people = current_ids

    # ======================
    # DASHBOARD (TOP-LEFT)
    # ======================
    fps = int(1 / (time.time() - start))

    cv2.putText(frame, f"FPS: {fps}", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.putText(frame, f"Active Persons: {len(active_people)}",
                (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.putText(frame, f"Total Seen: {len(unique_seen_people)}",
                (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    cv2.putText(frame, f"Entries: {entry_count}",
                (20, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 3)

    cv2.putText(frame, f"Exits: {exit_count}",
                (20, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)

    # Show output
    cv2.imshow("People Entry-Exit Tracking (360p)", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
