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
trash_list = []
speed_list = []
trail_list = []
running = True ###loop to keep the window open###
thrower_x = 380
thrower_y = 190
spawn_timer = 0
trash_sent = 0
score = 0
font = pygame.font.SysFont(None, 36)
while running:
    spawn_timer += 1
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    sea_y=background(screen)
    player_x,player_y=player_movements(player_x,player_y,screen,sea_y)
    draw_thrower(screen, thrower_x, thrower_y)
    if spawn_timer > 180 and trash_sent < 10:
        trash_list.append(create_trash(thrower_x + 20, thrower_y + 20))
        speed_list.append([random.randint(-2, 2), -3])
        spawn_timer = 0
        trash_sent += 1

    update_trash(trash_list, speed_list, trail_list, sea_y)
    draw_trash(screen, trash_list, trail_list)
    player_rect = pygame.Rect(player_x, player_y, 20, 20)

    for i in range(len(trash_list) - 1, -1, -1):
        if player_rect.colliderect(trash_list[i]):
            trash_list.pop(i)
            speed_list.pop(i)
            trail_list.pop(i)
            score += 1

    score_text = font.render("Score : " + str(score), True, (0, 0, 0))
    sent_text = font.render("Trash sent : " + str(trash_sent) + "/10", True, (0, 0, 0))
    remain_text = font.render("Remaining : " + str(len(trash_list)), True, (0, 0, 0))

    screen.blit(score_text, (10, 10))
    screen.blit(sent_text, (10, 40))
    screen.blit(remain_text, (10, 70))

    pygame.display.flip()

