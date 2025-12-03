# Interactive Webcam Ripple Effect

An interactive program that captures live video from your webcam and creates transparent ripple effects when you move your hand in front of the camera. The ripples distort and warp the camera view, creating a water-like effect.

## Features

- Real-time hand tracking using MediaPipe
- Physics-based ripple simulation
- Image distortion effect that warps the video feed
- Transparent ripple rendering with reflection effects

## Requirements

- Python 3.8+
- Webcam

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

- Move your hand in front of the camera to create ripples
- Press 'q' to quit
- Press 'c' to clear all ripples

## How It Works

1. **Hand Detection**: Uses MediaPipe Hands to detect hand positions in real-time
2. **Ripple Physics**: Simulates wave propagation using a 2D wave equation
3. **Distortion Effect**: Applies displacement mapping to warp the video based on ripple gradients
