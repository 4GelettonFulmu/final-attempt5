"""
Hand Detection Module
Uses MediaPipe to detect hands in video frames.
"""
import cv2
import mediapipe as mp


class HandDetector:
    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.5):
        """
        Initialize the hand detector.

        Args:
            max_hands: Maximum number of hands to detect
            detection_confidence: Minimum confidence for hand detection
            tracking_confidence: Minimum confidence for hand tracking
        """
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils

    def detect(self, frame):
        """
        Detect hands in the given frame.

        Args:
            frame: BGR image from webcam

        Returns:
            List of hand positions (tuples of (x, y) for palm center)
        """
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process the frame
        results = self.hands.process(rgb_frame)

        hand_positions = []

        if results.multi_hand_landmarks:
            h, w, _ = frame.shape

            for hand_landmarks in results.multi_hand_landmarks:
                # Calculate the center of the palm (average of all landmarks)
                x_coords = [lm.x for lm in hand_landmarks.landmark]
                y_coords = [lm.y for lm in hand_landmarks.landmark]

                # Use the palm center (average of wrist and base knuckles)
                palm_x = sum(x_coords[0:9]) / 9  # Wrist and palm landmarks
                palm_y = sum(y_coords[0:9]) / 9

                # Convert normalized coordinates to pixel coordinates
                px = int(palm_x * w)
                py = int(palm_y * h)

                hand_positions.append((px, py))

        return hand_positions

    def draw_landmarks(self, frame, draw=True):
        """
        Draw hand landmarks on the frame for visualization.

        Args:
            frame: BGR image from webcam
            draw: Whether to draw landmarks

        Returns:
            Frame with landmarks drawn
        """
        if not draw:
            return frame

        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    self.mp_draw.DrawingSpec(color=(255, 0, 0), thickness=2)
                )

        return frame

    def close(self):
        """Release resources."""
        self.hands.close()
