#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lunar Lander RL Controller - Interactive TUI application for watching/playing
with a pre-trained DQN agent in Gymnasium's LunarLander-v3 environment.
"""

import os
import sys
import signal
from enum import Enum
from pathlib import Path

import gymnasium as gym
from stable_baselines3 import DQN
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.live import Live
import pygame
import readchar


# Action constants
NOOP, LEFT_ENGINE, MAIN_ENGINE, RIGHT_ENGINE = 0, 1, 2, 3

# Model path
MODEL_PATH = "./models/lunar_lander_model.zip"


class AppState(Enum):
    """Application states."""
    WELCOME = "welcome"
    RUNNING = "running"
    PAUSED = "paused"
    EXITING = "exiting"


class LunarLanderApp:
    """Main application controller."""

    def __init__(self):
        self.console = Console()
        self.live = None
        self.state = AppState.WELCOME
        self.agent_enabled = True
        self.last_reward = 0.0
        self.env = None
        self.model = None
        self.paused = False
        self.episode_reward = 0.0
        self.obs = None
        self.clock = None
        self.scaled_display = None

        # Key state tracking for debouncing toggle keys
        self.key_just_pressed = {
            pygame.K_a: False,
            pygame.K_p: False,
            pygame.K_r: False,
            pygame.K_q: False
        }

        # Load window scale from environment variable
        self.window_scale = self._get_window_scale()

        # Load model
        self._load_model()

        # Setup signal handler
        signal.signal(signal.SIGINT, self._signal_handler)

    def _get_window_scale(self):
        """Get window scale from environment variable with validation."""
        try:
            scale_str = os.environ.get('WINDOW_SCALE', '2')
            scale = int(float(scale_str))
            if scale <= 0:
                return 2
            return scale
        except (ValueError, TypeError):
            return 2

    def _load_model(self):
        """Load DQN model with fallback to human-only mode."""
        if not Path(MODEL_PATH).exists():
            self.console.print("[yellow]Model file not found or corrupt[/yellow]")
            self.console.print("[yellow]Running in HUMAN-only mode[/yellow]\n")
            self.agent_enabled = False
            return

        try:
            # Create temporary environment for model loading
            temp_env = gym.make("LunarLander-v3", render_mode=None)
            self.model = DQN.load(MODEL_PATH, env=temp_env)
            temp_env.close()
        except Exception as e:
            self.console.print(f"[yellow]Failed to load model: {e}[/yellow]")
            self.console.print("[yellow]Running in HUMAN-only mode[/yellow]\n")
            self.agent_enabled = False
            self.model = None

    def _signal_handler(self, signum, frame):
        """Handle Ctrl+C signal."""
        if self.state == AppState.WELCOME:
            self._cleanup()
            sys.exit(0)
        else:
            self.state = AppState.EXITING

    def show_welcome_screen(self):
        """Build welcome screen renderable."""
        welcome_text = Text()
        welcome_text.append("LUNAR LANDER RL CONTROLLER\n\n", style="bold cyan")
        welcome_text.append("Watch the AI agent land safely!\n\n")
        welcome_text.append("Controls:\n", style="bold")
        welcome_text.append("  <- -> Fire left/right engines\n")
        welcome_text.append("  ^     Fire main engine (up)\n")
        welcome_text.append("  A     Toggle AI Agent\n")
        welcome_text.append("  P     Pause/Resume\n")
        welcome_text.append("  R     Reset Episode\n")
        welcome_text.append("  Q     Quit to menu\n\n")
        welcome_text.append("Press Enter to Play", style="bold green")

        return Panel(welcome_text, border_style="cyan", padding=(1, 2))

    def show_running_status(self):
        """Build running status renderable."""
        agent_status = "ON" if self.agent_enabled else "OFF"
        agent_color = "green" if self.agent_enabled else "red"

        text = Text()
        text.append("-" * 45 + "\n")
        text.append(f"Agent: {agent_status}\n", style=agent_color)
        text.append("-" * 45 + "\n")
        text.append("Controls: Arrows Move | A Agent | P Pause | R Reset | Q Quit\n")
        text.append("-" * 45 + "\n")
        text.append(f"Last Episode Reward: {self.last_reward:.2f}\n")
        text.append("-" * 45)

        return text

    def show_paused_status(self):
        """Build paused status renderable."""
        agent_status = "ON" if self.agent_enabled else "OFF"
        agent_color = "green" if self.agent_enabled else "red"

        text = Text()
        text.append("-" * 45 + "\n")
        text.append(f"Agent: {agent_status}\n", style=agent_color)
        text.append("-" * 45 + "\n")
        text.append("Paused (press P to resume)\n", style="yellow")
        text.append("-" * 45 + "\n")
        text.append("Controls: Arrows Move | A Agent | P Pause | R Reset | Q Quit\n")
        text.append("-" * 45 + "\n")
        text.append(f"Last Episode Reward: {self.last_reward:.2f}\n")
        text.append("-" * 45)

        return text

    def _process_events(self):
        """Process pygame events for toggle keys and window events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.state = AppState.EXITING

            elif event.type == pygame.KEYDOWN:
                # Toggle keys with debouncing
                if event.key == pygame.K_a:
                    if not self.key_just_pressed[pygame.K_a] and self.model is not None:
                        self.agent_enabled = not self.agent_enabled
                        if not self.paused:
                            self.live.update(self.show_running_status())
                        else:
                            self.live.update(self.show_paused_status())
                    self.key_just_pressed[pygame.K_a] = True

                elif event.key == pygame.K_p:
                    if not self.key_just_pressed[pygame.K_p]:
                        self.paused = not self.paused
                        if self.paused:
                            self.live.update(self.show_paused_status())
                        else:
                            self.live.update(self.show_running_status())
                    self.key_just_pressed[pygame.K_p] = True

                elif event.key == pygame.K_r:
                    if not self.key_just_pressed[pygame.K_r]:
                        self.last_reward = self.episode_reward
                        self.obs, _ = self.env.reset()
                        self.episode_reward = 0.0
                        self.paused = False
                        self.live.update(self.show_running_status())
                    self.key_just_pressed[pygame.K_r] = True

                elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                    if not self.key_just_pressed[pygame.K_q]:
                        self.state = AppState.EXITING
                    self.key_just_pressed[pygame.K_q] = True

            elif event.type == pygame.KEYUP:
                # Reset debounce state when key is released
                if event.key in self.key_just_pressed:
                    self.key_just_pressed[event.key] = False

    def _get_human_action(self):
        """Get human action from keyboard state (supports holding keys)."""
        keys = pygame.key.get_pressed()

        # Priority: Up > Left > Right
        if keys[pygame.K_UP]:
            return MAIN_ENGINE
        elif keys[pygame.K_LEFT]:
            return LEFT_ENGINE
        elif keys[pygame.K_RIGHT]:
            return RIGHT_ENGINE

        return None

    def _get_agent_action(self):
        """Get action from DQN agent."""
        if self.model is None or not self.agent_enabled:
            return None

        try:
            action, _ = self.model.predict(self.obs, deterministic=True)
            return int(action)
        except:
            return None

    def run_game_loop(self):
        """Main game loop."""
        # Initialize pygame for game input
        pygame.init()
        self.clock = pygame.time.Clock()

        try:
            self.env = gym.make("LunarLander-v3", render_mode="rgb_array")
        except Exception as e:
            self.console.print(f"[red]Failed to create environment: {e}[/red]")
            pygame.quit()
            sys.exit(1)

        self.obs, _ = self.env.reset()
        self.episode_reward = 0.0
        self.paused = False

        # Get first frame to determine dimensions
        frame = self.env.render()
        orig_height, orig_width = frame.shape[:2]

        # Create scaled display window
        scaled_width = orig_width * self.window_scale
        scaled_height = orig_height * self.window_scale
        self.scaled_display = pygame.display.set_mode((scaled_width, scaled_height))
        pygame.display.set_caption("Lunar Lander RL Controller")

        # Get the target FPS from environment metadata
        self.target_fps = self.env.metadata.get("render_fps", 50)

        self.live.update(self.show_running_status())

        while self.state == AppState.RUNNING:
            # Process pygame events (window close, toggle keys)
            self._process_events()

            if not self.paused:
                # Get human action from key state
                human_action = self._get_human_action()

                # Determine final action (human overrides agent)
                if human_action is not None:
                    action = human_action
                else:
                    agent_action = self._get_agent_action()
                    action = agent_action if agent_action is not None else NOOP

                # Step environment
                self.obs, reward, terminated, truncated, _ = self.env.step(action)
                self.episode_reward += reward

                # Handle episode end
                if terminated or truncated:
                    self.last_reward = self.episode_reward
                    self.obs, _ = self.env.reset()
                    self.episode_reward = 0.0
                    self.live.update(self.show_running_status())

            # Render and frame pacing
            # Get frame as numpy array from environment
            frame = self.env.render()

            # Convert numpy array (HxWx3) to pygame surface
            # Note: numpy array is (height, width, channels), pygame surface needs (width, height)
            # We need to swap axes and transpose
            surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))

            # Scale surface using nearest-neighbor interpolation
            scaled_surface = pygame.transform.scale(
                surface,
                self.scaled_display.get_size()
            )

            # Display the scaled frame
            self.scaled_display.blit(scaled_surface, (0, 0))
            pygame.display.flip()

            # Limit frame rate to match environment's target FPS
            self.clock.tick(self.target_fps)

    def _cleanup(self):
        """Clean up all resources."""
        if self.env is not None:
            try:
                self.env.close()
            except:
                pass
            self.env = None

        # Quit pygame if initialized
        if pygame.get_init():
            pygame.quit()
            self.clock = None
            self.scaled_display = None

    def run(self):
        """Main application loop."""
        self.console.clear()
        self.console.show_cursor(False)

        self.live = Live(
            self.show_welcome_screen(),
            console=self.console,
            refresh_per_second=30,
            screen=True
        )

        with self.live:
            while True:
                if self.state == AppState.WELCOME:
                    self.live.update(self.show_welcome_screen())

                    # Wait for key press (Enter to start, Q to quit)
                    try:
                        key = readchar.readkey()
                        if key.lower() == 'q':
                            break
                        elif key in ('\r', '\n', readchar.key.ENTER):
                            self.state = AppState.RUNNING
                    except (KeyboardInterrupt, EOFError):
                        break

                elif self.state == AppState.RUNNING:
                    self.run_game_loop()

                elif self.state == AppState.EXITING:
                    self._cleanup()
                    self.state = AppState.WELCOME

        self._cleanup()
        self.console.show_cursor(True)


def main():
    """Entry point."""
    app = LunarLanderApp()
    app.run()


if __name__ == "__main__":
    main()
