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
    if pygame.key.get_pressed()[pygame.K_RIGHT] and x<780:
        x+=0.1
    if pygame.key.get_pressed()[pygame.K_UP] and y>250:
        y-=0.1
    if pygame.key.get_pressed()[pygame.K_DOWN] and y<sea_y:
        y+=0.1
    return x,y

def draw_thrower(screen, x, y):
    pygame.draw.rect(screen, (180, 50, 50), (x, y, 30, 40))
    pygame.draw.circle(screen, (255, 220, 180), (x + 15, y - 10), 10)

def create_trash(x, y):
    rect = pygame.Rect(x, y, 20, 20)
    return rect

def update_trash(trash_list, speed_list, trail_list, sea_y):
    for i in range(min(len(trash_list), len(speed_list), len(trail_list))):
        trash = trash_list[i]
        speed = speed_list[i]
        trail = trail_list[i]

        if speed[0] != 0 or speed[1] != 0:

            trail.append((trash.x + 10, trash.y + 10))
            if len(trail) > 30:
                trail.pop(0)

            trash.x += int(speed[0])
            trash.y += int(speed[1])

            # gravité adaptée → chute en ~1 seconde
            speed[1] += 0.5

            if trash.x < 0:
                trash.x = 0
            if trash.x > 780:
                trash.x = 780

            if trash.y > sea_y - trash.height:
                trash.y = sea_y - trash.height
                speed[0] = 0
                speed[1] = 0

def draw_trash(screen, trash_list, trail_list):
    for i in range(len(trash_list)):
        trail = trail_list[i]
        if len(trail) > 1:
            pygame.draw.lines(screen, (80, 80, 80), False, trail, 2)

        trash = trash_list[i]
        pygame.draw.rect(screen, (255, 255, 255), trash)
        pygame.draw.line(screen, (0, 0, 0), (trash.x, trash.y), (trash.x + 20, trash.y + 20), 2)
        pygame.draw.line(screen, (0, 0, 0), (trash.x + 20, trash.y), (trash.x, trash.y + 20), 2)

def collect_trash(player_rect, trash_list):
    collected = 0
    for trash in trash_list[:]:
        if player_rect.colliderect(trash):
            trash_list.remove(trash)
            collected += 1
    return collected
