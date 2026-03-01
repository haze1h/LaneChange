# src/train.py

import random
import pygame
import csv

from .agent import QAgent, state_to_key
from .env import LaneChangeEnv
from .render import draw, action_name
from .config import WIDTH, HEIGHT, FPS


survival_history = []

def run_train(
    episodes: int,
    epsilon_start: float,
    epsilon_min: float,
    epsilon_decay: float,
    save_every: int,
    q_path: str,
    seed: int,
):
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lane Change Q-Learning (TRAIN)")
    clock = pygame.time.Clock()

    env = LaneChangeEnv(seed=seed)
    agent = QAgent()
    rng = random.Random(seed)

    epsilon = epsilon_start
    best_steps = 0

    for ep in range(1, episodes + 1):
        state = env.reset()
        s_key = state_to_key(state)
        done = False
        steps = 0

        while not done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

            a = agent.choose_action(s_key, epsilon, rng)
            next_state, reward, done = env.step(a)
            next_key = state_to_key(next_state)
            agent.update(s_key, a, reward, next_key)

            s_key = next_key
            steps += 1

            if done:
                best_steps = max(best_steps, steps)
                survival_history.append(steps)

            info = {
                "mode": "TRAIN",
                "episode": ep,
                "step": steps,
                "epsilon": epsilon,
                "state": next_state,
                "action_name": action_name(a),
                "reward": reward,
                "best": best_steps,
                "q_path": q_path,
            }
            draw(screen, env, info)
            pygame.display.flip()
            clock.tick(FPS)

        epsilon = max(epsilon_min, epsilon * epsilon_decay)

        if ep % save_every == 0:
            agent.save(q_path)
            print(f"[SAVE] ep={ep} best_steps={best_steps} epsilon={epsilon:.3f} -> {q_path}")

    agent.save(q_path)
    print(f"[DONE] Training finished. Saved to {q_path}")
    
    with open("training_history.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["episode", "survival_steps"])
        for i, s in enumerate(survival_history, 1):
            writer.writerow([i, s])

    print("[INFO] training_history.csv saved")
    pygame.quit()