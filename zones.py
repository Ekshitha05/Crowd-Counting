import json
import os
import cv2
import numpy as np

ZONES_FILE = "zones.json"


# -----------------------------
# Load & Save
# -----------------------------
def load_zones():
    if not os.path.exists(ZONES_FILE):
        return []
    try:
        with open(ZONES_FILE, "r") as f:
            return json.load(f)
    except:
        print("⚠️ Invalid zones.json — reset required")
        return []


def save_zones(zones):
    with open(ZONES_FILE, "w") as f:
        json.dump(zones, f, indent=4)
    print("💾 Zones saved!")


# -----------------------------
# Draw Rectangles
# -----------------------------
def draw_zones(frame, zones, preview_rect=None, selected_zone=None):

    # Draw saved zones
    for i, rect in enumerate(zones):
        x1, y1 = rect[0]
        x2, y2 = rect[1]

        color = (0, 255, 0)
        thick = 2

        if selected_zone == i:
            color = (0, 255, 255)
            thick = 3

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thick)
        cv2.putText(frame, f"Zone {i+1}", (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # Draw preview rectangle
    if preview_rect is not None:
        x1, y1, x2, y2 = preview_rect
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 1)


# -----------------------------
# Utilities
# -----------------------------
def delete_zone(zones, zone_id):
    if 0 <= zone_id < len(zones):
        zones.pop(zone_id)
        print("🗑 Zone deleted")
    else:
        print("❌ Invalid Zone ID")
