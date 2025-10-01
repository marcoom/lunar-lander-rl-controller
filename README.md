# Lunar Lander RL Controller

Play or watch a pre-trained RL agent land a spacecraft in Gymnasium's LunarLander-v3. Switch seamlessly between human control and AI, with live status in the terminal and smooth gameplay.

## Features

- **Interactive TUI**: Clean terminal interface with real-time status updates
- **Hybrid Control**: Seamlessly switch between AI agent and manual control
- **Pre-trained DQN Agent**: Watch a trained Deep Q-Network successfully land the spacecraft
- **Human Override**: Your keyboard input always takes priority over the AI
- **Pause/Resume**: Freeze physics and resume gameplay at any time
- **Auto-restart**: Episodes automatically restart after completion

## Requirements

- Python 3.10+
- X11 display server (for rendering the game window)
- Pre-trained model at `./models/lunar_lander_model.zip`

## Installation

### Native Python

1. Clone the repository:
```bash
git clone git@github.com:marcoom/lunar-lander-rl-controller.git
cd lunar-lander-rl-controller
```

2. Create and activate a virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Linux/Mac
# .venv\Scripts\activate   # On Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

## Configuration

### Window Scaling

You can control the pygame window size using the `WINDOW_SCALE` environment variable. This scales the original game window by the specified factor using nearest-neighbor interpolation.

**Default value**: `2` (window is 2× larger than original)

**Usage examples**:

```bash
# Native Python - default scale (2x)
python app.py

# Native Python - custom scale (4x)
WINDOW_SCALE=4 python app.py

# Native Python - no scaling (1x - original size)
WINDOW_SCALE=1 python app.py
```

**Notes**:
- Expected values are powers of 2 (1, 2, 4, 8), but any positive integer works
- Non-integer values are converted to integers (e.g., `3.7` becomes `3`)
- Invalid values (strings, negative, zero) default to `2`
- Scaling uses nearest-neighbor interpolation to preserve pixel-perfect rendering

### Docker

1. Build the Docker image:
```bash
docker build -t lunar-lander .
```

2. Allow X11 connections (Linux):
```bash
xhost +local:docker
```

3. Run the container:
```bash
# Default scale (2x)
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  lunar-lander

# Custom scale (4x)
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -e WINDOW_SCALE=4 \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  lunar-lander
```

4. Clean up X11 permissions after use:
```bash
xhost -local:docker
```

## Controls

| Key | Action | Description |
|-----|--------|-------------|
| **Enter** | Start Game | Begin gameplay from welcome screen |
| **↑** | Main Engine | Fire main engine (upward thrust) |
| **←** | Left Engine | Fire left orientation engine |
| **→** | Right Engine | Fire right orientation engine |
| **A** | Toggle Agent | Enable/disable AI agent |
| **P** | Pause/Resume | Freeze or resume physics |
| **R** | Reset Episode | Manually reset current episode |
| **Q** | Quit | Return to main menu |
| **Ctrl+C** | Exit | Emergency shutdown (clean exit) |

### Control Priority

- When the AI agent is enabled, your keyboard input **always overrides** the agent's actions
- If both left and right arrow keys are pressed simultaneously, no action is taken (noop)
- The up arrow key has the highest priority among directional inputs

## Gameplay

1. **Launch**: Run `python app.py` to start the application
2. **Welcome Screen**: Press Enter to begin
3. **Play/Watch**:
   - Press A to toggle between AI control and manual control
   - Use arrow keys to control the spacecraft manually
   - Press P to pause/resume at any time
4. **Episodes**:
   - Episodes automatically restart after landing or crashing
   - Last episode reward is displayed in the terminal
   - Press R to manually reset an episode
5. **Exit**: Press Q to return to the menu, or Ctrl+C to exit entirely

## Model Information

The pre-trained DQN model is located at `./models/lunar_lander_model.zip`. This model was trained using Stable Baselines3 on the LunarLander-v3 environment with discrete actions.

**Training details:**
- Algorithm: Deep Q-Network (DQN)
- Environment: LunarLander-v3 (discrete action space)
- No VecNormalize or special wrappers used
- Success threshold: 200+ points

If the model file is missing or corrupt, the application will automatically fall back to **human-only mode** where you can still play manually.

## Episode Scoring

Episodes are scored based on:
- **Distance to landing pad**: Closer = higher reward
- **Speed**: Slower = higher reward
- **Orientation**: Upright = higher reward
- **Leg contact**: +10 points per leg touching ground
- **Engine usage**: -0.03 points per frame for side engines, -0.3 for main engine
- **Landing outcome**: +100 for safe landing, -100 for crash

An episode scoring **≥200 points** is considered successful.

## Troubleshooting

### "Model file not found or corrupt"
The application will run in human-only mode. You can still play manually, but the AI agent will be disabled. To enable the agent, ensure `./models/lunar_lander_model.zip` exists.

### "Failed to create environment"
Make sure all dependencies are installed correctly:
```bash
pip install -r requirements.txt
```

### X11 Display Issues (Docker)
If the game window doesn't appear:
1. Verify X11 forwarding is enabled: `echo $DISPLAY`
2. Check X11 permissions: `xhost +local:docker`
3. Ensure `/tmp/.X11-unix` is mounted correctly
4. Try setting DISPLAY explicitly: `-e DISPLAY=:0`

### Window Closes Immediately
If running in Docker without proper X11 setup, the application may fail to create the window. Verify your X11 configuration.

### Poor Performance
The application runs at native speed without FPS caps. If performance is poor:
- Close other GPU-intensive applications
- Verify Box2D is properly installed: `pip install gymnasium[box2d]`

## Development

To train a new model, use the Jupyter notebook in `notebooks/train_model.ipynb`. Training is separate from the runtime application.

## License

See [LICENSE](LICENSE) file for details.

## Architecture

- **Single-file application**: All runtime logic in `app.py`
- **State machine**: WELCOME → RUNNING → PAUSED → EXITING
- **Threading**: Separate thread for non-blocking keyboard input
- **Priority control**: Human input always overrides AI actions
- **Clean shutdown**: Proper resource cleanup on all exit paths

For more details, see [docs/PRD.md](docs/PRD.md).
