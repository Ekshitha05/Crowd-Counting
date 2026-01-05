import cv2
from camera_feed import start_camera, get_camera_frame, release_camera
from zones import load_zones, save_zones, draw_zones, delete_zone

zones = []
drawing = False
start_x, start_y = -1, -1
preview_rect = None
selected_zone = None


def mouse_callback(event, x, y, flags, param):
    global drawing, start_x, start_y, preview_rect, zones, selected_zone

    # Left button pressed → start drawing square/rectangle
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_x, start_y = x, y

    # Mouse moving → update preview rectangle
    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        preview_rect = (start_x, start_y, x, y)

    # Left button released → finalize rectangle
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        preview_rect = (start_x, start_y, x, y)

        x1, y1, x2, y2 = preview_rect

        zones.append([[x1, y1], [x2, y2]])
        preview_rect = None
        print("📦 Rectangle zone saved")


def main():
    global zones, preview_rect, selected_zone

    zones = load_zones()

    cap = start_camera()
    if cap is None:
        return

    cv2.namedWindow("CrowdCount - Rectangle Zones")
    cv2.setMouseCallback("CrowdCount - Rectangle Zones", mouse_callback)

    print("""
🔑 CONTROLS
-----------------------------------
Left Click & Drag = Draw rectangle zone
1,2,3...          = Select zone
D                 = Delete selected
S                 = Save zones.json
Q                 = Quit
-----------------------------------
""")

    while True:
        frame = get_camera_frame(cap)
        if frame is None:
            break

        draw_zones(frame, zones, preview_rect, selected_zone)

        cv2.imshow("CrowdCount - Rectangle Zones", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

        elif key == ord('s'):
            save_zones(zones)

        elif key == ord('d'):
            if selected_zone is not None:
                delete_zone(zones, selected_zone)
                selected_zone = None

        elif key >= ord('1') and key <= ord('9'):
            idx = key - ord('1')
            if idx < len(zones):
                selected_zone = idx
                print(f"Selected Zone {idx+1}")

    save_zones(zones)
    release_camera(cap)


if __name__ == "__main__":
    main()
