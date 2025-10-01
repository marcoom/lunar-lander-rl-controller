# Product Requirements Document (PRD)

**Project:** Lunar Lander RL — Interactive TUI + Window  
**Author:** Marco Mongi  
**Target Environment:** Linux (Docker image provided)  
**Gymnasium Environment:** LunarLander-v3 (discrete actions)  
**Last Updated:** October 2025

---

## 1. Project Overview

### 1.1 Goal

Provide a runnable Python application that:

- Loads a pre-trained Stable Baselines3 DQN model for Gymnasium LunarLander-v3 (discrete action space)
- Starts with a Terminal User Interface (TUI) 
- Opens a game window on "Play" command, allowing both AI agent and human control
- Prioritizes human input when both agent and user provide actions simultaneously
- Displays live status in terminal (agent state, pause state, last episode reward)
- Supports pause/resume, manual episode reset, and graceful quit operations
- Auto-restarts episodes indefinitely until user quits

### 1.2 Language Requirements

All on-screen text (terminal output and any window messages) must be in English.

---

## 2. Project Structure

```
./
├─ README.md
├─ requirements.txt
├─ app.py
├─ models/
│  └─ lunar_lander_model.zip
├─ notebooks/
│  └─ train_model.ipynb
├─ docs/
│  └─ PRD.md
├─ Dockerfile
├─ LICENSE
└─ .gitignore
```

### 2.1 File Descriptions

- **app.py**: Single entry point for the application (no CLI flags)
- **models/lunar_lander_model.zip**: Pre-trained DQN model file
- **notebooks/train_model.ipynb**: Training notebook (separate from runtime)
- **requirements.txt**: Pinned Python dependencies
- **Dockerfile**: Container build specification
- **README.md**: User documentation (run instructions, keymap, setup)
- **docs/PRD.md**: This document

---

## 3. Scope Definition

### 3.1 In Scope

- Loading pre-trained SB3 DQN model from fixed path
- Terminal-based main menu and status display
- Windowed gameplay with Gymnasium rendering
- Human-agent hybrid control with human priority
- Pause/resume functionality
- Manual episode reset
- Auto-restart on episode completion
- Clean shutdown (Q key and Ctrl+C)
- Docker containerization

### 3.2 Out of Scope / Non-Goals

- No training within the executable (training happens in separate notebook)
- No checkpoint management or model validation
- No normalization/wrapper loading (training uses no VecNormalize)
- No CLI flags or configuration files
- No test suite or unit tests
- No demo/recording modes
- No metrics persistence (no CSV/JSON/logs)
- No determinism or reproducibility requirements
- No GPU support needed for inference

---

## 4. Technical Requirements

### 4.1 Environment Setup

**Gymnasium Environment:**
- Environment: `LunarLander-v3`
- Action space: Discrete (4 actions)
  - 0 = No operation
  - 1 = Fire left orientation engine
  - 2 = Fire main engine (upward thrust)
  - 3 = Fire right orientation engine

**Rendering Modes:**
- Training: `render_mode=None` or `rgb_array`
- Inference/Play: `render_mode="human"` (windowed)

**Model Loading:**
- Path: `./models/lunar_lander_model.zip`
- Method: `DQN.load("./models/lunar_lander_model.zip", env=env)`
- Training reference: No VecNormalize or special wrappers used

### 4.2 Dependencies

Required libraries (versions to be pinned in requirements.txt):

- `gymnasium[box2d]` - Environment and Box2D physics
- `stable-baselines3` - DQN model loading and inference
- `rich` - Terminal UI formatting
- `readchar` - Portable keyboard input capture

---

## 5. User Flow & State Machine

### 5.1 Application States

**WELCOME**
- Initial state on application start
- Display: Title, description, keymap, "Press Enter to Play"
- Agent default state: ON
- Action: Enter key → transition to RUNNING

**RUNNING**
- Gameplay active, environment stepping
- Window open with Gymnasium rendering
- Terminal displays:
  - Agent status: ON/OFF
  - Keymap reminder
  - Last Episode Reward (updates on episode end)
- Actions:
  - P → PAUSED
  - Q or Ctrl+C → EXITING

**PAUSED**
- Physics frozen (no `env.step()` calls)
- Window frozen on last frame (no overlay)
- Terminal displays: "Paused (press P to resume)"
- Actions:
  - P → RUNNING
  - Q or Ctrl+C → EXITING

**EXITING**
- Cleanup operations:
  1. Close game window
  2. Destroy environment instance
  3. Stop key reader thread
- Transition: → WELCOME (or exit if triggered from WELCOME)

### 5.2 State Transitions

```
WELCOME → (Enter) → RUNNING
RUNNING → (P) → PAUSED
PAUSED → (P) → RUNNING
RUNNING → (Q or Ctrl+C) → EXITING → WELCOME
PAUSED → (Q or Ctrl+C) → EXITING → WELCOME
WELCOME → (Ctrl+C) → EXIT APPLICATION
```

---

## 6. Control Scheme

### 6.1 Keyboard Mapping

| Key | Action | State Availability |
|-----|--------|-------------------|
| Enter | Start playing | WELCOME only |
| ← (Left Arrow) | Fire left engine (action 1) | RUNNING |
| ↑ (Up Arrow) | Fire main engine (action 2) | RUNNING |
| → (Right Arrow) | Fire right engine (action 3) | RUNNING |
| A | Toggle Agent ON/OFF | RUNNING, PAUSED |
| P | Pause/Resume | RUNNING, PAUSED |
| R | Reset current episode | RUNNING, PAUSED |
| Q | Quit to main menu | RUNNING, PAUSED |
| Ctrl+C | Emergency quit (clean shutdown) | Any state |

### 6.2 Input Priority Rules

**Agent vs Human Control:**
- If Agent is ON and no human key is pressed: Agent's action executed
- If Agent is ON and human key is pressed: Human action executed (human overrides)
- If Agent is OFF: Only human actions executed (noop if no key pressed)

**Simultaneous Key Handling:**

When multiple keys are pressed in the same frame, apply deterministic priority:

1. ↑ (Up Arrow) has highest priority
2. ← (Left Arrow) has medium priority  
3. → (Right Arrow) has medium priority
4. If both ← and → pressed simultaneously: Execute noop (action 0)
5. If no movement key pressed: noop (action 0)

**Key Debouncing:**

Implement basic edge-triggered detection or debouncing to prevent unintended repeated toggles when keys are held down (specifically for A, P, R, Q keys).

### 6.3 Mode Display Logic

Terminal should display agent status as:
- **"Agent: ON"** when agent is enabled
- **"Agent: OFF"** when agent is disabled

The display updates only on state changes, not every frame.

---

## 7. Episode Management

### 7.1 Episode Lifecycle

**Auto-restart behavior:**
- When episode reaches `terminated=True` or `truncated=True`:
  1. Display "Last Episode Reward: {value}" in terminal
  2. Immediately call `env.reset()` and start next episode
  3. Continue indefinitely until user quits

**Manual reset (R key):**
- When R is pressed during RUNNING or PAUSED:
  1. Display current episode reward before reset
  2. Call `env.reset()` immediately
  3. Resume gameplay in RUNNING state

### 7.2 Reward Display

- Update "Last Episode Reward" field in terminal only at episode boundaries
- Show reward of interrupted episodes when R key is pressed
- Display format: `Last Episode Reward: {value:.2f}`

---

## 8. Terminal User Interface (TUI)

### 8.1 Layout Requirements

Use `rich` library for clean, readable formatting. Keep implementation simple:

**WELCOME Screen:**
```
╔═══════════════════════════════════════╗
║     LUNAR LANDER RL CONTROLLER        ║
╠═══════════════════════════════════════╣
║                                       ║
║  Watch the AI agent land safely!     ║
║                                       ║
║  Controls:                            ║
║    ← → Fire left/right engines       ║
║    ↑   Fire main engine (up)         ║
║    A   Toggle AI Agent               ║
║    P   Pause/Resume                  ║
║    R   Reset Episode                 ║
║    Q   Quit to menu                  ║
║                                       ║
║  Press Enter to Play                 ║
╚═══════════════════════════════════════╝
```

**RUNNING Screen:**
```
─────────────────────────────────────────
Agent: ON
─────────────────────────────────────────
Controls: ←/↑/→ Move | A Agent | P Pause | R Reset | Q Quit
─────────────────────────────────────────
Last Episode Reward: 245.32
─────────────────────────────────────────
```

**PAUSED Screen:**
```
─────────────────────────────────────────
Agent: ON
─────────────────────────────────────────
Paused (press P to resume)
─────────────────────────────────────────
Controls: ←/↑/→ Move | A Agent | P Pause | R Reset | Q Quit
─────────────────────────────────────────
Last Episode Reward: 245.32
─────────────────────────────────────────
```

### 8.2 Display Guidelines

- No scrolling logs or verbose output
- No progress bars or animated elements
- No window overlays (keep game window clean)
- Update terminal only on state changes, not every frame
- Graceful degradation: If rich output fails, fall back to simple print statements

---

## 9. Threading Architecture

### 9.1 Thread Design

**Key Reader Thread:**
- Non-blocking keyboard input capture
- Runs continuously during RUNNING and PAUSED states
- Pushes key events into thread-safe queue
- Started when transitioning to RUNNING
- Stopped when returning to WELCOME

**Main Thread:**
- Event loop that processes queued key events
- Drives environment stepping (`env.step()`)
- Manages window rendering
- Handles state transitions

### 9.2 Queue Management

- Use `queue.Queue` for thread-safe event passing
- Key reader pushes events: `('key', 'arrow_up')`, `('toggle_agent',)`, etc.
- Main loop pops events at beginning of each iteration
- Clear queue when transitioning between states to avoid buffered inputs

---

## 10. Error Handling & Edge Cases

### 10.1 Required Error Handling

**Model Loading Failure:**
- If `./models/lunar_lander_model.zip` is missing or corrupt:
  1. Display clear terminal message: "Model file not found or corrupt"
  2. Fall back to HUMAN-only mode (Agent permanently OFF)
  3. Keep application usable for manual control

**Environment Creation Failure:**
- If environment fails to create at startup:
  1. Display error message
  2. Exit gracefully with non-zero status code
- Note: Runtime environment failures should not occur under normal conditions

**Non-TTY Environment:**
- If terminal does not support rich formatting:
  1. Detect TTY capability
  2. Fall back to simple print statements
  3. Maintain functionality with degraded formatting

### 10.2 Edge Case Behaviors

**Toggle Agent Mid-Frame:**
- Apply agent state change from next step forward
- Do not mix actions from different agent states in single step

**Pause During Descent:**
- Upon resume, do not replay buffered keyboard inputs
- Clear input queue before resuming

**Window Close by User (X button):**
- Treat as equivalent to Q key press
- Perform clean shutdown and return to WELCOME

---

## 11. Performance Specifications

### 11.1 Timing Behavior

**Frame Rate:**
- No fixed FPS target or cap
- Run at "whatever the system provides"
- Do not enforce artificial delays or rate limiting

**Pause State:**
- Must NOT call `env.step()` when PAUSED
- Physics must be completely frozen
- Window should remain responsive (not frozen/white screen)

### 11.2 Resource Management

- Environment instance created only during RUNNING state
- Environment destroyed when returning to WELCOME
- Clean up all resources (threads, windows, env) on any exit path

---

## 12. Signal Handling & Cleanup

### 12.1 Signal Capture

**SIGINT (Ctrl+C):**
- Catch signal in all application states
- Perform identical cleanup as Q key:
  1. Stop key reader thread
  2. Close game window if open
  3. Destroy environment if exists
  4. Return to WELCOME state
- If already in WELCOME, exit application

### 12.2 Cleanup Checklist

On any exit path (Q, Ctrl+C, application quit):
- ✓ Stop and join key reader thread
- ✓ Close Gymnasium window
- ✓ Call `env.close()`
- ✓ Clear event queue
- ✓ Release any held resources

---

## 13. Dockerization

### 13.1 Docker Image Specifications

**Base Image:**
- Slim Python 3.10+ base image

**Python Dependencies:**
- Install from `requirements.txt` with pinned versions

### 13.2 Container Configuration

**Model File:**
- Model file is built into the image at `./models/lunar_lander_model.zip`
- No volume mounts required

**Display Setup:**
- Container needs X11 forwarding for window display
- Document environment variables and mount points in README:
  - `DISPLAY` environment variable
  - `/tmp/.X11-unix` socket mount
  - X server authentication (`xhost` commands)

### 13.3 Build & Run

**Dockerfile location:** `./Dockerfile`  
**Build context:** Project root directory  
**Entry point:** `python app.py`

---

## 14. Documentation Requirements

### 14.1 README.md Contents

**Required Sections:**
1. **Project Overview** - Brief description of the application
2. **Installation** - How to build/run with Docker
3. **Usage** - How to start the application and play
4. **Controls** - Complete keymap table
5. **Model Information** - Location and training reference
6. **Troubleshooting** - Common issues (X11 display, etc.)

**Display Setup Instructions:**
- X11 forwarding setup (generic, no OS-specific instructions)
- Docker run command with required flags
- Display permission configuration

### 14.2 Code Documentation

- Minimal inline comments
- Docstrings for main functions/classes
- Clear variable naming (self-documenting code preferred)

---

## 15. Deliverables

### 15.1 Required Files

- ✓ `app.py` - Single entry point, no CLI flags
- ✓ `requirements.txt` - Pinned dependency versions
- ✓ `Dockerfile` - Builds runnable container image
- ✓ `README.md` - User documentation
- ✓ `models/lunar_lander_model.zip` - Pre-trained model (from training)
- ✓ `.gitignore` - Exclude Python cache, logs, etc.
- ✓ `LICENSE` - Project license
- ✓ `docs/PRD.md` - This document

### 15.2 Optional Files

- Training notebook (`notebooks/train_model.ipynb`) - Reference only
- Additional documentation as needed

---

## 16. Acceptance Criteria

### 16.1 Core Functionality

- [ ] Application starts with WELCOME screen in English
- [ ] Keymap and instructions clearly displayed
- [ ] Pressing Enter opens game window
- [ ] Agent is ON by default at start
- [ ] Terminal displays Agent status, Pause status, and keymap

### 16.2 Control & Interaction

- [ ] Human arrow key input overrides agent actions
- [ ] A key toggles agent ON/OFF
- [ ] P key pauses gameplay (physics frozen)
- [ ] P key while paused resumes gameplay
- [ ] R key resets episode and displays reward

### 16.3 Episode Management

- [ ] Episode auto-restarts on termination/truncation
- [ ] "Last Episode Reward" displays at episode boundaries
- [ ] Reward updates only on episode end, not every frame

### 16.4 Exit & Cleanup

- [ ] Q key closes window and returns to WELCOME
- [ ] Ctrl+C performs clean shutdown
- [ ] Environment properly destroyed on exit
- [ ] No orphaned processes or windows

### 16.5 Error Handling

- [ ] Missing model file handled gracefully (HUMAN mode fallback)
- [ ] Non-TTY environments degrade gracefully
- [ ] No crashes on invalid input or unexpected states

### 16.6 Docker & Deployment

- [ ] Docker image builds successfully
- [ ] Application runs in container with X11 forwarding
- [ ] README includes clear setup instructions
- [ ] No external files created (no logs, videos, CSVs)

### 16.7 Non-Functional Requirements

- [ ] No CLI flags or configuration files required
- [ ] All text in English
- [ ] Code is readable and maintainable
- [ ] Performance is acceptable ("whatever the system gives")

---

## 17. Success Metrics

**User Experience:**
- User can launch and play within 2 minutes of reading README
- Controls are intuitive and responsive
- No confusing errors or unclear states

**Technical Quality:**
- Clean shutdown on all exit paths (no warnings/errors)
- No memory leaks during extended play sessions
- Smooth transitions between states

**Documentation:**
- README is clear and sufficient for new users
- No additional questions needed to run the application

---

## 18. Future Enhancements (Not in Current Scope)

- Multiple model support or model selection
- Performance metrics (average reward, success rate)
- Replay recording and playback
- Web-based UI instead of terminal
- Multi-agent comparison modes
- Configurable control schemes

---

**Document Version:** 1.0  
**Status:** Approved for Implementation  
**Next Review:** Post-Implementation