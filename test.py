# play_lander.py
# Requires: pip install "gymnasium[box2d]" pygame
# Run: python play_lander.py

import gymnasium as gym
import pygame

def main():
    env = gym.make("LunarLander-v3", render_mode="human")
    obs, info = env.reset()

    pygame.init()
    clock = pygame.time.Clock()

    paused = False
    running = True

    while running:
        # Handle window + key events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_r:
                    obs, info = env.reset()

        if not paused:
            # Priority: Up > Left > Right; else do nothing
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP]:
                action = 2   # main engine
            elif keys[pygame.K_LEFT]:
                action = 1   # left engine
            elif keys[pygame.K_RIGHT]:
                action = 3   # right engine
            else:
                action = 0   # no op

            obs, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                obs, info = env.reset()

        # Keep window responsive; Gymnasium handles drawing in human mode
        env.render()
        clock.tick(120)  # soft cap; remove to run as fast as possible

    env.close()
    pygame.quit()

if __name__ == "__main__":
    main()
