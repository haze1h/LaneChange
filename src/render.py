# src/render.py

import pygame

from .config import WIDTH, HEIGHT, LANES, LANE_WIDTH, CAR_W, CAR_H, OB_W, OB_H


def action_name(a: int) -> str:
    return {0: "KEEP", 1: "LEFT", 2: "RIGHT"}.get(a, str(a))


def draw(screen: pygame.Surface, env, info: dict):
    screen.fill((20, 20, 20))

    # lane lines
    for i in range(1, LANES):
        x = i * LANE_WIDTH
        pygame.draw.line(screen, (80, 80, 80), (x, 0), (x, HEIGHT), 3)

    # car
    car = env.car_rect()
    pygame.draw.rect(screen, (0, 180, 255), car, border_radius=8)

    # obstacles
    for ob in env.obstacles:
        r = env.ob_rect(ob)
        pygame.draw.rect(screen, (255, 120, 0), r, border_radius=8)

    # HUD (use default font, avoid SysFont crash)
    font = pygame.font.Font(None, 22)

    mode = info.get("mode", "")
    score = info.get("score", 0)
    best_score = info.get("best_score", 0)
    reward = info.get("reward", 0)

    if "TRAIN" in mode:
        # 训练时：保留全部信息
        lines = [
            f"mode: {mode}",
            f"episode: {info.get('episode',0)}",
            f"step_in_ep: {info.get('step',0)}",
            f"epsilon: {info.get('epsilon',0):.3f}",
            f"state: {info.get('state')}",
            f"action: {info.get('action_name','')}",
            f"reward: {reward}",
            f"alive_steps(best): {info.get('best',0)}",
            f"Q path: {info.get('q_path','')}",
            "Keys: ESC=quit",
        ]
    else:
        # PLAY / DEMO：只保留 mode, reward, score
        lines = [
            f"mode: {mode}",
            f"reward: {reward}",
            f"score: {score}",
            "Keys: ESC=quit",
        ]

    y = 10
    for line in lines:
        surf = font.render(line, True, (230, 230, 230))
        screen.blit(surf, (10, y))
        y += 24