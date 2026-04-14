"""
main.py — Point d'entrée principal du projet Earth Greenman
Lance la carte monde (menu des niveaux) ou quitte.
"""

import pygame
import sys
import os
from codecarbon import EmissionsTracker

HERE = os.path.dirname(os.path.abspath(__file__))


def splash_screen(screen, clock):
    """Écran de démarrage avec titre et instructions."""
    font_title = pygame.font.SysFont("arial", 64, bold=True)
    font_sub   = pygame.font.SysFont("arial", 28)
    font_sm    = pygame.font.SysFont("arial", 20)

    WIN_W, WIN_H = screen.get_size()
    tick = 0

    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                return   # N'importe quelle touche → lancer la carte
            if ev.type == pygame.MOUSEBUTTONDOWN:
                return

        tick += 1

        # Fond
        screen.fill((10, 10, 30))

        # Étoiles animées
        import math, random as _r
        _r.seed(99)
        for _ in range(200):
            sx = _r.randint(0, WIN_W)
            sy = _r.randint(0, WIN_H//2)
            b  = int(100 + 155 * abs(math.sin(_r.random()*10 + tick*0.02)))
            pygame.draw.circle(screen, (b, b, b), (sx, sy), 1)

        # Planète Terre dessinée simplement
        cx2, cy2 = WIN_W // 2, WIN_H // 2 + 30
        pygame.draw.circle(screen, (30, 80, 180),  (cx2, cy2), 130)
        pygame.draw.circle(screen, (50, 160, 70),  (cx2 - 30, cy2 - 20), 55)
        pygame.draw.circle(screen, (50, 160, 70),  (cx2 + 40, cy2 + 10), 45)
        pygame.draw.circle(screen, (50, 160, 70),  (cx2 - 10, cy2 + 45), 38)
        pygame.draw.circle(screen, (200, 230, 255), (cx2, cy2 - 100), 30)
        pygame.draw.circle(screen, (200, 230, 255), (cx2 + 80, cy2 + 80), 22)
        pygame.draw.circle(screen, (30, 80, 180),  (cx2, cy2), 130, 3)

        # Rotation légère du halo
        pulse = 0.6 + 0.4 * math.sin(tick * 0.05)
        halo = pygame.Surface((290, 290), pygame.SRCALPHA)
        pygame.draw.circle(halo, (100, 160, 255, int(40 * pulse)), (145, 145), 145)
        screen.blit(halo, (cx2 - 145, cy2 - 145))

        # Titre
        t1 = font_title.render("EARTH", True, (255, 215, 0))
        t2 = font_sub.render("Sauve notre planète !", True, (180, 220, 255))
        screen.blit(t1, t1.get_rect(center=(WIN_W//2, WIN_H//2 - 155)))
        screen.blit(t2, t2.get_rect(center=(WIN_W//2, WIN_H//2 - 105)))

        # Instructions
        blink = int(tick * 0.04) % 2 == 0
        if blink:
            t3 = font_sm.render("Appuie sur une touche pour commencer", True, (220, 220, 220))
            screen.blit(t3, t3.get_rect(center=(WIN_W//2, WIN_H - 60)))

        t4 = font_sm.render("[ECHAP] pour quitter", True, (120, 120, 120))
        screen.blit(t4, t4.get_rect(center=(WIN_W//2, WIN_H - 30)))

        pygame.display.flip()
        clock.tick(60)


def main():
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Earth — Greenman Project")
    clock  = pygame.time.Clock()

    # Splash
    splash_screen(screen, clock)

    # Lancer la carte monde
    # On importe ici pour éviter les imports circulaires
    sys.path.insert(0, HERE)
    from world_map import run_world_map
    run_world_map()


if __name__ == "__main__":
    tracker = EmissionsTracker()
    tracker.start()
    main()
    tracker.stop()