# motion_detector.py
import cv2
from config import *

class MotionDetector:
    def __init__(self, 
                 history=MOG_HISTORY, 
                 varThreshold=MOG_VAR_THRESHOLD, 
                 detectShadows=MOG_DETECT_SHADOWS,
                 min_area=MIN_AREA,
                 min_aspect=MIN_ASPECT_RATIO,
                 max_aspect=MAX_ASPECT_RATIO):
        self.min_area = min_area
        self.min_aspect = min_aspect
        self.max_aspect = max_aspect
        self.subtractor = cv2.createBackgroundSubtractorMOG2(
            history=history,
            varThreshold=varThreshold,
            detectShadows=detectShadows
        )
        self.kernel = cv2.getStructuringElement(cv2.MORPH_RECT, MORPH_KERNEL_SIZE)
        self.dilate_iterations = DILATE_ITERATIONS

    def detect(self, frame, roi=None):
        """
        Phát hiện chuyển động trên toàn bộ frame hoặc trong ROI.
        roi là tuple (x, y, w, h).
        Trả về list các bounding box (x, y, w, h).
        """
        if roi is not None:
            rx, ry, rw, rh = roi
            frame_roi = frame[ry:ry+rh, rx:rx+rw]
            mask = self.subtractor.apply(frame_roi)
            offset_x, offset_y = rx, ry
        else:
            mask = self.subtractor.apply(frame)
            offset_x, offset_y = 0, 0

        # Loại bỏ bóng (giá trị 127)
        _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)

        # Khử nhiễu (Opening)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)

        # Nối các vùng (Dilation)
        mask = cv2.dilate(mask, self.kernel, iterations=self.dilate_iterations)

        # Tìm contour
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        boxes = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < self.min_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            
            # ---- Lọc theo tỉ lệ (chỉ giữ người) ----
            aspect = h / w if w > 0 else 0
            if aspect < self.min_aspect or aspect > self.max_aspect:
                continue
            # ----------------------------------------
            
            boxes.append((x + offset_x, y + offset_y, w, h))
        return boxes