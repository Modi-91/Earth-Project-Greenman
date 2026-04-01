import pygame
import random
import math
from beachgame_functions import*

pygame.init()
screen = pygame.display.set_mode((800, 600)) ###now we open the window###
pygame.display.set_caption('Welcome to our beach game')
clock = pygame.time.Clock()
player_x=400
player_y=300
running = True ###loop to keep the window open###
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    sea_y=background(screen)
    player_x,player_y=player_movements(player_x,player_y,screen,sea_y)
    pygame.display.flip()