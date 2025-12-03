# CLAUDE.md - AI Assistant Guide

## Project Overview

**Interactive Webcam Ripple Effect** is a real-time computer vision application that creates water-like ripple effects on webcam video when users move their hands in front of the camera.

### Technology Stack
- **Python 3.8+** - Core language
- **OpenCV (cv2)** - Video capture and processing
- **MediaPipe** - Hand detection and tracking
- **NumPy** - Numerical computations and physics simulation

### Key Features
- Real-time hand tracking with MediaPipe Hands
- Physics-based 2D wave equation simulation
- Image distortion effects using displacement mapping
- Interactive controls for adjusting effect parameters

---

## Codebase Structure

```
final-attempt5/
├── main.py                  # Application entry point and main loop
├── hand_detector.py         # Hand detection using MediaPipe
├── ripple_engine.py         # Physics simulation for ripples
├── distortion_effect.py     # Visual distortion effects
├── requirements.txt         # Python dependencies
├── README.md               # User-facing documentation
└── .gitignore              # Git ignore patterns
```

### Module Responsibilities

#### **main.py** - WebcamRippleApp
- **Purpose**: Main application orchestration
- **Key Class**: `WebcamRippleApp`
- **Responsibilities**:
  - Webcam initialization and frame capture
  - Integration of hand detection, ripple physics, and distortion
  - Main event loop and frame processing
  - Keyboard input handling
  - UI overlay rendering (instructions)
  - Resource cleanup
- **Entry Point**: `main()` function at line 220

#### **hand_detector.py** - HandDetector
- **Purpose**: Hand detection and tracking
- **Key Class**: `HandDetector`
- **Responsibilities**:
  - MediaPipe Hands initialization
  - Hand position detection (palm center calculation)
  - Hand landmark visualization
  - Coordinate normalization and conversion
- **Key Methods**:
  - `detect(frame)`: Returns list of (x, y) hand positions
  - `draw_landmarks(frame)`: Draws hand skeleton on frame
  - `close()`: Resource cleanup

#### **ripple_engine.py** - RippleEngine
- **Purpose**: Wave physics simulation
- **Key Class**: `RippleEngine`
- **Responsibilities**:
  - 2D wave equation implementation
  - Ripple propagation simulation using Laplacian operator
  - Damping and boundary condition handling
  - Ripple generation at specified positions
- **Key Methods**:
  - `add_drop(x, y, strength, radius)`: Creates ripple at position
  - `update()`: Advances simulation by one timestep
  - `get_ripple_data()`: Returns current height map
  - `clear()`: Resets simulation state
- **Physics**: Uses `u(t+1) = 2*u(t) - u(t-1) + c² * ∇²u(t)` with damping

#### **distortion_effect.py** - DistortionEffect
- **Purpose**: Visual rendering and distortion
- **Key Class**: `DistortionEffect`
- **Responsibilities**:
  - Gradient calculation (Sobel operators)
  - Displacement map generation
  - Image warping using cv2.remap
  - Ripple visualization with color mapping
  - Overlay blending for transparency effects
- **Key Methods**:
  - `apply_distortion(frame, ripple_data)`: Warps frame based on ripples
  - `create_ripple_visualization(ripple_data)`: Creates visual overlay
  - `set_distortion_strength(strength)`: Adjusts effect intensity

---

## Architecture & Data Flow

### Component Interaction

```
┌─────────────────┐
│  Webcam Input   │
└────────┬────────┘
         │ frame (BGR)
         ▼
┌─────────────────────┐
│  HandDetector       │
│  (hand_detector.py) │
└────────┬────────────┘
         │ hand_positions [(x,y), ...]
         ▼
┌─────────────────────┐
│  RippleEngine       │
│  (ripple_engine.py) │
│  - add_drop()       │
│  - update()         │
└────────┬────────────┘
         │ ripple_data (height map)
         ▼
┌─────────────────────┐
│  DistortionEffect   │
│  (distortion_effect.py) │
│  - apply_distortion()│
└────────┬────────────┘
         │ distorted_frame
         ▼
┌─────────────────────┐
│  Display Output     │
│  (cv2.imshow)       │
└─────────────────────┘
```

### Processing Pipeline (per frame)

1. **Capture**: Webcam frame captured and horizontally flipped
2. **Detection**: HandDetector identifies hand positions
3. **Movement Check**: Compare with previous positions (30px threshold)
4. **Ripple Creation**: Add ripples at new hand positions
5. **Physics Update**: RippleEngine advances simulation one step
6. **Distortion**: Apply warping based on ripple gradients
7. **Visualization**: Overlay ripple effects with transparency
8. **Rendering**: Display final frame with UI instructions

---

## Development Conventions

### Code Style

1. **Docstrings**: All classes and public methods have descriptive docstrings
   - Format: Brief description followed by Args and Returns sections
   - Example: See `main.py:14-23`

2. **Naming Conventions**:
   - Classes: PascalCase (`HandDetector`, `RippleEngine`)
   - Functions/Methods: snake_case (`add_drop`, `apply_distortion`)
   - Constants: UPPER_SNAKE_CASE (not heavily used in this codebase)
   - Private methods: Prefix with underscore (not used extensively here)

3. **Type Hints**: Limited usage; mainly in docstrings
   - Consider adding for function signatures when modifying

4. **Import Organization**:
   - Standard library imports first
   - Third-party imports second
   - Local imports last
   - Example: See `main.py:1-11`

### Error Handling

1. **Resource Cleanup**: Always use try/finally for resource management
   - See `main.py:185-207` for proper cleanup pattern

2. **Webcam Errors**: Check `cap.isOpened()` before use
   - Raise RuntimeError with descriptive message

3. **Boundary Checking**: Always validate coordinates
   - Use `np.clip()` for array indices
   - Example: `ripple_engine.py:39`

4. **Exception Handling**: Catch specific exceptions where possible
   - Provide helpful error messages for user

### Performance Considerations

1. **NumPy Operations**: Prefer vectorized operations over loops
   - See `ripple_engine.py:77-83` for Laplacian calculation

2. **Memory Management**: Reuse buffers when possible
   - RippleEngine uses two buffers (current/previous)
   - DistortionEffect maintains map_x/map_y grids

3. **Frame Rate**: Target ~30 FPS for smooth interaction
   - cv2.waitKey(1) for minimal delay

4. **Coordinate Caching**: Store base coordinate grids
   - See `distortion_effect.py:28-31`

---

## Common Development Tasks

### Adding New Features

When adding features to this codebase:

1. **Read First**: Always read existing code before modifying
2. **Maintain Separation**: Keep concerns separated by module
3. **Follow Patterns**: Match existing class structure and naming
4. **Document**: Add docstrings for new methods
5. **Test Manually**: Run application to verify changes

### Modifying Parameters

**Ripple Physics** (`ripple_engine.py:9-22`):
- `damping`: 0.98 (higher = longer-lasting ripples)
- `propagation`: 0.5 (higher = faster wave spread)

**Distortion Strength** (`distortion_effect.py:10-21`):
- Default: 20.0
- Adjustable at runtime with +/- keys

**Hand Detection** (`hand_detector.py:10-24`):
- `max_hands`: 2 (maximum concurrent hands)
- `detection_confidence`: 0.7
- `tracking_confidence`: 0.5

### Debugging Tips

1. **Visual Debugging**: Use hand tracking display (toggle with 'h')
2. **Print Statements**: Add to process_frame() loop cautiously
3. **Parameter Tuning**: Use +/- keys for real-time adjustment
4. **Clear State**: Press 'c' to reset ripples during testing

### Testing Manually

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python main.py

# Interactive controls:
# - Move hand to create ripples
# - 'q': quit
# - 'c': clear ripples
# - 'h': toggle hand visualization
# - '+/-': adjust distortion strength
```

---

## Git Workflow

### Branch Conventions

- Development occurs on feature branches with `claude/` prefix
- Branch format: `claude/claude-md-{session-id}`
- Never push to main/master without permission

### Commit Guidelines

1. **Clear Messages**: Describe what and why, not how
2. **Logical Grouping**: One feature/fix per commit
3. **Test Before Commit**: Run application to verify
4. **No Secrets**: Never commit credentials or API keys

### Push Protocol

```bash
# Always use -u flag for first push
git push -u origin <branch-name>

# Branch must start with 'claude/' and match session ID
# Retry up to 4 times on network errors with exponential backoff
```

---

## Dependencies

### Required Packages (requirements.txt)

- **opencv-python>=4.8.0**: Video capture and processing
- **mediapipe>=0.10.0**: Hand tracking ML model
- **numpy>=1.24.0**: Numerical operations

### System Requirements

- Python 3.8 or higher
- Webcam hardware
- Operating system: Linux, macOS, or Windows

---

## Key Technical Details

### Coordinate Systems

1. **Image Coordinates**: Origin (0,0) at top-left
   - X increases rightward
   - Y increases downward

2. **MediaPipe Coordinates**: Normalized [0, 1] range
   - Converted to pixel coordinates in `hand_detector.py:58-59`

3. **Webcam Frame**: Horizontally flipped for mirror effect
   - See `main.py:74`

### Physics Simulation

**Wave Equation Implementation** (`ripple_engine.py:68-97`):
- Uses 2-buffer approach (current and previous state)
- Laplacian calculated via 4-neighbor stencil
- Boundary damping prevents edge reflections
- Update frequency: Once per frame (~30-60 Hz)

**Ripple Generation** (`ripple_engine.py:28-66`):
- Circular initial disturbance
- Gaussian-like falloff for smooth edges
- Configurable strength and radius
- Clipping for boundary conditions

### Image Distortion

**Displacement Mapping** (`distortion_effect.py:33-77`):
- Sobel gradients compute ripple normals
- Gradients offset pixel sampling locations
- cv2.remap applies distortion efficiently
- Bilinear interpolation for smooth result

**Visualization Overlay** (`distortion_effect.py:79-114`):
- COLORMAP_OCEAN for water-like appearance
- White highlights on strong ripples
- Gaussian blur for soft highlights
- Alpha blending (0.3) with distorted frame

---

## AI Assistant Guidelines

### When Analyzing Code

1. **Read modules in order**: main.py → hand_detector.py → ripple_engine.py → distortion_effect.py
2. **Understand data flow**: Follow frame through pipeline
3. **Check dependencies**: NumPy and OpenCV version compatibility
4. **Note performance**: Real-time constraints matter

### When Modifying Code

1. **Read first**: Never propose changes without reading existing code
2. **Maintain style**: Match existing patterns and conventions
3. **Test thoroughly**: Verify with webcam if possible
4. **Document changes**: Update docstrings and comments
5. **Avoid over-engineering**: Keep solutions simple and focused

### When Adding Features

1. **Respect separation**: Add to appropriate module
2. **Follow patterns**: Use similar class structure
3. **Consider performance**: Maintain real-time frame rate
4. **Update README**: If user-facing feature added

### When Debugging

1. **Check webcam access**: Common failure point
2. **Verify dependencies**: Ensure correct versions installed
3. **Review coordinates**: Boundary conditions and clipping
4. **Test parameters**: Adjust physics/distortion values

---

## Common Pitfalls to Avoid

1. **Array Indexing**: Python uses [y, x] for 2D arrays (row, column)
   - Correct: `array[y, x]` or `array[row, col]`
   - Incorrect: `array[x, y]`

2. **Color Spaces**: OpenCV uses BGR, not RGB
   - Convert for MediaPipe: `cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)`

3. **Integer Division**: Use explicit int() for pixel coordinates
   - Incorrect: `x = palm_x * w` (may be float)
   - Correct: `x = int(palm_x * w)`

4. **Resource Leaks**: Always call cleanup methods
   - MediaPipe Hands: `self.hands.close()`
   - Video capture: `self.cap.release()`
   - Windows: `cv2.destroyAllWindows()`

5. **Coordinate Bounds**: Always validate before array access
   - Use `np.clip()` or manual bounds checking

---

## Future Enhancement Ideas

Potential areas for improvement (not prioritized):

- Add multiple ripple visualization modes (COLORMAP options)
- Implement gesture recognition for different ripple types
- Add recording/playback functionality
- Support multiple cameras
- Add performance metrics display (FPS counter)
- Implement particle effects on ripple crests
- Add sound effects synchronized with ripples
- Support touch input on touchscreen devices

---

## Questions & Support

When questions arise:

1. **Code Questions**: Refer to inline docstrings and comments
2. **MediaPipe**: Check official MediaPipe documentation
3. **OpenCV**: Reference OpenCV Python documentation
4. **Physics**: Review 2D wave equation resources

---

## File Modification History

- **2025-12-03**: Initial CLAUDE.md creation with comprehensive documentation

---

*This document is intended for AI assistants working with this codebase. Keep it updated as the project evolves.*
