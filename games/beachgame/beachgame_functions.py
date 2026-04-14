import pygame
import math
import random


GBC_SKY      = (104, 176, 248)
GBC_SKY2     = ( 56, 120, 200)
GBC_CLOUD    = (248, 248, 248)
GBC_CLOUD_SH = (184, 200, 232)
GBC_SUN      = (248, 224,  48)
GBC_SUN_OUT  = (248, 168,  16)

GBC_WALL     = (248, 208, 136)
GBC_WALL2    = (216, 160,  88)
GBC_ROOF     = (208,  72,  72)
GBC_ROOF2    = (160,  40,  40)
GBC_WIN      = (136, 200, 248)
GBC_WIN_FR   = ( 56,  88, 136)
GBC_DOOR     = (136,  88,  48)
GBC_DOOR_FR  = ( 56,  40,  16)
GBC_CHIMNEY  = ( 88,  72,  56)
GBC_SMOKE    = (192, 184, 176)

GBC_ROAD     = (104, 104, 104)
GBC_ROAD_L   = (232, 216,  72)

GBC_SAND     = (248, 216, 112)
GBC_SAND2    = (216, 176,  64)
GBC_SAND3    = (232, 196,  80)

GBC_SEA      = ( 48, 112, 232)
GBC_SEA2     = ( 24,  72, 176)
GBC_WAVE     = (136, 200, 248)
GBC_FOAM     = (248, 248, 248)

GBC_BLACK    = ( 16,  16,  24)
GBC_WHITE    = (248, 248, 248)

TRASH_COLORS = [
    ( 88, 176,  56),
    (200, 232, 248),
    (232, 184,  48),
    (216,  80,  48),
    (248, 248,  80),
]

GROUND_Y = 200

HOUSE_DEFS = [
    ( 20,  90, 80, GBC_WALL,  GBC_ROOF),
    (130,  70, 70, GBC_WALL2, GBC_ROOF),
    (218, 110, 90, GBC_WALL,  (184, 64, 64)),
    (348,  80, 75, GBC_WALL2, GBC_ROOF),
    (448,  95, 85, GBC_WALL,  GBC_ROOF),
    (562,  75, 70, GBC_WALL2, (160, 56, 56)),
    (654,  90, 80, GBC_WALL,  GBC_ROOF),
]


def draw_houses(screen):
    for (hx, hw, hh, wc, rc) in HOUSE_DEFS:
        hy = GROUND_Y - hh
        # mur
        pygame.draw.rect(screen, wc,      (hx, hy, hw, hh))
        pygame.draw.rect(screen, GBC_BLACK,(hx, hy, hw, hh), 2)
        # briques
        for row in range(6, hh - 4, 9):
            alt = GBC_WALL2 if wc == GBC_WALL else GBC_WALL
            pygame.draw.line(screen, alt, (hx + 2, hy + row), (hx + hw - 2, hy + row), 1)
        # toit
        peak = (hx + hw // 2, hy - hw // 2)
        pts  = [peak, (hx - 4, hy + 2), (hx + hw + 4, hy + 2)]
        pygame.draw.polygon(screen, rc,       pts)
        pygame.draw.polygon(screen, GBC_BLACK, pts, 2)
        dark = GBC_ROOF2 if rc == GBC_ROOF else (120, 32, 32)
        pygame.draw.polygon(screen, dark,
                            [peak, (hx - 4, hy + 2), (hx + hw // 2, hy + 2)])
        # cheminée
        cx_ = hx + hw * 3 // 4
        pygame.draw.rect(screen, GBC_CHIMNEY, (cx_, hy - hw // 2 + 4, 10, 20))
        pygame.draw.rect(screen, GBC_BLACK,   (cx_, hy - hw // 2 + 4, 10, 20), 2)
        # fenêtres
        for wi in range(2):
            wx = hx + 8 + wi * (hw // 2)
            wy = hy + 14
            pygame.draw.rect(screen, GBC_WIN,   (wx, wy, 18, 16))
            pygame.draw.rect(screen, GBC_WIN_FR,(wx, wy, 18, 16), 2)
            pygame.draw.line(screen, GBC_WIN_FR,(wx + 9, wy),(wx + 9, wy + 16), 1)
            pygame.draw.line(screen, GBC_WIN_FR,(wx, wy + 8),(wx + 18, wy + 8), 1)
        # porte
        px_ = hx + hw // 2 - 7
        pygame.draw.rect(screen, GBC_DOOR,   (px_, hy + hh - 26, 14, 26))
        pygame.draw.rect(screen, GBC_DOOR_FR,(px_, hy + hh - 26, 14, 26), 2)
        pygame.draw.circle(screen, GBC_SUN_OUT, (px_ + 11, hy + hh - 13), 2)

def draw_smoke(screen, time):
    for (hx, hw, hh, _, _) in HOUSE_DEFS:
        cx_ = hx + hw * 3 // 4 + 5
        base_y = GROUND_Y - hh - hw // 2 + 4
        for i in range(3):
            phase = (time * 0.6 + i * 1.2) % 3.0
            sy    = base_y - int(phase * 18)
            alpha = max(0, 200 - int(phase * 60))
            r     = 4 + int(phase * 3)
            surf  = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*GBC_SMOKE, alpha), (r, r), r)
            screen.blit(surf, (cx_ - r, sy - r))

def draw_road(screen):
    pygame.draw.rect(screen, GBC_ROAD, (0, GROUND_Y, 800, 30))
    pygame.draw.line(screen, GBC_BLACK,(0, GROUND_Y), (800, GROUND_Y), 2)
    pygame.draw.line(screen, GBC_BLACK,(0, GROUND_Y + 30), (800, GROUND_Y + 30), 2)
    for dx in range(0, 800, 32):
        pygame.draw.rect(screen, GBC_ROAD_L, (dx, GROUND_Y + 13, 16, 4))


def draw_sun(screen, time):
    cx, cy = 710, 55
    pygame.draw.circle(screen, GBC_SUN_OUT, (cx, cy), 22)
    pygame.draw.circle(screen, GBC_SUN,     (cx, cy), 18)
    pygame.draw.circle(screen, GBC_BLACK,   (cx, cy), 22, 2)
    for i in range(8):
        angle = math.radians(i * 45 + int(time * 15))
        x1 = cx + int(math.cos(angle) * 24)
        y1 = cy + int(math.sin(angle) * 24)
        x2 = cx + int(math.cos(angle) * 34)
        y2 = cy + int(math.sin(angle) * 34)
        pygame.draw.line(screen, GBC_SUN_OUT,(x1, y1),(x2, y2), 4)
        pygame.draw.line(screen, GBC_SUN,    (x1, y1),(x2, y2), 2)

# ============================================================
#  NUAGE
# ============================================================
def draw_cloud(screen, x, y):
    for ox, oy, r, col in [
        (0, 0, 14, GBC_CLOUD_SH),(20, -4, 18, GBC_CLOUD_SH),(44, 0, 14, GBC_CLOUD_SH),
        (0,-3, 14, GBC_CLOUD),   (20, -7, 18, GBC_CLOUD),   (44,-3, 14, GBC_CLOUD),
    ]:
        pygame.draw.circle(screen, col, (int(x + ox), int(y + oy)), r)
    pygame.draw.circle(screen, GBC_BLACK,(int(x),     int(y) - 3),  14, 1)
    pygame.draw.circle(screen, GBC_BLACK,(int(x + 20),int(y) - 7),  18, 1)
    pygame.draw.circle(screen, GBC_BLACK,(int(x + 44),int(y) - 3),  14, 1)


def background(screen):
    time = pygame.time.get_ticks() / 1000

    # Ciel (2 bandes)
    screen.fill(GBC_SKY)
    pygame.draw.rect(screen, GBC_SKY2, (0, 150, 800, 80))
    pygame.draw.line(screen, GBC_BLACK,(0, 150),(800, 150), 2)

    draw_sun(screen, time)
    draw_cloud(screen, int((120 + time * 18) % 900), 40)
    draw_cloud(screen, int((400 + time * 10) % 900), 70)
    draw_cloud(screen, int((640 + time * 14) % 900), 30)

    draw_houses(screen)
    draw_smoke(screen, time)
    draw_road(screen)

    # Sable (3 bandes nettes)
    SAND_Y = GROUND_Y + 30
    pygame.draw.rect(screen, GBC_SAND3, (0, SAND_Y,       800, 60))
    pygame.draw.rect(screen, GBC_SAND,  (0, SAND_Y + 60,  800, 180))
    pygame.draw.rect(screen, GBC_SAND2, (0, SAND_Y + 220, 800,  40))
    pygame.draw.line(screen, GBC_BLACK, (0, SAND_Y),       (800, SAND_Y),       2)
    pygame.draw.line(screen, GBC_BLACK, (0, SAND_Y + 60),  (800, SAND_Y + 60),  1)
    pygame.draw.line(screen, GBC_BLACK, (0, SAND_Y + 240), (800, SAND_Y + 240), 2)

    # Mer
    sea_y = int(SAND_Y + 240 + math.sin(time * 1.2) * 6)
    pygame.draw.rect(screen, GBC_SEA2, (0, sea_y, 800, 600))
    pygame.draw.rect(screen, GBC_SEA,  (0, sea_y, 800,  40))
    for row in range(3):
        wy = sea_y + row * 12
        for x in range(0, 800, 24):
            ox = int(math.sin(time * 1.8 + x / 40 + row) * 4)
            pygame.draw.rect(screen, GBC_WAVE,(x + ox, wy, 14, 4))
            pygame.draw.rect(screen, GBC_FOAM,(x + ox + 1, wy, 6, 2))
    pygame.draw.line(screen, GBC_BLACK,(0, sea_y),(800, sea_y), 2)

    return sea_y


import os
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR_ORIG = os.path.join(HERE, '..', 'Save the fish', 'assets', 'char')
HERO_SIZE = (48, 48)

def load_hero_sprites():
    sprites = {"east": [], "west": [], "north": [], "south": []}
    path = CHAR_ORIG
    frames = []
    if os.path.isdir(path):
        files = sorted(f for f in os.listdir(path) if f.startswith("walk_frame_") and f.endswith(".png"))
        for f in files:
            img = pygame.image.load(os.path.join(path, f)).convert_alpha()
            img = pygame.transform.scale(img, HERO_SIZE)
            frames.append(img)
            
    if not frames:
        for i in range(4):
            s2 = pygame.Surface(HERO_SIZE, pygame.SRCALPHA)
            c = (50+i*30, 180, 80)
            pygame.draw.rect(s2, c, (4, 8, 40, 36), border_radius=6)
            pygame.draw.circle(s2, (255, 220, 160), (24, 8), 10)
            frames.append(s2)
            
    sprites["east"] = frames
    sprites["west"] = [pygame.transform.flip(img, True, False) for img in frames]
    sprites["south"] = frames
    sprites["north"] = frames
    
    return sprites

_hero_sprites_cache = None

def player_movements(x, y, screen, sea_y, state):
    global _hero_sprites_cache
    if _hero_sprites_cache is None:
        _hero_sprites_cache = load_hero_sprites()
        
    SAND_TOP_Y = GROUND_Y + 30
    keys = pygame.key.get_pressed()
    
    dx = 0
    dy = 0
    
    if keys[pygame.K_LEFT]  and x > 14:          dx -= 3
    if keys[pygame.K_RIGHT] and x < 772:         dx += 3
    if keys[pygame.K_UP]    and y > SAND_TOP_Y:  dy -= 3
    if keys[pygame.K_DOWN]  and y < sea_y - 36:  dy += 3
    
    x += dx
    y += dy
    
    state["player_moving"] = (dx != 0 or dy != 0)
    if dx > 0: state["player_dir"] = "east"
    elif dx < 0: state["player_dir"] = "west"
    elif dy > 0: state["player_dir"] = "south"
    elif dy < 0: state["player_dir"] = "north"
    
    if state["player_moving"]:
        state["player_frame"] += 1.0 / 8.0
    else:
        state["player_frame"] = 0
        
    frames = _hero_sprites_cache.get(state["player_dir"], _hero_sprites_cache["east"])
    frame_idx = int(state["player_frame"]) % len(frames)
    spr = frames[frame_idx]
    
    w, h = spr.get_size()
    screen.blit(spr, (int(x) - w//2, int(y) - h//2))
    
    return x, y



def draw_thrower(screen, x, y):
    ix, iy = int(x), int(y)
    pygame.draw.rect(screen, (56, 56, 56),  (ix,      iy + 36, 10, 14))
    pygame.draw.rect(screen, (56, 56, 56),  (ix + 12, iy + 36, 10, 14))
    pygame.draw.rect(screen, GBC_BLACK,     (ix,      iy + 36, 10, 14), 1)
    pygame.draw.rect(screen, GBC_BLACK,     (ix + 12, iy + 36, 10, 14), 1)
    pygame.draw.rect(screen, GBC_BLACK, (ix - 2, iy + 48, 14, 4))
    pygame.draw.rect(screen, GBC_BLACK, (ix + 10, iy + 48, 14, 4))
    pygame.draw.rect(screen, (48, 48, 48), (ix, iy + 18, 32, 20))
    pygame.draw.rect(screen, GBC_BLACK,    (ix, iy + 18, 32, 20), 2)
    pygame.draw.rect(screen, (248, 192, 112),(ix + 30, iy + 20, 14, 6))
    pygame.draw.rect(screen, GBC_BLACK,      (ix + 30, iy + 20, 14, 6), 1)
    pygame.draw.rect(screen, (248, 192, 112),(ix + 4, iy,     24, 20))
    pygame.draw.rect(screen, GBC_BLACK,      (ix + 4, iy,     24, 20), 2)
    # chapeau
    pygame.draw.rect(screen, GBC_BLACK, (ix,     iy - 4,  32,  6))
    pygame.draw.rect(screen, GBC_BLACK, (ix + 6, iy - 20, 20, 18))
    # yeux
    pygame.draw.line(screen, GBC_BLACK,(ix +  8, iy + 4),(ix + 14, iy + 7), 2)
    pygame.draw.line(screen, GBC_BLACK,(ix + 18, iy + 7),(ix + 24, iy + 4), 2)
    pygame.draw.rect(screen, GBC_BLACK,(ix +  9, iy + 8,  5, 4))
    pygame.draw.rect(screen, GBC_BLACK,(ix + 18, iy + 8,  5, 4))
    # fumée
    t = pygame.time.get_ticks() / 1000
    for i in range(4):
        phase = (t * 0.8 + i * 0.7) % 3.5
        sx = ix + 50 + int(math.sin(phase * 1.5) * 5)
        sy = iy - int(phase * 16)
        r  = 4 + int(phase * 2)
        pygame.draw.rect(screen, GBC_SMOKE,(sx - r, sy - r, r * 2, r * 2))
        pygame.draw.rect(screen, GBC_BLACK,(sx - r, sy - r, r * 2, r * 2), 1)


def create_trash(x, y):
    return pygame.Rect(x, y, 16, 16)

def update_trash(trash_list, speed_list, trail_list, sea_y):
    for i in range(min(len(trash_list), len(speed_list), len(trail_list))):
        trash = trash_list[i]
        speed = speed_list[i]
        trail = trail_list[i]
        if speed[0] != 0 or speed[1] != 0:
            trail.append((trash.x + 8, trash.y + 8))
            if len(trail) > 16:
                trail.pop(0)
            trash.x = int(trash.x + speed[0])
            trash.y = int(trash.y + speed[1])
            speed[1] += 0.45
            trash.x = max(0, min(782, trash.x))
            if trash.y >= sea_y - 16:
                trash.y = sea_y - 16
                speed[0] = 0
                speed[1] = 0

def draw_trash(screen, trash_list, trail_list, color_list):
    for i in range(len(trash_list)):
        trail = trail_list[i]
        if len(trail) > 1:
            pygame.draw.lines(screen, (152, 136, 80), False, trail, 2)
        trash = trash_list[i]
        color = color_list[i] if i < len(color_list) else (200, 200, 200)
        x, y  = trash.x, trash.y
        # bouchon
        pygame.draw.rect(screen, (80, 80, 80),(x + 4, y - 4, 8, 5))
        pygame.draw.rect(screen, GBC_BLACK,   (x + 4, y - 4, 8, 5), 1)
        # corps
        pygame.draw.rect(screen, color,    (x, y, 16, 16))
        pygame.draw.rect(screen, GBC_BLACK,(x, y, 16, 16), 2)
        # col
        pygame.draw.rect(screen, color,    (x + 4, y, 8, 6))
        pygame.draw.rect(screen, GBC_BLACK,(x + 4, y, 8, 6), 1)
        # étiquette
        pygame.draw.rect(screen, GBC_WHITE,(x + 2, y + 7, 12, 7))
        pygame.draw.rect(screen, GBC_BLACK,(x + 2, y + 7, 12, 7), 1)
        pygame.draw.line(screen, color,    (x + 3, y + 10),(x + 13, y + 10), 1)


particles = []

def add_collect_particles(x, y):
    for _ in range(10):
        angle = random.uniform(0, 2 * math.pi)
        spd   = random.uniform(2, 5)
        color = random.choice([(80, 240, 80),(248, 232, 48),(80, 192, 248),(248, 80, 80)])
        particles.append({
            'x': float(x), 'y': float(y),
            'vx': math.cos(angle) * spd,
            'vy': math.sin(angle) * spd,
            'life': 22, 'color': color, 'size': random.choice([4, 6, 8])
        })

def update_draw_particles(screen):
    for p in particles[:]:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.2
        p['life'] -= 1
        if p['life'] <= 0:
            particles.remove(p)
            continue
        s = p['size']
        pygame.draw.rect(screen, p['color'],(int(p['x']) - s // 2, int(p['y']) - s // 2, s, s))
        pygame.draw.rect(screen, GBC_BLACK, (int(p['x']) - s // 2, int(p['y']) - s // 2, s, s), 1)


def draw_hud(screen, score, trash_sent, font_big, font_small):
    pygame.draw.rect(screen, GBC_BLACK,(4,  4, 196, 72))
    pygame.draw.rect(screen, GBC_SAND, (6,  6, 192, 68))
    pygame.draw.rect(screen, GBC_BLACK,(6,  6, 192, 68), 2)
    screen.blit(font_big.render(f"Score : {score}", True, GBC_BLACK),   (14, 12))
    screen.blit(font_small.render(f"Dechets : {trash_sent}/10", True, (80, 48, 0)), (14, 46))
    bar_w = int(180 * trash_sent / 10)
    pygame.draw.rect(screen, GBC_BLACK,    (6,  72, 192, 12))
    pygame.draw.rect(screen, (216, 64, 64),(8,  74, bar_w, 8))
    pygame.draw.rect(screen, GBC_BLACK,    (8,  74, 180,  8), 1)

def draw_end_screen(screen, score, font_big, font_small):
    overlay = pygame.Surface((800, 600))
    overlay.fill(GBC_BLACK)
    overlay.set_alpha(180)
    screen.blit(overlay, (0, 0))
    pygame.draw.rect(screen, GBC_BLACK,(120, 140, 560, 320))
    pygame.draw.rect(screen, GBC_SAND, (124, 144, 552, 312))
    pygame.draw.rect(screen, GBC_BLACK,(124, 144, 552, 312), 3)
    pygame.draw.rect(screen, GBC_WALL2,(130, 150, 540, 300), 2)

    title  = font_big.render("YOU CLEANED THE BEACH !", True, GBC_BLACK)
    result = font_big.render(f"Score : {score}/10 collected trash", True, (56, 96, 176))
    if score >= 8:
        msg = font_small.render("Great! The beach is clean!", True, (16, 120, 48))
    elif score >= 5:
        msg = font_small.render("Well done! Keep going", True, (160, 96, 0))
    else:
        msg = font_small.render("Try again, the sea needs you!", True, (176, 48, 32))
    restart = font_small.render("[ R ] to play again", True, GBC_BLACK)

    screen.blit(title,  (400 - title.get_width()  // 2, 165))
    screen.blit(result, (400 - result.get_width() // 2, 220))
    screen.blit(msg,    (400 - msg.get_width()    // 2, 275))

    pygame.draw.rect(screen, GBC_BLACK,(310, 345, 180, 36))
    pygame.draw.rect(screen, GBC_WAVE, (312, 347, 176, 32))
    pygame.draw.rect(screen, GBC_BLACK,(312, 347, 176, 32), 2)
    screen.blit(restart,(400 - restart.get_width()// 2, 353))

    map_btn = font_small.render("> WORLD MAP <", True, GBC_BLACK)
    pygame.draw.rect(screen, GBC_BLACK,(310, 395, 180, 36))
    pygame.draw.rect(screen, (248, 224, 48), (312, 397, 176, 32)) # GBC_SUN
    pygame.draw.rect(screen, GBC_BLACK,(312, 397, 176, 32), 2)
    screen.blit(map_btn,(400 - map_btn.get_width()// 2, 403))
