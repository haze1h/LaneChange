# src/demo.py

import os
import pygame
import random

from .agent import QAgent, state_to_key
from .env import LaneChangeEnv
from .render import draw, action_name
from .config import WIDTH, HEIGHT, FPS


def run_demo(q_path: str, seed: int):
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lane Change Q-Learning (DEMO)")
    clock = pygame.time.Clock()

    env = LaneChangeEnv(seed=seed)
    agent = QAgent()

    if os.path.exists(q_path):
        agent.load(q_path)
        print(f"[LOAD] Q-table loaded from {q_path}")
    else:
        print(f"[WARN] No Q-table found at {q_path}. Using untrained agent.")

    best_steps = 0
    episode = 1
    steps = 0

    score = 0
    best_score = 0
    frame_count = 0
    last_reward = 0
    game_over = False

    human_control = False
    pending_action = 0

    while True:
        pending_action = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                if event.key == pygame.K_r:
                    env.reset()
                    episode += 1
                    steps = 0
                if event.key == pygame.K_h:
                    human_control = not human_control
                if event.key == pygame.K_LEFT:
                    pending_action = 1
                if event.key == pygame.K_RIGHT:
                    pending_action = 2

        s_key = state_to_key(env.get_state())
        # greedy in demo
        if human_control:
            a = pending_action  # 0/1/2
        else:
            a = agent.best_action(s_key)   

        next_state, reward, done = env.step(a)
        last_reward = reward
        steps += 1

        # 每秒 +1 分
        frame_count += 1
        if frame_count % 60 == 0:
            score += 1

        # 成功躲避障碍 +2
        if reward >= 3:
            score += 2

        if done:
            best_steps = max(best_steps, steps)
            best_score = max(best_score, score)

            env.reset()
            episode += 1
            steps = 0
            score = 0
            frame_count = 0

        controller = "HUMAN" if human_control else "AI"
        info = {
            "mode": f"DEMO ({controller})",
            "episode": episode,
            "step": steps,
            "epsilon": 0.0,
            "state": env.get_state(),
            "action_name": action_name(a),
            "reward": reward,
            "best": best_steps,
            "q_path": q_path,
            "score": score,
            "best_score": best_score,
        }
        draw(screen, env, info)
        pygame.display.flip()
        clock.tick(FPS)