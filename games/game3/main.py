import pygame
import math
import pygame
import sys

from settings import WIDTH, HEIGHT, SKY, GRASS, ORANGE, YELLOW, BLUE, BROWN, GRAY, BALL_X, BALL_Y, BALL_RADIUS

pygame.init()

# créer la fenêtre
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Eco Basket")

# horloge
clock = pygame.time.Clock()

while True:
    # fermer la fenêtre
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # fond
    screen.fill(SKY)

    # sol
    pygame.draw.rect(screen, GRASS, (0, 560, WIDTH, 90))

    # balle
    pygame.draw.circle(screen, ORANGE, (BALL_X, BALL_Y), BALL_RADIUS)

    # poubelles
    pygame.draw.rect(screen, YELLOW, (600, 420, 80, 120))
    pygame.draw.rect(screen, BLUE, (700, 420, 80, 120))
    pygame.draw.rect(screen, BROWN, (800, 420, 80, 120))
    pygame.draw.rect(screen, GRAY, (900, 420, 80, 120))

    pygame.display.flip()
    clock.tick(60)