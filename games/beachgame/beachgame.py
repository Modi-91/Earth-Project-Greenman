import pygame
import random
import math  
from beachgame_functions import (
    background, player_movements, draw_thrower,
    create_trash, update_trash, draw_trash,
    draw_hud, draw_end_screen,
    add_collect_particles, update_draw_particles,
    TRASH_COLORS, GROUND_Y,
    GBC_BLACK, GBC_SAND, GBC_WAVE
)

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Sauvons la plage !")
clock  = pygame.time.Clock()

font_big   = pygame.font.SysFont("Arial", 26, bold=True)
font_small = pygame.font.SysFont("Arial", 20)

SAND_TOP_Y = GROUND_Y + 30   # y minimum where a trash can land
TOTAL_TRASH = 10

def reset_game():
    return {
        'player_x': 400.0,
        'player_y': 380.0,
        'player_dir': 'south',
        'player_frame': 0.0,
        'player_moving': False,
        'trash_list':  [],
        'speed_list':  [],
        'trail_list':  [],
        'color_list':  [],
        'trash_sent':  0,
        'score':       0,
        'last_spawn':  0,
        'game_over':   False,
    }

state = reset_game()
thrower_x, thrower_y = 50, 195


running = True
while running:
    clock.tick(60)
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and state['game_over']:
                state = reset_game()
            if event.key == pygame.K_m and state['game_over']:
                running = False
        if event.type == pygame.MOUSEBUTTONDOWN and state['game_over']:
            if pygame.Rect(310, 345, 180, 36).collidepoint(event.pos):
                state = reset_game()
            elif pygame.Rect(310, 395, 180, 36).collidepoint(event.pos):
                running = False

    # ---- Background ----
    sea_y = background(screen)

    if not state['game_over']:

        # ---- Spawn trash ----
        if (current_time - state['last_spawn'] > 2800
                and state['trash_sent'] < TOTAL_TRASH):

            # Random target ANYWHERE on the sand (not just at the water's edge)
            target_x = random.randint(40, 760)
            target_y = random.randint(SAND_TOP_Y + 10, sea_y - 20)

            # Throws from the polluter with a parabolic trajectory
            sx = thrower_x + 44   # end of the arm
            sy = thrower_y + 22
            dist_x = target_x - sx
            dist_y = target_y - sy

            # Initial speed calculated to reach the target
            # We fix a number of steps (frames) and deduce vx, vy
            steps = max(30, int(abs(dist_x) / 4 + abs(dist_y) / 4))
            vx = dist_x / steps
            # vy0 such that y_final = vy0*steps + 0.5*g*steps*(steps-1)/steps
            g = 0.45
            vy = (dist_y - 0.5 * g * steps) / steps

            state['trash_list'].append(create_trash(sx, sy))
            state['speed_list'].append([vx, vy])
            state['trail_list'].append([])
            state['color_list'].append(random.choice(TRASH_COLORS))
            state['last_spawn'] = current_time
            state['trash_sent'] += 1

        # ---- Update and draw trash ----
        update_trash(state['trash_list'], state['speed_list'],
                     state['trail_list'], sea_y)
        draw_trash(screen, state['trash_list'],
                   state['trail_list'], state['color_list'])

        # ---- Polluter ----
        draw_thrower(screen, thrower_x, thrower_y)

        # ---- Player ----
        state['player_x'], state['player_y'] = player_movements(
            state['player_x'], state['player_y'], screen, sea_y, state)

        # ---- Collection ----
        player_rect = pygame.Rect(
            int(state['player_x']) - 14,
            int(state['player_y']) - 14,
            42, 52)

        for i in range(len(state['trash_list']) - 1, -1, -1):
            if player_rect.colliderect(state['trash_list'][i]):
                cx_ = state['trash_list'][i].centerx
                cy_ = state['trash_list'][i].centery
                state['trash_list'].pop(i)
                state['speed_list'].pop(i)
                state['trail_list'].pop(i)
                state['color_list'].pop(i)
                state['score'] += 1
                add_collect_particles(cx_, cy_)

        update_draw_particles(screen)

        # ---- HUD ----
        draw_hud(screen, state['score'], state['trash_sent'], font_big, font_small)

        # ---- Controls (bottom) ----
        hint = font_small.render("Arrows : move  Pick up the trash!", True, GBC_BLACK)
        screen.blit(hint, (800 // 2 - hint.get_width() // 2, 578))

        # ---- Game over ----
        if state['trash_sent'] >= TOTAL_TRASH and len(state['trash_list']) == 0:
            state['game_over'] = True

    else:
        draw_hud(screen, state['score'], state['trash_sent'], font_big, font_small)
        draw_end_screen(screen, state['score'], font_big, font_small)

    pygame.display.flip()
pygame.quit()
import sys
sys.exit(42 if state['score'] >= 5 else 0)
