import mediapipe as mp
import cv2
import math

class PoseTracker:
    def __init__(self, mode=False, complexity=1, smooth=True, detection_con=0.5, track_con=0.5):
        self.mode = mode
        self.complexity = complexity
        self.smooth = smooth
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=self.mode,
            model_complexity=self.complexity,
            smooth_landmarks=self.smooth,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_pose(self, img, draw=True):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.pose.process(img_rgb)

        if self.results.pose_landmarks:
            if draw:
                self.mp_draw.draw_landmarks(img, self.results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)
        return img

    def find_position(self, img):
        lm_list = []
        if self.results.pose_landmarks:
            h, w, c = img.shape
            for id, lm in enumerate(self.results.pose_landmarks.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
        return lm_list

    def get_cursor_and_grab(self, lm_list, dist_threshold=100):
        """
        Calculate cursor position (midpoint of wrists) and check if grabbing (wrists close).
        Landmarks: 15 (Left Wrist), 16 (Right Wrist)
        """
        if len(lm_list) < 17: # Need at least up to 16
            return None, False

        # 15: LEFT_WRIST, 16: RIGHT_WRIST
        x1, y1 = lm_list[15][1], lm_list[15][2]
        x2, y2 = lm_list[16][1], lm_list[16][2]

        # Midpoint
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        length = math.hypot(x2 - x1, y2 - y1)
        
        is_grabbing = length < dist_threshold
        
        return (cx, cy), is_grabbing
