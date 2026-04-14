import pygame, sys, random, os

_HERE = os.path.dirname(os.path.abspath(__file__))
_asset = lambda p: os.path.join(_HERE, p)

BACKGROUND_IMAGE = _asset("assets/background.webp")
WALK_FRAMES      = [_asset(f"assets/char/walk_frame_{i}.png") for i in range(6)]
JUMP_FRAMES      = [_asset(f"assets/char/jump_frame_{str(i).zfill(3)}.png") for i in range(9)]
ICE_BLOCK_IMAGES = [_asset(f"assets/ice_block_{i}.png") for i in range(1, 6)]
FISH_IMAGES      = [_asset(f"assets/fish_{c}.png") for c in ("red", "blue", "orange", "neon")]
HEART_IMAGE, PENGUIN_IMAGE   = _asset("assets/heart.png"), _asset("assets/penguin.png")
VICTORY_IMAGE, DEFEAT_IMAGE  = _asset("assets/victory.png"), _asset("assets/defeat.png")

SCREEN_WIDTH, SCREEN_HEIGHT  = 900, 500
FPS, GROUND_Y, GRAVITY       = 60, 400, 0.6
JUMP_POWER, PLAYER_SPEED     = -14, 5
PLAYER_START_X, PLAYER_START_Y, PLAYER_W, PLAYER_H = 120, 300, 48, 48
ICE_SPEED_START, ICE_SPEED_MAX = 3, 10
ICE_GAP_START_MIN, ICE_GAP_START_MAX, ICE_GAP_GROW, ICE_GAP_CAP = 80, 160, 4, 520
MELT_CHANCE = 0.0004
FISH_SPAWN_CHANCE, FISH_JUMP_POWER, MAX_FISH, FISH_POINTS, WIN_FISH_COUNT = 0.020, -18, 7, 10, 5
PENGUIN_W, PENGUIN_H         = 96, 56
PENGUIN_SLIDE_SPEED, PENGUIN_SPAWN_CHANCE, MAX_PENGUINS = 14, 0.007, 2
MAX_HEALTH, SPEED_UP_INTERVAL = 5, 8
WHITE, ICE_BLUE, RED, BLACK, GOLD, GREEN = (255,255,255),(160,220,240),(200,40,40),(0,0,0),(255,215,0),(50,200,80)

PENGUIN_IMG_RIGHT = PENGUIN_IMG_LEFT = VICTORY_IMG = DEFEAT_IMG = DIM_SURFACE = None

def init_images():
    global PENGUIN_IMG_RIGHT, PENGUIN_IMG_LEFT, VICTORY_IMG, DEFEAT_IMG, DIM_SURFACE
    r = pygame.image.load("assets/penguin.png").convert_alpha()
    PENGUIN_IMG_RIGHT = pygame.transform.scale(r, (PENGUIN_W, PENGUIN_H))
    PENGUIN_IMG_LEFT  = pygame.transform.flip(PENGUIN_IMG_RIGHT, True, False)
    def _ov(path, w):
        img = pygame.image.load(path).convert_alpha()
        iw, ih = img.get_size()
        return pygame.transform.smoothscale(img, (w, int(ih * w / iw)))
    VICTORY_IMG = _ov("assets/victory.png", int(SCREEN_WIDTH * 0.62))
    DEFEAT_IMG  = _ov("assets/defeat.png",  int(SCREEN_WIDTH * 0.58))
    DIM_SURFACE = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    DIM_SURFACE.fill((0, 0, 0, 140))

def initialize_game():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    init_images()
    pygame.display.set_caption("savethefishgame")
    return screen, pygame.time.Clock()

def _ls(path, size, color=RED, srcalpha=True):
    try:
        return pygame.transform.scale(pygame.image.load(path).convert_alpha(), size)
    except Exception:
        s = pygame.Surface(size, pygame.SRCALPHA if srcalpha else 0)
        s.fill(color)
        return s

def load_assets():
    a = {}
    try:
        a["background"] = pygame.transform.scale(pygame.image.load(BACKGROUND_IMAGE), (SCREEN_WIDTH, SCREEN_HEIGHT))
    except: a["background"] = None
    pw, ph = PLAYER_W * 2, PLAYER_H * 2
    a["walk_frames"] = [_ls(p, (pw, ph), (80, 160, 60)) for p in WALK_FRAMES]
    a["jump_frames"] = [_ls(p, (pw, ph), (80, 160, 60)) for p in JUMP_FRAMES]
    a["ice_blocks"]  = [_ls(p, (140, 36), ICE_BLUE, False) for p in ICE_BLOCK_IMAGES]
    a["fish"]        = [_ls(p, (64, 40), RED) for p in FISH_IMAGES]
    a["heart"]       = _ls(HEART_IMAGE, (32, 28), RED)
    try:
        a["penguin"] = pygame.transform.scale(pygame.image.load(PENGUIN_IMAGE).convert_alpha(), (PENGUIN_W, PENGUIN_H))
    except:
        s = pygame.Surface((PENGUIN_W, PENGUIN_H)); s.fill((255, 120, 0))
        pygame.draw.circle(s, (255,255,255), (PENGUIN_W-12, 14), 7)
        pygame.draw.circle(s, (0,0,0),       (PENGUIN_W-10, 14), 4)
        a["penguin"] = s
    try: a["victory"] = pygame.image.load(VICTORY_IMAGE).convert_alpha()
    except: a["victory"] = None
    try: a["defeat"]  = pygame.image.load(DEFEAT_IMAGE).convert_alpha()
    except: a["defeat"] = None
    a["font_big"]   = pygame.font.SysFont("Arial", 48, bold=True)
    a["font_small"] = pygame.font.SysFont("Arial", 24)
    return a

def create_player():
    return {"x":PLAYER_START_X,"y":PLAYER_START_Y,"width":PLAYER_W*2,"height":PLAYER_H*2,
            "vel_y":0,"vel_x":0,"on_ground":False,"health":MAX_HEALTH,"frame":0,
            "frame_timer":0,"invincible":0,"is_jumping":False,"facing":1}

def handle_player_movement(player):
    keys = pygame.key.get_pressed()
    if   keys[pygame.K_LEFT]  or keys[pygame.K_a]: player["vel_x"], player["facing"] = -PLAYER_SPEED, -1
    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]: player["vel_x"], player["facing"] =  PLAYER_SPEED,  1
    else: player["vel_x"] = 0
    player["x"] = max(0, min(player["x"] + player["vel_x"], SCREEN_WIDTH - player["width"]))
    if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and player["on_ground"]:
        player["vel_y"], player["on_ground"], player["is_jumping"], player["frame"] = JUMP_POWER, False, True, 0
    if player["on_ground"]:
        player["is_jumping"] = False
        if player["vel_x"] != 0:
            player["frame_timer"] += 1
            if player["frame_timer"] >= 8:
                player["frame_timer"] = 0
                player["frame"] = (player["frame"] + 1) % 6
    if player["is_jumping"]:
        player["frame_timer"] += 1
        if player["frame_timer"] >= 5:
            player["frame_timer"] = 0
            if player["frame"] < 8: player["frame"] += 1

# BUG FIX 1: falling into water now kills the player (health → 0)
def apply_gravity(player):
    player["vel_y"] += GRAVITY
    player["y"]     += player["vel_y"]
    if player["y"] + player["height"] >= GROUND_Y + 80:
        player["y"]     = GROUND_Y + 80 - player["height"]
        player["vel_y"] = 0
        player["on_ground"] = False
        player["health"] = 0  # fell into water → game over

def create_ice_blocks():
    blocks, x = [], 80
    while x < SCREEN_WIDTH + 200:
        b = {"x":x,"y":GROUND_Y-10,"width":140,"height":36,"image":random.randint(0,4),"melting":False,"alpha":255}
        blocks.append(b)
        x += b["width"] + random.randint(ICE_GAP_START_MIN, ICE_GAP_START_MAX)
    return blocks

def move_ice_blocks(blocks, speed, elapsed_seconds=0):
    for b in blocks: b["x"] -= speed
    blocks[:] = [b for b in blocks if b["x"] + b["width"] > -20]
    rm = max(blocks, key=lambda b: b["x"]) if blocks else None
    rr = (rm["x"] + rm["width"]) if rm else 0
    if rr < SCREEN_WIDTH + 200:
        grow = elapsed_seconds * ICE_GAP_GROW
        gap  = random.randint(int(min(ICE_GAP_START_MIN+grow, ICE_GAP_CAP-40)),
                              int(min(ICE_GAP_START_MAX+grow, ICE_GAP_CAP)))
        blocks.append({"x":max(rr+gap, SCREEN_WIDTH+10),"y":GROUND_Y-10,"width":140,"height":36,
                        "image":random.randint(0,4),"melting":False,"alpha":255})

def handle_ice_melting(blocks):
    for b in blocks:
        if not b["melting"] and random.random() < MELT_CHANCE: b["melting"] = True
        if b["melting"]: b["alpha"] = max(0, b["alpha"] - 3)
    blocks[:] = [b for b in blocks if b["alpha"] > 0]

def detect_platform_collision(player, blocks):
    player["on_ground"] = False
    pr = pygame.Rect(player["x"]+10, player["y"]+20, player["width"]-20, player["height"]-20)
    for b in blocks:
        if pr.colliderect(pygame.Rect(b["x"], b["y"], b["width"], b["height"])):
            if player["vel_y"] >= 0 and player["y"] + player["height"] - player["vel_y"] <= b["y"] + 12:
                player["y"], player["vel_y"], player["on_ground"], player["is_jumping"] = \
                    b["y"] - player["height"], 0, True, False

def create_fish():
    return {"x":random.randint(60,SCREEN_WIDTH-80),"y":GROUND_Y+50,"width":64,"height":40,
            "vel_y":FISH_JUMP_POWER,"image":random.randint(0,3)}

def move_fish(fish_list):
    for f in fish_list:
        f["vel_y"] += GRAVITY * 0.75
        f["y"]     += f["vel_y"]
    fish_list[:] = [f for f in fish_list if f["y"] < GROUND_Y + 70]
    if len(fish_list) < MAX_FISH and random.random() < FISH_SPAWN_CHANCE:
        fish_list.append(create_fish())

def detect_fish_collision(player, fish_list):
    pr = pygame.Rect(player["x"]+10, player["y"]+20, player["width"]-20, player["height"]-20)
    keep, caught = [], 0
    for f in fish_list:
        if pr.colliderect(pygame.Rect(f["x"], f["y"], f["width"], f["height"])): caught += 1
        else: keep.append(f)
    fish_list[:] = keep
    return caught

def create_penguin():
    d = random.choice([-1, 1])
    return {"x": -PENGUIN_W if d == 1 else SCREEN_WIDTH, "y": GROUND_Y-10-PENGUIN_H,
            "width":PENGUIN_W,"height":PENGUIN_H,"vel_x":d*PENGUIN_SLIDE_SPEED,"facing":d,"active":True}

def update_penguins(penguins, blocks, ice_speed):
    fy = GROUND_Y - 10 - PENGUIN_H
    for p in penguins: p["x"] += p["vel_x"]; p["y"] = fy
    penguins[:] = [p for p in penguins if not (p["x"]+p["width"] < 0 or p["x"] > SCREEN_WIDTH)]
    if len(penguins) < MAX_PENGUINS and random.random() < PENGUIN_SPAWN_CHANCE:
        penguins.append(create_penguin())

def detect_penguin_collision(player, penguins):
    if player["invincible"] > 0: player["invincible"] -= 1; return
    pr = pygame.Rect(player["x"]+10, player["y"]+20, player["width"]-20, player["height"]-20)
    for p in penguins:
        if pr.colliderect(pygame.Rect(p["x"], p["y"], p["width"], p["height"])):
            update_health(player, -1); player["invincible"] = 90; break

def update_health(player, amount):
    player["health"] = max(0, min(MAX_HEALTH, player["health"] + amount))

def increase_game_speed(elapsed_seconds):
    return min(ICE_SPEED_START + (elapsed_seconds // SPEED_UP_INTERVAL) * 0.5, ICE_SPEED_MAX)

def draw_elements(screen, assets, player, blocks, fish_list, penguins, score, ice_speed, fish_caught):
    screen.blit(assets["background"], (0, 0)) if assets["background"] else screen.fill(ICE_BLUE)
    water = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y - 60), pygame.SRCALPHA)
    water.fill((60, 140, 200, 130))
    screen.blit(water, (0, GROUND_Y + 60))
    for b in blocks:
        img = assets["ice_blocks"][b["image"]].copy(); img.set_alpha(b["alpha"])
        screen.blit(img, (b["x"], b["y"]))
    for f in fish_list: screen.blit(assets["fish"][f["image"]], (f["x"], f["y"]))
    for p in penguins:
        s = assets["penguin"]
        if p["facing"] == 1: s = pygame.transform.flip(s, True, False)
        screen.blit(s, (p["x"], p["y"]))
    if not (player["invincible"] > 0 and (player["invincible"] // 6) % 2 == 0):
        fl = assets["jump_frames"] if player["is_jumping"] else assets["walk_frames"]
        fi = min(player["frame"], len(fl)-1) if player["is_jumping"] else player["frame"] % len(fl)
        sprite = fl[fi]
        if player["facing"] == -1: sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, (player["x"], player["y"]))
    for i in range(player["health"]): screen.blit(assets["heart"], (10 + i*36, 10))
    screen.blit(assets["font_small"].render(f"Score: {score}",       True, WHITE), (SCREEN_WIDTH-160, 10))
    screen.blit(assets["font_small"].render(f"Speed: {ice_speed:.1f}", True, WHITE), (SCREEN_WIDTH-160, 38))
    fc = assets["font_small"].render(f"Fish: {fish_caught}/{WIN_FISH_COUNT}", True,
                                     GOLD if fish_caught >= WIN_FISH_COUNT else WHITE)
    screen.blit(fc, (SCREEN_WIDTH//2 - fc.get_width()//2, 10))
    pygame.display.flip()

def _draw_overlay(screen, img, score, fish_collected, msg):
    screen.blit(DIM_SURFACE, (0, 0))
    if img: screen.blit(img, img.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40)))
    font = pygame.font.SysFont("Arial", 32, bold=True)
    t = font.render(f"Fish: {fish_collected}   Score: {score}   {msg}", True, (255, 220, 80))
    screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 60)))
    pygame.display.flip()

# BUG FIX 2 & 3: both now return True/False and call display.flip() so the overlay is visible
def check_game_over(screen, assets, player, score, fish_collected):
    if player["health"] > 0: return False
    _draw_overlay(screen, DEFEAT_IMG, score, fish_collected, "Press R to restart")
    return True

def check_win(screen, assets, score, fish_collected):
    if fish_collected < WIN_FISH_COUNT: return False
    _draw_overlay(screen, VICTORY_IMG, score, fish_collected, "Press R to play again or M for Map")
    return True

def main_game_loop():
    screen, clock = initialize_game()
    assets = load_assets()
    player = create_player()
    blocks = create_ice_blocks()
    fish_list, penguins = [], []
    fish_caught = bonus_score = score = 0
    start_ticks = pygame.time.get_ticks()
    ice_speed = ICE_SPEED_START
    game_over = game_won = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (game_over or game_won):
                main_game_loop(); return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m and (game_over or game_won):
                pygame.quit(); sys.exit(42 if game_won else 0)

        if game_over or game_won: clock.tick(FPS); continue

        elapsed_s = (pygame.time.get_ticks() - start_ticks) / 1000
        score     = int(elapsed_s) + bonus_score
        ice_speed = increase_game_speed(elapsed_s)

        handle_player_movement(player)
        apply_gravity(player)
        detect_platform_collision(player, blocks)
        move_ice_blocks(blocks, ice_speed, elapsed_s)
        handle_ice_melting(blocks)
        move_fish(fish_list)
        update_penguins(penguins, blocks, ice_speed)

        caught = detect_fish_collision(player, fish_list)
        if caught: fish_caught += caught; bonus_score += caught * FISH_POINTS
        detect_penguin_collision(player, penguins)

        draw_elements(screen, assets, player, blocks, fish_list, penguins, score, ice_speed, fish_caught)

        # BUG FIX 4: check_game_over now receives the correct arguments (player + fish_caught)
        if check_win(screen, assets, score, fish_caught):         game_won  = True
        elif check_game_over(screen, assets, player, score, fish_caught): game_over = True

        clock.tick(FPS)

if __name__ == "__main__":
    main_game_loop()
