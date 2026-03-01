import os
import pygame

from .config import WIDTH, HEIGHT, FPS, DEFAULT_Q_PATH
from .play import run_play
from .demo import run_demo


def run_menu(q_path: str = DEFAULT_Q_PATH, seed: int = 0):
    pygame.init()
    pygame.font.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Lane Change - Menu")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 60)
    font = pygame.font.Font(None, 32)
    small = pygame.font.Font(None, 26)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
                if event.key == pygame.K_1:
                    pygame.quit()  # close menu window before opening next
                    run_play(seed=seed)
                    return
                if event.key == pygame.K_2:
                    pygame.quit()
                    run_demo(q_path=q_path, seed=seed)
                    return

        screen.fill((15, 15, 15))

        title = title_font.render("Lane Change", True, (240, 240, 240))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 140))

        lines = [
            "1 - Human Play",
            "2 - AI Demo",
            "",
            "ESC - Quit",
        ]

        y = 260
        for i, t in enumerate(lines):
            f = font if i < 2 else small
            surf = f.render(t, True, (220, 220, 220))
            screen.blit(surf, (WIDTH // 2 - surf.get_width() // 2, y))
            y += 40 if i < 2 else 32

        pygame.display.flip()
        clock.tick(FPS)