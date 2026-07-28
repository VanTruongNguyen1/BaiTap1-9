import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HumanDetector:
    def __init__(self, min_detection_confidence=0.5, min_tracking_confidence=0.5):
        base_options = python.BaseOptions(model_asset_path='pose_landmarker_lite.task')
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1,
            min_pose_detection_confidence=min_detection_confidence,
            min_pose_presence_confidence=min_tracking_confidence,
            output_segmentation_masks=False
        )
        self.landmarker = vision.PoseLandmarker.create_from_options(options)

    def detect(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        detection_result = self.landmarker.detect(mp_image)

        boxes = []
        landmarks = []
        pose_landmarks = None

        if detection_result.pose_landmarks:
            pose_landmarks = detection_result.pose_landmarks[0]
            h, w, _ = frame.shape
            lm_list = []
            for lm in pose_landmarks:
                lm_list.append((lm.x, lm.y, lm.visibility))
            landmarks.append(lm_list)

            x_coords = [lm[0] * w for lm in lm_list if lm[2] > 0.5]
            y_coords = [lm[1] * h for lm in lm_list if lm[2] > 0.5]
            if x_coords and y_coords:
                x_min = int(min(x_coords))
                x_max = int(max(x_coords))
                y_min = int(min(y_coords))
                y_max = int(max(y_coords))
                boxes.append((x_min, y_min, x_max - x_min, y_max - y_min))

        return boxes, landmarks, pose_landmarks

    def draw_landmarks(self, frame, pose_landmarks):
        if pose_landmarks is None:
            return frame
        h, w, _ = frame.shape
        connections = [
            (11, 12), (11, 13), (13, 15), (15, 17), (15, 19), (15, 21), (17, 19),
            (12, 14), (14, 16), (16, 18), (16, 20), (16, 22), (18, 20),
            (11, 23), (12, 24), (23, 24), (23, 25), (24, 26), (25, 27), (26, 28), (27, 29), (28, 30), (27, 31), (28, 32)
        ]
        for idx, lm in enumerate(pose_landmarks):
            if lm.visibility < 0.5:
                continue
            cx = int(lm.x * w)
            cy = int(lm.y * h)
            cv2.circle(frame, (cx, cy), 3, (0, 255, 0), -1)
        for (i, j) in connections:
            if i < len(pose_landmarks) and j < len(pose_landmarks):
                if pose_landmarks[i].visibility > 0.5 and pose_landmarks[j].visibility > 0.5:
                    pt1 = (int(pose_landmarks[i].x * w), int(pose_landmarks[i].y * h))
                    pt2 = (int(pose_landmarks[j].x * w), int(pose_landmarks[j].y * h))
                    cv2.line(frame, pt1, pt2, (0, 0, 255), 2)
        return frame

    def detect_fall(self, landmarks, frame_shape, threshold_ratio=0.45):
        if not landmarks:
            return False
        lm_list = landmarks[0]
        h, w, _ = frame_shape
        if len(lm_list) < 29:
            return False
        left_shoulder = lm_list[11]
        right_shoulder = lm_list[12]
        left_hip = lm_list[23]
        right_hip = lm_list[24]
        left_ankle = lm_list[27]
        right_ankle = lm_list[28]

        points = [left_shoulder, right_shoulder, left_hip, right_hip, left_ankle, right_ankle]
        x_vals = [p[0] * w for p in points if p[2] > 0.5]
        y_vals = [p[1] * h for p in points if p[2] > 0.5]
        if len(x_vals) < 4:
            return False
        box_w = max(x_vals) - min(x_vals)
        box_h = max(y_vals) - min(y_vals)
        if box_w == 0:
            return False
        ratio = box_h / box_w
        if ratio < threshold_ratio:
            ankle_avg_y = (left_ankle[1] + right_ankle[1]) / 2
            shoulder_avg_y = (left_shoulder[1] + right_shoulder[1]) / 2
            if ankle_avg_y < shoulder_avg_y:
                return True
        return False