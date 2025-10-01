# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Lunar Lander RL Controller - An interactive terminal UI application that lets users play or watch a pre-trained Deep Q-Network (DQN) agent land a spacecraft in Gymnasium's LunarLander-v3 environment. The application supports seamless switching between AI control and human control with live status updates in the terminal.

## Key Technologies

- **Gymnasium**: LunarLander-v3 environment (discrete action space: 4 actions)
- **Stable Baselines3**: DQN model for RL agent inference (no training in runtime)
- **Rich**: Terminal UI formatting
- **readchar**: Keyboard input capture

## Architecture

### Single-File Application
The entire runtime application is in [app.py](app.py) with no CLI flags or configuration files. Training happens separately in [notebooks/train_model.ipynb](notebooks/train_model.ipynb).

### State Machine
The application operates through distinct states:
- **WELCOME**: Initial menu state, displays controls and waits for Enter key
- **RUNNING**: Active gameplay with environment stepping and rendering
- **PAUSED**: Physics frozen, window displays last frame
- **EXITING**: Cleanup operations before returning to WELCOME

### Threading Architecture
- **Key Reader Thread**: Non-blocking keyboard input capture, pushes events to thread-safe queue
- **Main Thread**: Event loop processing, environment stepping, rendering, state transitions

### Control Priority System
Human input always overrides AI actions when both are present:
- Agent ON + no human input → Agent's action executes
- Agent ON + human input → Human action executes (override)
- Agent OFF → Only human actions (noop if no key pressed)

## Environment Details

**LunarLander-v3** uses discrete actions (0=noop, 1=left engine, 2=main engine, 3=right engine) and provides 8-dimensional observations: [x_pos, y_pos, x_vel, y_vel, angle, angular_vel, left_leg_contact, right_leg_contact].

**Rendering modes**:
- Training: `render_mode=None` or `"rgb_array"`
- Runtime/Play: `render_mode="human"` (windowed)

## Model Information

Pre-trained DQN model located at [models/lunar_lander_model.zip](models/lunar_lander_model.zip). Training used no VecNormalize or special wrappers. Model is loaded via: `DQN.load("./models/lunar_lander_model.zip", env=env)`

## Development Commands

```bash
# Run the application
python app.py

# Train a new model (separate notebook - not part of runtime)
jupyter notebook notebooks/train_model.ipynb

# Run with Docker (requires X11 forwarding)
docker build -t lunar-lander .
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  lunar-lander
```

## Key Implementation Notes

### Episode Management
- Auto-restart: When episode terminates/truncates, display reward and immediately reset
- Manual reset (R key): Display current reward, call `env.reset()`, resume in RUNNING state
- Reward display updates only at episode boundaries, not every frame

### Input Handling
- Key debouncing implemented for toggle keys (A, P, R, Q) to prevent unintended repeated actions
- Input queue cleared when transitioning between states to avoid buffered inputs
- Simultaneous directional key priority: Up > Left/Right, Left+Right together = noop

### Error Handling
- Missing model file → Fall back to HUMAN-only mode (Agent permanently OFF)
- Environment creation failure → Display error and exit with non-zero status
- Non-TTY environment → Degrade gracefully to simple print statements

### Cleanup Requirements
On any exit path (Q, Ctrl+C, or window close):
1. Stop and join key reader thread
2. Close Gymnasium window
3. Call `env.close()`
4. Clear event queue

### Performance
- No fixed FPS target or artificial delays
- Environment stepping only during RUNNING state (not PAUSED)
- Resources created/destroyed per gameplay session

## Episode Success Criteria

An episode scoring ≥200 points is considered successful. Reward calculation includes:
- Distance to landing pad (closer = higher reward)
- Speed (slower = higher reward)
- Angle (upright = higher reward)
- Leg contact (+10 points per leg touching ground)
- Engine firing penalties (-0.03 for side engines, -0.3 for main engine per frame)
- Terminal rewards: +100 for safe landing, -100 for crash

## File Structure

```
./
├── app.py                      # Main application (single entry point)
├── models/
│   └── lunar_lander_model.zip  # Pre-trained DQN model
├── notebooks/
│   └── train_model.ipynb       # Training notebook (separate from runtime)
├── requirements.txt            # Pinned Python dependencies
├── Dockerfile                  # Container build specification
├── README.md                   # User documentation
└── docs/
    └── PRD.md                  # Complete product requirements
```

## Code Style Guidelines

- **Pythonic code**: Follow Python idioms and best practices
- **PEP 8**: Standard Python style guide for formatting
- **PEP 257**: Docstring conventions
- **Modularity**: Keep functions focused and single-purpose
- **Simplicity**: Prefer simple, readable implementations over clever solutions
- **Self-documenting**: Use clear variable and function names
- **Comments**: Only add brief comments explaining "why" when it adds value; code should be self-explanatory
- **Minimalism**: Avoid unnecessary code or over-engineering

## Language Requirements

All on-screen text (terminal and window) must be in English.
