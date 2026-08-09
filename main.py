import cv2
import os
import time
import random
import requests
import threading
from pathlib import Path
from ultralytics import YOLO
import ctypes

# ---------------- CONFIG ----------------
MODEL_PATH = "model/pothole_detector_trained.pt"
VIDEO_PATH = "videos/testyt3.mp4"
FRAMES_OUTPUT_DIR = "frames"

CONFIDENCE_THRESHOLD = 0.5
SKIP_FRAMES = 3   # 🔥 Faster

SERVER_URL = "http://127.0.0.1:5000/report"

# Fake GPS base
base_lat = 26.9124
base_lon = 75.7873
# ----------------------------------------

Path(FRAMES_OUTPUT_DIR).mkdir(exist_ok=True)

# -------- Fake Location --------
def get_fake_location():
    lat = base_lat + random.uniform(-0.001, 0.001)
    lon = base_lon + random.uniform(-0.001, 0.001)
    return lat, lon

# -------- Send to Server --------
def send_to_server(image_path, lat, lon, track_id, conf):
    try:
        files = {"image": open(image_path, "rb")}
        data = {
            "latitude": lat,
            "longitude": lon,
            "track_id": track_id,
            "confidence": conf
        }
        requests.post(SERVER_URL, files=files, data=data, timeout=2)
        print(f"📡 Sent pothole {track_id}")
    except Exception as e:
        print("❌ Send error:", e)

# -------- Async Wrapper --------
def send_async(image_path, lat, lon, track_id, conf):
    threading.Thread(
        target=send_to_server,
        args=(image_path, lat, lon, track_id, conf),
        daemon=True
    ).start()

# -------- Load Model --------
model = YOLO(MODEL_PATH)

# -------- Load Input --------
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("❌ Cannot open video")
    exit()

# -------- Screen --------
user32 = ctypes.windll.user32
screen_width = user32.GetSystemMetrics(0)
screen_height = user32.GetSystemMetrics(1)

cv2.namedWindow("Pothole Detection", cv2.WINDOW_NORMAL)

# -------- Stats --------
frame_num = 0
processed_frames = 0
start_time = time.time()

unique_ids = set()
reported_ids = set()

# -------- MAIN LOOP --------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_num += 1

    # 🔥 Skip frames
    if frame_num % SKIP_FRAMES != 0:
        continue

    processed_frames += 1

    # 🔥 Resize BEFORE detection (huge boost)
    frame = cv2.resize(frame, (640, 360))

    # 🔥 YOLO Tracking (optimized)
    results = model.track(frame, persist=True, conf=CONFIDENCE_THRESHOLD, imgsz=640)
    boxes = results[0].boxes

    annotated_frame = frame.copy()

    if boxes is not None:
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])

            if box.id is not None:
                track_id = int(box.id[0])
                unique_ids.add(track_id)

                # 🔥 Send only new potholes (limit to avoid overload)
                if track_id not in reported_ids and len(reported_ids) < 20:
                    reported_ids.add(track_id)

                    lat, lon = get_fake_location()

                    save_path = os.path.join(
                        FRAMES_OUTPUT_DIR,
                        f"pothole_{track_id}.jpg"
                    )

                    cv2.imwrite(save_path, annotated_frame)

                    # 🔥 Async send (non-blocking)
                    send_async(save_path, lat, lon, track_id, conf)
            else:
                track_id = -1

            # Draw box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (255, 255, 255), 1)

            label = f"ID:{track_id} {conf:.2f}"
            cv2.putText(
                annotated_frame,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

    # -------- FPS --------
    elapsed_time = time.time() - start_time
    fps = processed_frames / elapsed_time if elapsed_time > 0 else 0

    cv2.putText(annotated_frame, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

    cv2.putText(annotated_frame, f"Unique: {len(unique_ids)}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

    # -------- Resize to screen --------
    h, w = annotated_frame.shape[:2]
    scale = min((screen_width - 100) / w, (screen_height - 100) / h, 1.0)
    new_w, new_h = int(w * scale), int(h * scale)

    display_frame = cv2.resize(annotated_frame, (new_w, new_h))

    cv2.imshow("Pothole Detection", display_frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

# -------- Cleanup --------
cap.release()
cv2.destroyAllWindows()

print("\n--- Done ---")
print(f"Unique potholes detected: {len(unique_ids)}")