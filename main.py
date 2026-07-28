# main.py
import cv2
import time
from collections import deque
from config import *
from human_detector import HumanDetector
from utils import ensure_directories, VideoRecorder, save_snapshot, send_telegram_alert

# ------------------- Khởi tạo -------------------
ensure_directories()

detector = HumanDetector()
cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_AVFOUNDATION)

if not cap.isOpened():
    print("❌ Không mở được camera!")
    exit()

# Đặt kích thước khung hình
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

# Biến ROI
roi = None
selecting_roi = False
start_point = (-1, -1)
end_point = (-1, -1)

# Biến ghi hình
recorder = VideoRecorder(FRAME_WIDTH, FRAME_HEIGHT)
last_motion_time = 0

# Biến tracking
trajectory = deque(maxlen=30)

# Biến FPS
prev_time = 0

# Biến cảnh báo
last_alert_time = 0

# ------------------- Callback chuột -------------------
def draw_roi(event, x, y, flags, param):
    global roi, selecting_roi, start_point, end_point
    if event == cv2.EVENT_LBUTTONDOWN:
        selecting_roi = True
        start_point = (x, y)
        end_point = (x, y)
    elif event == cv2.EVENT_MOUSEMOVE and selecting_roi:
        end_point = (x, y)
    elif event == cv2.EVENT_LBUTTONUP:
        selecting_roi = False
        end_point = (x, y)
        x1, y1 = start_point
        x2, y2 = end_point
        if x1 > x2: x1, x2 = x2, x1
        if y1 > y2: y1, y2 = y2, y1
        if (x2 - x1) > 20 and (y2 - y1) > 20:
            roi = (x1, y1, x2 - x1, y2 - y1)
            print(f"✅ ROI đã chọn: {roi}")
        else:
            roi = None

cv2.namedWindow("Human Motion Detection")
cv2.setMouseCallback("Human Motion Detection", draw_roi)

print("🎯 Kéo chuột để chọn vùng giám sát (ROI).")
print("⌨️  Phím: [R] Reset ROI | [S] Chụp ảnh | [G] Bật/tắt ghi video | [Q] Thoát")

# ------------------- Vòng lặp chính -------------------
while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        print("⚠️ Không đọc được frame, bỏ qua...")
        continue

    curr_time = time.time()
    fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
    prev_time = curr_time

    boxes, landmarks, pose_landmarks = detector.detect(frame)
    motion_detected = len(boxes) > 0
    frame = detector.draw_landmarks(frame, pose_landmarks)

    num_people = len(boxes)
    if num_people > 0:
        areas = [w*h for (_, _, w, h) in boxes]
        avg_area = sum(areas) // len(areas)
        max_area = max(areas)
    else:
        avg_area = 0
        max_area = 0

    fall_detected = False
    if landmarks:
        fall_detected = detector.detect_fall(landmarks, frame.shape, threshold_ratio=0.45)

    if motion_detected:
        last_motion_time = time.time()

    if roi is not None:
        rx, ry, rw, rh = roi
        cv2.rectangle(frame, (rx, ry), (rx+rw, ry+rh), (255, 255, 0), 2)
        cv2.putText(frame, "ROI", (rx, ry-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,0), 2)
    elif selecting_roi and start_point and end_point:
        cv2.rectangle(frame, start_point, end_point, (200,200,0), 1)

    centroids = []
    for (x, y, w, h) in boxes:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cx = int(x + w/2)
        cy = int(y + h/2)
        centroids.append((cx, cy))
        cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

    if motion_detected and len(centroids) > 0:
        trajectory.append(centroids[0])
    else:
        trajectory.clear()

    if SHOW_TRAJECTORY:
        for i in range(1, len(trajectory)):
            cv2.line(frame, trajectory[i-1], trajectory[i], (255, 0, 0), 2)

    info_lines = []
    if SHOW_FPS:
        info_lines.append(f"FPS: {fps:.1f}")
    if SHOW_OBJECT_COUNT:
        info_lines.append(f"Người: {num_people}")
    if SHOW_MAX_AREA and max_area > 0:
        info_lines.append(f"Diện tích max: {max_area} px")
        info_lines.append(f"Diện tích TB: {avg_area} px")
    if fall_detected:
        info_lines.append("⚠️ TÉ NGÃ!")

    for i, text in enumerate(info_lines):
        cv2.putText(frame, text, (10, 30 + i*25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    if fall_detected:
        cv2.putText(frame, "!!! FALL DETECTED !!!",
                    (frame.shape[1]//2 - 150, 100),
                    cv2.FONT_HERSHEY_TRIPLEX, 1.5, (0, 0, 255), 5)
        save_snapshot(frame, "fall")
        if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
            if time.time() - last_alert_time > ALERT_COOLDOWN:
                img_path = save_snapshot(frame, "fall_alert")
                send_telegram_alert(img_path)
                last_alert_time = time.time()

    if motion_detected:
        if not recorder.recording:
            recorder.start_recording()
        recorder.write_frame(frame)
    else:
        if recorder.recording and (time.time() - last_motion_time > RECORD_TIMEOUT):
            recorder.stop_recording()

    cv2.imshow("Human Motion Detection", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):
        roi = None
        trajectory.clear()
        print("🔄 Đã reset ROI.")
    elif key == ord('s'):
        save_snapshot(frame, "manual")
    elif key == ord('g'):
        if recorder.recording:
            recorder.stop_recording()
        else:
            recorder.start_recording()
cap.release()
cv2.destroyAllWindows()
print("👋 Đã thoát chương trình.")