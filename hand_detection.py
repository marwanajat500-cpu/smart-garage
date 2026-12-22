import time

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
)
from mediapipe.tasks.python.vision.core.vision_task_running_mode import (
    VisionTaskRunningMode,
)
from mediapipe.tasks.python.vision.hand_landmarker import (
    HandLandmarksConnections,
)
from gesture_control import count_raised_fingers_for_hands


class HandDetector:
    def __init__(self, model_path="hand_landmarker.task"):
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=model_path),
            running_mode=VisionTaskRunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.hand_landmarker = HandLandmarker.create_from_options(options)
        self.finger_count = 0
        self.frame_width = 0
        self.frame_height = 0
        self.connections = (
            HandLandmarksConnections.HAND_PALM_CONNECTIONS
            + HandLandmarksConnections.HAND_THUMB_CONNECTIONS
            + HandLandmarksConnections.HAND_INDEX_FINGER_CONNECTIONS
            + HandLandmarksConnections.HAND_MIDDLE_FINGER_CONNECTIONS
            + HandLandmarksConnections.HAND_RING_FINGER_CONNECTIONS
            + HandLandmarksConnections.HAND_PINKY_FINGER_CONNECTIONS
        )

    def detect(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = time.monotonic_ns() // 1_000_000
        results = self.hand_landmarker.detect_for_video(image, timestamp_ms)
        detected = bool(results.hand_landmarks)
        self.finger_count = 0

        if detected:
            self.frame_height, self.frame_width = frame.shape[:2]
            for landmarks in results.hand_landmarks:
                self._draw_landmarks(frame, landmarks)
            handednesses = [
                classifications[0].category_name if classifications else "Unknown"
                for classifications in (results.handedness or [])
            ]
            self.finger_count = count_raised_fingers_for_hands(
                results.hand_landmarks, handednesses
            )
        return frame, detected

    def _draw_landmarks(self, frame, landmarks):
        points = [
            (
                min(max(int(point.x * self.frame_width), 0), self.frame_width - 1),
                min(max(int(point.y * self.frame_height), 0), self.frame_height - 1),
            )
            for point in landmarks
        ]
        for connection in self.connections:
            cv2.line(
                frame,
                points[connection.start],
                points[connection.end],
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )
        for point in points:
            cv2.circle(frame, point, 4, (0, 0, 255), -1, cv2.LINE_AA)

    def close(self):
        self.hand_landmarker.close()
