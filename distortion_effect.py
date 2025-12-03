"""
Distortion Effect Module
Applies ripple-based distortion to video frames.
"""
import numpy as np
import cv2


class DistortionEffect:
    def __init__(self, width, height, distortion_strength=15.0):
        """
        Initialize the distortion effect.

        Args:
            width: Width of the video frame
            height: Height of the video frame
            distortion_strength: Strength of the distortion effect
        """
        self.width = width
        self.height = height
        self.distortion_strength = distortion_strength

        # Create coordinate grids for remapping
        self.map_x = np.zeros((height, width), dtype=np.float32)
        self.map_y = np.zeros((height, width), dtype=np.float32)

        # Initialize base coordinates
        for y in range(height):
            for x in range(width):
                self.map_x[y, x] = x
                self.map_y[y, x] = y

    def apply_distortion(self, frame, ripple_data):
        """
        Apply ripple-based distortion to the frame.

        Args:
            frame: Input video frame (BGR)
            ripple_data: 2D array of ripple heights from RippleEngine

        Returns:
            Distorted frame with ripple effects
        """
        # Resize ripple data to match frame size if needed
        if ripple_data.shape != (self.height, self.width):
            ripple_data = cv2.resize(ripple_data, (self.width, self.height))

        # Calculate gradients of the ripple (normal map)
        # Using Sobel operators for gradient calculation
        gradient_x = cv2.Sobel(ripple_data, cv2.CV_32F, 1, 0, ksize=3)
        gradient_y = cv2.Sobel(ripple_data, cv2.CV_32F, 0, 1, ksize=3)

        # Normalize gradients
        gradient_x = gradient_x / 255.0
        gradient_y = gradient_y / 255.0

        # Create displacement map
        # The gradients determine how much to offset each pixel
        disp_x = self.map_x + gradient_x * self.distortion_strength
        disp_y = self.map_y + gradient_y * self.distortion_strength

        # Clamp to valid ranges
        disp_x = np.clip(disp_x, 0, self.width - 1)
        disp_y = np.clip(disp_y, 0, self.height - 1)

        # Apply the distortion using remap
        distorted = cv2.remap(frame, disp_x, disp_y, cv2.INTER_LINEAR)

        # Add transparency/reflection effect based on ripple intensity
        # Create a visualization of the ripples themselves
        ripple_viz = self.create_ripple_visualization(ripple_data)

        # Blend the visualization with the distorted frame
        alpha = 0.3  # Transparency of ripple overlay
        result = cv2.addWeighted(distorted, 1.0, ripple_viz, alpha, 0)

        return result

    def create_ripple_visualization(self, ripple_data):
        """
        Create a visual representation of the ripples.

        Args:
            ripple_data: 2D array of ripple heights

        Returns:
            BGR image showing ripple highlights
        """
        # Normalize ripple data to 0-255 range
        normalized = np.abs(ripple_data)
        if normalized.max() > 0:
            normalized = (normalized / normalized.max() * 255).astype(np.uint8)
        else:
            normalized = normalized.astype(np.uint8)

        # Create a color map for the ripples (blue-white gradient for water effect)
        # Apply colormap to create beautiful ripple visualization
        colored = cv2.applyColorMap(normalized, cv2.COLORMAP_OCEAN)

        # Create highlights where ripples are strongest
        # This creates the "reflection" effect
        highlights = np.zeros_like(colored)
        strong_ripples = normalized > 50

        # White highlights on strong ripples
        highlights[strong_ripples] = [255, 255, 255]

        # Smooth the highlights
        highlights = cv2.GaussianBlur(highlights, (5, 5), 0)

        # Combine colored ripples with highlights
        result = cv2.addWeighted(colored, 0.7, highlights, 0.3, 0)

        return result

    def set_distortion_strength(self, strength):
        """
        Adjust the distortion strength.

        Args:
            strength: New distortion strength value
        """
        self.distortion_strength = strength
