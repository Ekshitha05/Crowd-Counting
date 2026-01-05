import cv2

def start_camera(source=0):
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("❌ Error: Cannot open camera")
        return None
    return cap

def get_camera_frame(cap):
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Failed to read frame")
        return None
    return frame

def release_camera(cap):
    cap.release()
    cv2.destroyAllWindows()
