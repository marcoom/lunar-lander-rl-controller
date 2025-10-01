# Lunar Lander RL Controller

This interactive application brings together deep reinforcement learning and human control in Gymnasium's LunarLander-v3 environment. Watch a Deep Q-Network (DQN) agent—trained through thousands of simulated landings—navigate the complexities of lunar descent, or take the controls yourself and feel the challenge of balancing thrust, orientation, and fuel efficiency.

![Interactive demo](media/demo.gif)

At its core, this project demonstrates how neural networks learn optimal control policies through trial and error. The pre-trained agent uses a Multi-Layer Perceptron (MLP) to process the lander's state (position, velocity, angle, angular velocity, and leg contact) and outputs Q-values for four discrete actions: do nothing, fire left engine, fire main engine, or fire right engine. Through the DQN algorithm, it learned to maximize cumulative rewards by safely landing the spacecraft while minimizing fuel consumption.

Whether you're exploring reinforcement learning concepts, studying action-value functions, or simply enjoy the thrill of piloting a lunar lander, this application offers a seamless blend of AI demonstration and hands-on gameplay.

## Features

- **Interactive Terminal User Interface**: Clean terminal interface with real-time status updates
- **Hybrid Control**: Seamlessly switch between AI agent and manual control mid-flight
- **Pre-trained DQN Agent**: Watch a trained Deep Q-Network successfully land the spacecraft
- **Human Override**: Your keyboard input always takes priority over the AI
- **Pause/Resume**: Freeze physics and resume gameplay at any time
- **Auto-restart**: Episodes automatically restart after completion

## Requirements

- Python 3.10+
- X11 display server (for rendering the game window)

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

### Docker

**Pre-built image available on Docker Hub:** https://hub.docker.com/r/marcoom/lunar-lander-rl-controller

#### Using pre-built image:

```bash
# Allow X11 connections (Linux)
xhost +local:docker

# Run the container
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  marcoom/lunar-lander-rl-controller

# Clean up X11 permissions after use
xhost -local:docker
```

#### Building from source:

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
docker run -it --rm \
  -e DISPLAY=$DISPLAY \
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

## Reinforcement Learning & Training

### Agent-Environment Loop

![Agent-Environment Loop](media/agent-environment-loop.png)

The agent learns through interaction with the environment in a continuous feedback loop:

1. **Observation**: The agent receives an 8-dimensional state vector containing position, velocity, angle, angular velocity, and leg contact sensors
2. **Action**: The agent selects one of 4 discrete actions (noop, fire left engine, fire main engine, fire right engine)
3. **Reward**: The environment returns a scalar reward signal based on proximity to landing pad, orientation, speed, and fuel efficiency
4. **Learning**: The DQN updates its Q-function to better predict which actions lead to higher cumulative rewards

### Deep Q-Network Architecture

The pre-trained DQN model (`./models/lunar_lander_model.zip`) uses a Multi-Layer Perceptron with the following characteristics:

**Network Specifications:**
- **Input Layer**: 8-dimensional continuous state space
  - [0-1] Position (x, y coordinates)
  - [2-3] Velocity (horizontal and vertical speed)
  - [4-5] Orientation (angle and angular velocity)
  - [6-7] Leg contact sensors (binary)
- **Hidden Layers**: Two layers of 256 neurons each with ReLU activation
- **Output Layer**: 4 Q-values (one per action: noop, left, main, right)
- **Algorithm**: DQN with experience replay and target network stabilization

**Training Configuration:**
- Training timesteps: 1,000,000
- Learning rate: 6.3e-4
- Experience replay buffer: 50,000 transitions
- Batch size: 128
- Discount factor (γ): 0.99
- Exploration: Epsilon-greedy (ε: 1.0 → 0.1 over 12% of training)
- Target network update frequency: Every 250 steps

### Reward System & Episode Scoring

Episodes are scored based on multiple factors that encourage safe, efficient landings:

**Continuous Rewards:**
- **Distance to landing pad**: Closer = higher reward
- **Speed**: Slower = higher reward
- **Orientation**: Upright = higher reward
- **Leg contact**: +10 points per leg touching ground
- **Fuel efficiency**: -0.03 points per frame for side engines, -0.3 for main engine

**Terminal Rewards:**
- **Safe landing**: +100 points
- **Crash**: -100 points

**Success threshold**: Episodes scoring **≥200 points** are considered successful.

### Training Results

![Training Progress](media/training-progress.png)

The training curve shows how the agent's performance improves over episodes. The reward signal guides the agent toward safer landings with less fuel consumption.

![Policy Comparison](media/policy-comparison.png)

The DQN learns to solve complex control problems that are difficult to hand-engineer, discovering strategies like hovering at optimal heights, using minimal fuel through precise engine control, and correcting orientation proactively.

### Train Your Own Agent

To train a new model from scratch, use the Jupyter notebook at `notebooks/train_model.ipynb`. The notebook provides a comprehensive educational walkthrough of the complete reinforcement learning pipeline, including baseline policy implementations, DQN training configuration, performance analysis, and statistical comparisons.

After training, export your model and replace `./models/lunar_lander_model.zip` to use it in the interactive application. If the model file is missing or corrupt, the application automatically falls back to **human-only mode**.

## Project Structure

```
├── app.py                          # Main application with game loop and AI integration
├── Dockerfile                      # Docker configuration for containerized deployment
├── docs/
│   └── PRD.md                     # Product Requirements Document
├── LICENSE                         # MIT License
├── media/                          # Images and demo assets
│   ├── demo.gif                   # Interactive demo showcasing gameplay
│   ├── agent-environment-loop.png # RL concept diagram
│   ├── training-progress.png      # Training metrics visualization
│   └── policy-comparison.png      # Performance comparison chart
├── models/
│   └── lunar_lander_model.zip     # Pre-trained DQN model weights
├── notebooks/
│   └── train_model.ipynb          # Jupyter notebook for training new models
├── README.md                       # This file
├── requirements.txt                # Python dependencies
└── test.py                         # Unit tests
```

## Architecture

- **Single-file application**: All runtime logic in `app.py`
- **State machine**: WELCOME → RUNNING → PAUSED → EXITING
- **Threading**: Separate thread for non-blocking keyboard input
- **Priority control**: Human input always overrides AI actions
- **Clean shutdown**: Proper resource cleanup on all exit paths

## License

This project is released under the **MIT License**. See `LICENSE` for details.