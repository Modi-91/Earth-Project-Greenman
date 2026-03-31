import pygame
import random
pygame.init()
screen = pygame.display.set_mode((800, 600)) ###now we open the window###
pygame.display.set_caption('Welcome to our beach game')
clock = pygame.time.Clock()

running = True ###loop to keep the window open###
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((135,200,240))###add color###
    pygame.draw.rect(screen, (140, 140, 140), (0, 150, 800, 500))###create layers###
    pygame.draw.rect(screen, (210, 180, 140), (0, 250, 800, 500))
    pygame.draw.rect(screen, (0, 10, 250), (0, 500, 800, 500))
    pygame.display.flip()