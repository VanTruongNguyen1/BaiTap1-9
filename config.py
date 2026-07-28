# config.py
# Cấu hình cho ứng dụng phát hiện chuyển động

# ------------------- Camera -------------------
CAMERA_INDEX = 1               # 0 là webcam mặc định
FRAME_WIDTH = 640              # Đặt độ rộng khung hình
FRAME_HEIGHT = 480             # Đặt chiều cao

# ------------------- Motion Detector -------------------
MOG_HISTORY = 500              # Số khung hình để học nền
MOG_VAR_THRESHOLD = 25         # Ngưỡng phân tách (cao -> ít nhạy)
MOG_DETECT_SHADOWS = True      # Có phát hiện bóng không
MIN_AREA = 1000
# ------------------- Lọc người -------------------
MIN_ASPECT_RATIO = 1.2   # Chiều cao / chiều rộng tối thiểu
MAX_ASPECT_RATIO = 4.0   # Chiều cao / chiều rộng tối đa                # Diện tích tối thiểu (pixel)
MORPH_KERNEL_SIZE = (5, 5)     # Kích thước kernel
DILATE_ITERATIONS = 2          # Số lần giãn

# ------------------- Ghi hình -------------------
RECORD_DIR = "recordings"      # Thư mục lưu video
SNAPSHOT_DIR = "captures"      # Thư mục lưu ảnh
RECORD_FPS = 20.0              # FPS của video ghi ra
RECORD_TIMEOUT = 3             # Giây: sau bao lâu không motion thì dừng ghi

# ------------------- Cảnh báo Telegram -------------------
TELEGRAM_BOT_TOKEN = ""        # Để trống nếu không dùng
TELEGRAM_CHAT_ID = ""
ALERT_COOLDOWN = 30            # Giây: khoảng cách tối thiểu giữa 2 cảnh báo

# ------------------- Hiển thị -------------------
SHOW_FPS = True
SHOW_OBJECT_COUNT = True
SHOW_MAX_AREA = True
SHOW_TRAJECTORY = True