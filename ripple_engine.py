"""
Ripple Physics Engine
Simulates water ripples using a 2D wave equation with damping.
"""
import numpy as np


class RippleEngine:
    def __init__(self, width, height, damping=0.99, propagation=0.5):
        """
        Initialize the ripple engine.

        Args:
            width: Width of the simulation grid
            height: Height of the simulation grid
            damping: Damping factor (0-1), higher = less damping
            propagation: Wave propagation speed factor
        """
        self.width = width
        self.height = height
        self.damping = damping
        self.propagation = propagation

        # Two buffers for wave simulation (current and previous)
        self.current = np.zeros((height, width), dtype=np.float32)
        self.previous = np.zeros((height, width), dtype=np.float32)

    def add_drop(self, x, y, strength=255.0, radius=15):
        """
        Add a ripple at the specified position.

        Args:
            x: X coordinate
            y: Y coordinate
            strength: Initial amplitude of the ripple
            radius: Radius of the initial disturbance
        """
        # Ensure coordinates are within bounds
        x = int(np.clip(x, 0, self.width - 1))
        y = int(np.clip(y, 0, self.height - 1))

        # Create a circular ripple
        y_grid, x_grid = np.ogrid[-radius:radius+1, -radius:radius+1]
        distance = np.sqrt(x_grid**2 + y_grid**2)
        mask = distance <= radius

        # Calculate the region to update
        y_start = max(0, y - radius)
        y_end = min(self.height, y + radius + 1)
        x_start = max(0, x - radius)
        x_end = min(self.width, x + radius + 1)

        # Calculate mask offsets
        mask_y_start = max(0, radius - y)
        mask_y_end = mask_y_start + (y_end - y_start)
        mask_x_start = max(0, radius - x)
        mask_x_end = mask_x_start + (x_end - x_start)

        # Apply the ripple with smooth falloff
        region_mask = mask[mask_y_start:mask_y_end, mask_x_start:mask_x_end]
        if region_mask.size > 0:
            # Smooth Gaussian-like falloff
            falloff = (1.0 - distance[mask_y_start:mask_y_end, mask_x_start:mask_x_end] / radius)
            falloff = np.maximum(0, falloff)
            ripple_values = strength * falloff * region_mask
            self.current[y_start:y_end, x_start:x_end] += ripple_values

    def update(self):
        """
        Update the ripple simulation using the 2D wave equation.

        The wave equation: u(t+1) = 2*u(t) - u(t-1) + c^2 * (∇^2 u(t))
        where ∇^2 is the Laplacian operator
        """
        # Calculate the Laplacian using neighboring cells
        # Laplacian approximation: (sum of neighbors) - 4 * current_cell
        laplacian = (
            np.roll(self.current, 1, axis=0) +   # up
            np.roll(self.current, -1, axis=0) +  # down
            np.roll(self.current, 1, axis=1) +   # left
            np.roll(self.current, -1, axis=1) -  # right
            4 * self.current
        ) * self.propagation

        # Wave equation with damping
        new = 2 * self.current - self.previous + laplacian
        new *= self.damping

        # Boundary conditions - dampen edges to prevent reflections
        new[0, :] *= 0.5
        new[-1, :] *= 0.5
        new[:, 0] *= 0.5
        new[:, -1] *= 0.5

        # Update buffers
        self.previous = self.current.copy()
        self.current = new

    def get_ripple_data(self):
        """
        Get the current ripple height map.

        Returns:
            numpy array of ripple heights
        """
        return self.current

    def clear(self):
        """Clear all ripples."""
        self.current.fill(0)
        self.previous.fill(0)
