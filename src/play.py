# src/play.py

import pygame

from .env import LaneChangeEnv
from .render import draw
from .config import WIDTH, HEIGHT, FPS



def action_name(a: int) -> str:
    return {0: "KEEP", 1: "LEFT", 2: "RIGHT"}.get(a, str(a))


def run_play(seed: int = 0):
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lane Change (PLAY - Human Control)")
    clock = pygame.time.Clock()

    env = LaneChangeEnv(seed=seed)

    episode = 1
    steps = 0
    best_steps = 0

    score = 0
    best_score = 0
    last_reward = 0

    game_over = False

    # helper fonts for overlay
    big = pygame.font.Font(None, 72)
    mid = pygame.font.Font(None, 38)
    small = pygame.font.Font(None, 28)

    def start_new_episode():
        nonlocal steps, score, last_reward, game_over,frame_count
        env.reset()
        frame_count = 0
        steps = 0
        score = 0
        last_reward = 0
        game_over = False

    start_new_episode()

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

                if game_over:
                    if event.key == pygame.K_SPACE:
                        # 重新开始本模式
                        start_new_episode()
                        episode += 1

                    elif event.key == pygame.K_m:
                        # 返回主菜单
                        pygame.quit()
                        from .menu import run_menu
                        run_menu()
                        return
                    continue

                # In-game controls
                if event.key == pygame.K_r:
                    start_new_episode()
                    episode += 1
                elif event.key == pygame.K_LEFT:
                    pending_action = 1
                elif event.key == pygame.K_RIGHT:
                    pending_action = 2

        if not game_over:
            next_state, reward, done = env.step(pending_action)
            last_reward = reward
            steps += 1

            # 每帧计数
            frame_count += 1

            # 每秒 +1 分（FPS = 60）
            if frame_count % 60 == 0:
                score += 1

            # 通过障碍奖励 +2
            if reward >= 3:   # 表示成功躲过障碍
                score += 2

            if done:
                game_over = True
                best_steps = max(best_steps, steps)
                best_score = max(best_score, score)

        # draw base game
        info = {
            "mode": "PLAY (Human)",
            "episode": episode,
            "step": steps,
            "epsilon": 0.0,
            "state": env.get_state(),
            "action_name": action_name(pending_action),
            "reward": last_reward,   # show last step reward (may jump)
            "best": best_steps,
            "q_path": "(none)",
            # extra fields for HUD (optional)
            "score": score,
            "best_score": best_score,
        }
        draw(screen, env, info)

        # overlay game over
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            screen.blit(overlay, (0, 0))

            t1 = big.render("GAME OVER", True, (255, 255, 255))
            screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 200))

            t2 = mid.render(f"Score: {score}", True, (255, 255, 255))
            seconds = steps / FPS
            t3 = mid.render(f"Survival Time: {seconds:.1f}s", True, (255, 255, 255))            
            
            screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 320))
            screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, 365))

            t5 = small.render("SPACE: Play again   M: Menu   ESC: Quit", True, (230, 230, 230))            
            screen.blit(t5, (WIDTH // 2 - t5.get_width() // 2, 500))

        pygame.display.flip()
        clock.tick(FPS)