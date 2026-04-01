import pygame
import math
def background(screen):
    screen.fill((135, 200, 240))  ###add color###
    pygame.draw.rect(screen, (140, 140, 140), (0, 150, 800, 500))  ###create layers###
    pygame.draw.rect(screen, (210, 180, 140), (0, 250, 800, 500))
    time = pygame.time.get_ticks() / 1000
    amplitude = time * 1.5  ###make the length of the waves change###
    sea_y = min(500 + math.sin(time) * amplitude, 500)
    pygame.draw.rect(screen, (0, 10, 250), (0, sea_y, 800, 410))
    return sea_y

def player_movements(x,y,screen,sea_y):
    pygame.draw.rect(screen,(20,200,50),(x,y,20,20))
    if pygame.key.get_pressed()[pygame.K_LEFT] and x>0:
        x-=0.1
    if pygame.key.get_pressed()[pygame.K_RIGHT] and x<800:
        x+=0.1
    if pygame.key.get_pressed()[pygame.K_UP] and y>250:
        y-=0.1
    if pygame.key.get_pressed()[pygame.K_DOWN] and y<sea_y:
        y+=0.1
    return x,y
