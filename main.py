#!/usr/bin/env python3
"""
Interactive Webcam Ripple Effect
Main application that integrates hand detection, ripple physics, and distortion effects.
"""
import cv2
import numpy as np
import sys
from ripple_engine import RippleEngine
from hand_detector import HandDetector
from distortion_effect import DistortionEffect


class WebcamRippleApp:
    def __init__(self, camera_id=0, width=640, height=480):
        """
        Initialize the webcam ripple application.

        Args:
            camera_id: ID of the camera to use (0 for default)
            width: Width of the video capture
            height: Height of the video capture
        """
        self.width = width
        self.height = height

        # Initialize webcam
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        if not self.cap.isOpened():
            raise RuntimeError("Failed to open webcam")

        # Get actual dimensions (may differ from requested)
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"Webcam initialized: {self.width}x{self.height}")

        # Initialize components
        self.hand_detector = HandDetector(max_hands=2)
        self.ripple_engine = RippleEngine(
            width=self.width,
            height=self.height,
            damping=0.98,
            propagation=0.5
        )
        self.distortion_effect = DistortionEffect(
            width=self.width,
            height=self.height,
            distortion_strength=20.0
        )

        # Track previous hand positions to detect movement
        self.prev_hand_positions = []

        # Settings
        self.show_hands = True
        self.running = True

    def process_frame(self):
        """
        Process a single frame from the webcam.

        Returns:
            Processed frame with ripple effects
        """
        ret, frame = self.cap.read()
        if not ret:
            return None

        # Mirror the frame for more intuitive interaction
        frame = cv2.flip(frame, 1)

        # Detect hands
        hand_positions = self.hand_detector.detect(frame)

        # Add ripples at hand positions
        for x, y in hand_positions:
            # Check if this is a new position or hand is moving
            is_new_position = True
            for prev_x, prev_y in self.prev_hand_positions:
                distance = np.sqrt((x - prev_x)**2 + (y - prev_y)**2)
                if distance < 30:  # If hand moved less than 30 pixels, don't add ripple
                    is_new_position = False
                    break

            if is_new_position or len(self.prev_hand_positions) == 0:
                # Add ripple at hand position
                self.ripple_engine.add_drop(x, y, strength=200.0, radius=20)

        # Update previous positions
        self.prev_hand_positions = hand_positions

        # Update ripple physics
        self.ripple_engine.update()

        # Get ripple data
        ripple_data = self.ripple_engine.get_ripple_data()

        # Apply distortion effect
        processed_frame = self.distortion_effect.apply_distortion(frame, ripple_data)

        # Draw hand landmarks if enabled
        if self.show_hands:
            processed_frame = self.hand_detector.draw_landmarks(processed_frame)

        # Add instructions to frame
        self.draw_instructions(processed_frame)

        return processed_frame

    def draw_instructions(self, frame):
        """
        Draw instructions on the frame.

        Args:
            frame: Frame to draw on
        """
        instructions = [
            "Move your hand to create ripples",
            "Press 'q' to quit",
            "Press 'c' to clear ripples",
            "Press 'h' to toggle hand tracking display",
            "Press '+/-' to adjust distortion"
        ]

        y_offset = 30
        for i, instruction in enumerate(instructions):
            cv2.putText(
                frame,
                instruction,
                (10, y_offset + i * 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1,
                cv2.LINE_AA
            )

        # Add a semi-transparent background for better readability
        overlay = frame.copy()
        cv2.rectangle(overlay, (5, 10), (400, y_offset + len(instructions) * 25 + 5), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

    def handle_keyboard(self, key):
        """
        Handle keyboard input.

        Args:
            key: Key code from cv2.waitKey()
        """
        if key == ord('q'):
            self.running = False
        elif key == ord('c'):
            self.ripple_engine.clear()
            print("Ripples cleared")
        elif key == ord('h'):
            self.show_hands = not self.show_hands
            print(f"Hand tracking display: {'ON' if self.show_hands else 'OFF'}")
        elif key == ord('+') or key == ord('='):
            current = self.distortion_effect.distortion_strength
            self.distortion_effect.set_distortion_strength(current + 2.0)
            print(f"Distortion strength: {self.distortion_effect.distortion_strength:.1f}")
        elif key == ord('-') or key == ord('_'):
            current = self.distortion_effect.distortion_strength
            new_strength = max(0.0, current - 2.0)
            self.distortion_effect.set_distortion_strength(new_strength)
            print(f"Distortion strength: {self.distortion_effect.distortion_strength:.1f}")

    def run(self):
        """
        Run the main application loop.
        """
        print("\n" + "="*50)
        print("Interactive Webcam Ripple Effect")
        print("="*50)
        print("\nStarting application...")
        print("Move your hand in front of the camera to create ripples!\n")

        window_name = "Webcam Ripple Effect"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

        try:
            while self.running:
                frame = self.process_frame()

                if frame is None:
                    print("Failed to capture frame")
                    break

                cv2.imshow(window_name, frame)

                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key != 255:  # 255 means no key pressed
                    self.handle_keyboard(key)

        except KeyboardInterrupt:
            print("\nInterrupted by user")
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cleanup()

    def cleanup(self):
        """
        Clean up resources.
        """
        print("\nCleaning up...")
        self.cap.release()
        self.hand_detector.close()
        cv2.destroyAllWindows()
        print("Application closed")


def main():
    """
    Main entry point.
    """
    try:
        app = WebcamRippleApp(camera_id=0, width=640, height=480)
        app.run()
    except RuntimeError as e:
        print(f"Error: {e}")
        print("\nMake sure you have a webcam connected and permissions are granted.")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
