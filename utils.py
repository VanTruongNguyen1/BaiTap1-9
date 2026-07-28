# utils.py
import cv2
import os
import time
import requests
from datetime import datetime
from config import *

# ------------------- Quản lý thư mục -------------------
def ensure_directories():
    """Tạo các thư mục cần thiết nếu chưa tồn tại."""
    os.makedirs(RECORD_DIR, exist_ok=True)
    os.makedirs(SNAPSHOT_DIR, exist_ok=True)

# ------------------- Ghi video -------------------
class VideoRecorder:
    def __init__(self, width, height, fps=RECORD_FPS):
        self.width = width
        self.height = height
        self.fps = fps
        self.out = None
        self.filename = None
        self.recording = False

    def start_recording(self):
        """Bắt đầu ghi video với timestamp."""
        if self.recording:
            return
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = os.path.join(RECORD_DIR, f"motion_{timestamp}.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.out = cv2.VideoWriter(self.filename, fourcc, self.fps, (self.width, self.height))
        self.recording = True
        print(f"📹 Bắt đầu ghi: {self.filename}")

    def write_frame(self, frame):
        """Ghi một frame vào video."""
        if self.recording and self.out is not None:
            self.out.write(frame)

    def stop_recording(self):
        """Dừng ghi và giải phóng."""
        if self.recording and self.out is not None:
            self.out.release()
            self.out = None
            self.recording = False
            print(f"⏹ Dừng ghi: {self.filename}")

    def release(self):
        """Giải phóng tài nguyên (gọi khi thoát)."""
        self.stop_recording()

# ------------------- Snapshot (chụp ảnh) -------------------
def save_snapshot(frame, prefix="snapshot"):
    """Lưu ảnh JPG với timestamp."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(SNAPSHOT_DIR, f"{prefix}_{timestamp}.jpg")
    cv2.imwrite(filename, frame)
    print(f"📸 Đã lưu ảnh: {filename}")
    return filename

# ------------------- Cảnh báo Telegram -------------------
def send_telegram_alert(image_path, bot_token=TELEGRAM_BOT_TOKEN, chat_id=TELEGRAM_CHAT_ID):
    """Gửi ảnh qua Telegram Bot."""
    if not bot_token or not chat_id:
        return False
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
        with open(image_path, 'rb') as f:
            files = {'photo': f}
            data = {'chat_id': chat_id, 'caption': '⚠️ Phát hiện chuyển động!'}
            response = requests.post(url, files=files, data=data)
        if response.status_code == 200:
            print("📨 Đã gửi cảnh báo Telegram.")
            return True
        else:
            print("❌ Gửi Telegram thất bại.")
            return False
    except Exception as e:
        print(f"❌ Lỗi Telegram: {e}")
        return False