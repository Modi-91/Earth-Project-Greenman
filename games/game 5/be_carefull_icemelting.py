import pygame
pygame.init()

fond = pygame.image.load('fondicegame.jpg').convert()

fond = pygame.transform.scale(fond, (800, 600))

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

# ============================================================
#  FONDICEGAME — A climate change platformer for kids 6-10
#  Built with pygame — Python 3.11
# ============================================================

import pygame    # the game library — handles graphics, input, sound
import sys       # lets us exit the program cleanly
import random    # lets us pick random numbers (for fish & ice spawning)
import os        # lets us build file paths relative to this script

# ─────────────────────────────────────────────────────────────
#  PATH HELPER — finds assets no matter where you run from
# ─────────────────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))

def _asset(relative_path):
    return os.path.join(_HERE, relative_path)

# ─────────────────────────────────────────────────────────────
#  ASSET PATHS
# ─────────────────────────────────────────────────────────────
BACKGROUND_IMAGE = _asset("assets/background.webp")

WALK_FRAMES = [_asset(f"assets/char/walk_frame_{i}.png") for i in range(6)]
JUMP_FRAMES = [_asset(f"assets/char/jump_frame_{str(i).zfill(3)}.png") for i in range(9)]

ICE_BLOCK_IMAGES = [_asset(f"assets/ice_block_{i}.png") for i in range(1, 6)]
FISH_IMAGES      = [_asset("assets/fish_red.png"),
                    _asset("assets/fish_blue.png"),
                    _asset("assets/fish_orange.png"),
                    _asset("assets/fish_neon.png")]
HEART_IMAGE      = _asset("assets/heart.png")
PENGUIN_IMAGE    = _asset("assets/penguin.png")   # sliding penguin sprite
VICTORY_IMAGE = _asset("assets/victory.png")
DEFEAT_IMAGE  = _asset("assets/defeat.png")


# ─────────────────────────────────────────────────────────────
#  SCREEN & GAME CONSTANTS
# ─────────────────────────────────────────────────────────────
SCREEN_WIDTH   = 900
SCREEN_HEIGHT  = 500
FPS            = 60

GROUND_Y       = 400
GRAVITY        = 0.6
JUMP_POWER     = -14
PLAYER_START_X = 120
PLAYER_START_Y = 300
PLAYER_W       = 48
PLAYER_H       = 48

ICE_SPEED_START = 3
ICE_SPEED_MAX   = 10
# Initial gap between ice blocks (pixels) — grows larger as time passes
ICE_GAP_START_MIN = 80    # minimum gap at t=0
ICE_GAP_START_MAX = 160   # maximum gap at t=0
ICE_GAP_GROW      = 4     # extra pixels added to both min and max per second
ICE_GAP_CAP       = 520   # absolute maximum gap (so the game stays completable)
MELT_CHANCE       = 0.0004   # much slower melting — kinder for young players

FISH_SPAWN_CHANCE = 0.020   # more fish — easier for kids
FISH_JUMP_POWER   = -18    # higher than before so fish are easier to catch
MAX_FISH          = 7      # more fish on screen at once
FISH_POINTS       = 10     # bonus score per fish touched
WIN_FISH_COUNT    = 5     # catch this many fish to win

PENGUIN_W            = 96    # display width  (scaled from the PNG)
PENGUIN_H            = 56    # display height (scaled from the PNG)
PENGUIN_SLIDE_SPEED  = 14    # px/frame — blazing fast sliding
PENGUIN_SPAWN_CHANCE = 0.007
MAX_PENGUINS         = 2

MAX_HEALTH        = 5
SPEED_UP_INTERVAL = 8

# ─────────────────────────────────────────────────────────────
#  COLOURS
# ─────────────────────────────────────────────────────────────
WHITE    = (255, 255, 255)
ICE_BLUE = (160, 220, 240)
RED      = (200,  40,  40)
BLACK    = (  0,   0,   0)
GOLD     = (255, 215,   0)
GREEN    = ( 50, 200,  80)

def init_images():
    global PENGUIN_IMG_RIGHT, PENGUIN_IMG_LEFT, VICTORY_IMG, DEFEAT_IMG, DIM_SURFACE

    _raw_penguin = pygame.image.load("assets/penguin.png").convert_alpha()
    PENGUIN_IMG_RIGHT = pygame.transform.scale(_raw_penguin, (PENGUIN_W, PENGUIN_H))
    PENGUIN_IMG_LEFT  = pygame.transform.flip(PENGUIN_IMG_RIGHT, True, False)

    _raw_victory = pygame.image.load("assets/victory.png").convert_alpha()
    _raw_defeat  = pygame.image.load("assets/defeat.png").convert_alpha()

    def _scale_overlay(img, target_w):
        w, h = img.get_size()
        scale = target_w / w
        return pygame.transform.smoothscale(img, (int(w * scale), int(h * scale)))

    VICTORY_IMG  = _scale_overlay(_raw_victory, int(SCREEN_WIDTH * 0.62))
    DEFEAT_IMG   = _scale_overlay(_raw_defeat,  int(SCREEN_WIDTH * 0.58))
    DIM_SURFACE  = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    DIM_SURFACE.fill((0, 0, 0, 140))


# ============================================================
#  FUNCTION 1 — initialize_game()
# ============================================================
def initialize_game():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    init_images()
    pygame.display.set_caption("savethefishgame")
    clock = pygame.time.Clock()
    return screen, clock


# ============================================================
#  FUNCTION 2 — load_assets()
# ============================================================
def load_assets():
    assets = {}

    # background
    try:
        bg = pygame.image.load(BACKGROUND_IMAGE)
        bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        assets["background"] = bg
    except Exception:
        assets["background"] = None

    # walk frames
    walk_imgs = []
    for path in WALK_FRAMES:
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (PLAYER_W * 2, PLAYER_H * 2))
            walk_imgs.append(img)
        except Exception:
            surf = pygame.Surface((PLAYER_W * 2, PLAYER_H * 2), pygame.SRCALPHA)
            surf.fill((80, 160, 60))
            walk_imgs.append(surf)
    assets["walk_frames"] = walk_imgs

    # jump frames
    jump_imgs = []
    for path in JUMP_FRAMES:
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (PLAYER_W * 2, PLAYER_H * 2))
            jump_imgs.append(img)
        except Exception:
            surf = pygame.Surface((PLAYER_W * 2, PLAYER_H * 2), pygame.SRCALPHA)
            surf.fill((80, 160, 60))
            jump_imgs.append(surf)
    assets["jump_frames"] = jump_imgs

    # ice block images
    ice_imgs = []
    for path in ICE_BLOCK_IMAGES:
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (140, 36))
            ice_imgs.append(img)
        except Exception:
            surf = pygame.Surface((140, 36))
            surf.fill(ICE_BLUE)
            ice_imgs.append(surf)
    assets["ice_blocks"] = ice_imgs

    # fish images
    fish_imgs = []
    for path in FISH_IMAGES:
        try:
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (64, 40))
            fish_imgs.append(img)
        except Exception:
            surf = pygame.Surface((64, 40), pygame.SRCALPHA)
            surf.fill(RED)
            fish_imgs.append(surf)
    assets["fish"] = fish_imgs

    # heart image
    try:
        heart = pygame.image.load(HEART_IMAGE).convert_alpha()
        heart = pygame.transform.scale(heart, (32, 28))
        assets["heart"] = heart
    except Exception:
        surf = pygame.Surface((32, 28), pygame.SRCALPHA)
        surf.fill(RED)
        assets["heart"] = surf

    # penguin image — the sliding sprite the user provided
    try:
        penguin = pygame.image.load(PENGUIN_IMAGE).convert_alpha()
        penguin = pygame.transform.scale(penguin, (PENGUIN_W, PENGUIN_H))
        assets["penguin"] = penguin
    except Exception:
        # Bright orange fallback — always visible even without the PNG
        surf = pygame.Surface((PENGUIN_W, PENGUIN_H))
        surf.fill((255, 120, 0))
        pygame.draw.circle(surf, (255, 255, 255), (PENGUIN_W - 12, 14), 7)
        pygame.draw.circle(surf, (0, 0, 0),       (PENGUIN_W - 10, 14), 4)
        assets["penguin"] = surf

        # victory banner
    try:
        victory = pygame.image.load(VICTORY_IMAGE).convert_alpha()
        assets["victory"] = victory
    except Exception:
        assets["victory"] = None

        # defeat banner
    try:
        defeat = pygame.image.load(DEFEAT_IMAGE).convert_alpha()
        assets["defeat"] = defeat
    except Exception:
        assets["defeat"] = None

    # fonts
    assets["font_big"]   = pygame.font.SysFont("Arial", 48, bold=True)
    assets["font_small"] = pygame.font.SysFont("Arial", 24)

    return assets


# ============================================================
#  FUNCTION 3 — create_player()
# ============================================================
def create_player():
    player = {}
    player["x"]            = PLAYER_START_X
    player["y"]            = PLAYER_START_Y
    player["width"]        = PLAYER_W * 2
    player["height"]       = PLAYER_H * 2
    player["vel_y"]        = 0
    player["vel_x"]        = 0
    player["on_ground"]    = False
    player["health"]       = MAX_HEALTH
    player["frame"]        = 0
    player["frame_timer"]  = 0
    player["invincible"]   = 0
    player["is_jumping"]   = False
    player["facing"]       = 1
    return player


# ============================================================
#  FUNCTION 4 — handle_player_movement()
# ============================================================
PLAYER_SPEED = 5

def handle_player_movement(player):
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player["vel_x"]  = -PLAYER_SPEED
        player["facing"] = -1
    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player["vel_x"]  = PLAYER_SPEED
        player["facing"] = 1
    else:
        player["vel_x"] = 0

    player["x"] += player["vel_x"]

    if player["x"] < 0:
        player["x"] = 0
    if player["x"] + player["width"] > SCREEN_WIDTH:
        player["x"] = SCREEN_WIDTH - player["width"]

    jumping = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
    if jumping and player["on_ground"]:
        player["vel_y"]      = JUMP_POWER
        player["on_ground"]  = False
        player["is_jumping"] = True
        player["frame"]      = 0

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
            max_jf = len([0] * 9) - 1
            if player["frame"] < max_jf:
                player["frame"] += 1


# ============================================================
#  FUNCTION 5 — apply_gravity()
# ============================================================
def apply_gravity(player):
    player["vel_y"] += GRAVITY
    player["y"]     += player["vel_y"]

    water_floor = GROUND_Y + 80
    if player["y"] + player["height"] >= water_floor:
        player["y"]         = water_floor - player["height"]
        player["vel_y"]     = 0
        player["on_ground"] = False


# ============================================================
#  FUNCTION 6 — create_ice_blocks()
#  Creates the starting set of ice blocks.
#  Uses clear gaps from the very first frame.
# ============================================================
def create_ice_blocks():
    blocks = []
    x = 80
    while x < SCREEN_WIDTH + 200:
        block = {
            "x":       x,
            "y":       GROUND_Y - 10,
            "width":   140,
            "height":  36,
            "image":   random.randint(0, 4),
            "melting": False,
            "alpha":   255,
        }
        blocks.append(block)
        # Guaranteed visible gap between every block from the start
        x += block["width"] + random.randint(ICE_GAP_START_MIN, ICE_GAP_START_MAX)
    return blocks


# ============================================================
#  FUNCTION 7 — move_ice_blocks()
#  Slides all blocks left.
#  NEW: spawns the next block from the RIGHT EDGE of the
#  rightmost existing block, not from a fixed x=920.
#  Gap size grows with elapsed_seconds → less ice over time.
# ============================================================
def move_ice_blocks(blocks, speed, elapsed_seconds=0):
    for block in blocks:
        block["x"] -= speed

    # remove blocks that scrolled off the left edge
    blocks[:] = [b for b in blocks if b["x"] + b["width"] > -20]

    # find the right edge of the rightmost block
    if blocks:
        rightmost = max(blocks, key=lambda b: b["x"])
        rightmost_right_edge = rightmost["x"] + rightmost["width"]
    else:
        rightmost_right_edge = 0

    # only spawn if there's room needed
    if rightmost_right_edge < SCREEN_WIDTH + 200:
        # gap grows as the game goes on — fewer and fewer ice platforms
        grow     = elapsed_seconds * ICE_GAP_GROW
        gap_min  = int(min(ICE_GAP_START_MIN + grow, ICE_GAP_CAP - 40))
        gap_max  = int(min(ICE_GAP_START_MAX + grow, ICE_GAP_CAP))
        gap      = random.randint(gap_min, gap_max)

        new_x = rightmost_right_edge + gap
        # make sure the new block is always off the right edge of the screen
        new_x = max(new_x, SCREEN_WIDTH + 10)

        blocks.append({
            "x":       new_x,
            "y":       GROUND_Y - 10,
            "width":   140,
            "height":  36,
            "image":   random.randint(0, 4),
            "melting": False,
            "alpha":   255,
        })


# ============================================================
#  FUNCTION 8 — handle_ice_melting()
# ============================================================
def handle_ice_melting(blocks):
    for block in blocks:
        if not block["melting"]:
            if random.random() < MELT_CHANCE:
                block["melting"] = True
        if block["melting"]:
            block["alpha"] -= 3
            if block["alpha"] < 0:
                block["alpha"] = 0

    blocks[:] = [b for b in blocks if b["alpha"] > 0]


# ============================================================
#  FUNCTION 9 — detect_platform_collision()
# ============================================================
def detect_platform_collision(player, blocks):
    player["on_ground"] = False

    player_rect = pygame.Rect(
        player["x"] + 10,
        player["y"] + 20,
        player["width"] - 20,
        player["height"] - 20
    )

    for block in blocks:
        block_rect = pygame.Rect(block["x"], block["y"], block["width"], block["height"])
        if player_rect.colliderect(block_rect):
            feet_y    = player["y"] + player["height"]
            block_top = block["y"]
            falling   = player["vel_y"] >= 0
            was_above = feet_y - player["vel_y"] <= block_top + 12

            if falling and was_above:
                player["y"]          = block_top - player["height"]
                player["vel_y"]      = 0
                player["on_ground"]  = True
                player["is_jumping"] = False


# ============================================================
#  FUNCTION 10 — create_fish()
# ============================================================
def create_fish():
    return {
        "x":      random.randint(60, SCREEN_WIDTH - 80),
        "y":      GROUND_Y + 50,
        "width":  64,
        "height": 40,
        "vel_y":  FISH_JUMP_POWER,   # higher jump than before
        "image":  random.randint(0, 3),
    }


# ============================================================
#  FUNCTION 11 — move_fish()
# ============================================================
def move_fish(fish_list):
    for fish in fish_list:
        fish["vel_y"] += GRAVITY * 0.75
        fish["y"]     += fish["vel_y"]

    fish_list[:] = [f for f in fish_list if f["y"] < GROUND_Y + 70]

    if len(fish_list) < MAX_FISH:
        if random.random() < FISH_SPAWN_CHANCE:
            fish_list.append(create_fish())


# ============================================================
#  FUNCTION 12 — detect_fish_collision()
#  NOW: touching a fish scores points (returns how many
#  fish were caught this frame). No health damage.
# ============================================================
def detect_fish_collision(player, fish_list):
    """Returns the number of fish caught this frame."""
    player_rect = pygame.Rect(
        player["x"] + 10,
        player["y"] + 20,
        player["width"] - 20,
        player["height"] - 20
    )

    caught = 0
    for fish in fish_list[:]:
        fish_rect = pygame.Rect(fish["x"], fish["y"], fish["width"], fish["height"])
        if player_rect.colliderect(fish_rect):
            fish_list.remove(fish)
            caught += 1

    return caught


# ============================================================
#  PENGUIN FUNCTIONS
# ============================================================

def create_penguin():
    """Spawn a penguin at one screen edge; it slides across and despawns."""
    direction = random.choice([-1, 1])
    x = -PENGUIN_W if direction == 1 else SCREEN_WIDTH
    y = GROUND_Y - 10 - PENGUIN_H   # fixed ground level
    return {
        "x":      x,
        "y":      y,
        "width":  PENGUIN_W,
        "height": PENGUIN_H,
        "vel_x":  direction * PENGUIN_SLIDE_SPEED,
        "facing": direction,          # 1 = right, -1 = left
        "active": True,
    }


def update_penguins(penguins, blocks, ice_speed):
    """Slide penguins straight across; remove them when they exit the screen.

    • No bouncing – once they reach the far edge they disappear.
    • No gravity – they are glued to the fixed ice-floor Y every frame.
    """
    ice_floor_y = GROUND_Y - 10 - PENGUIN_H

    for p in penguins:
        p["x"] += p["vel_x"]
        p["y"]  = ice_floor_y

    # Remove penguins that have fully crossed the screen
    penguins[:] = [
        p for p in penguins
        if not (p["x"] + p["width"] < 0 or p["x"] > SCREEN_WIDTH)
    ]

    # Randomly spawn a new penguin from one edge
    if len(penguins) < MAX_PENGUINS and random.random() < PENGUIN_SPAWN_CHANCE:
        penguins.append(create_penguin())


def detect_penguin_collision(player, penguins):
    """Unchanged collision logic – lose 1 heart with invincibility window."""
    if player["invincible"] > 0:
        player["invincible"] -= 1
        return

    player_rect = pygame.Rect(
        player["x"] + 10,
        player["y"] + 20,
        player["width"] - 20,
        player["height"] - 20,
    )

    for penguin in penguins:
        p_rect = pygame.Rect(
            penguin["x"], penguin["y"],
            penguin["width"], penguin["height"],
        )
        if player_rect.colliderect(p_rect):
            update_health(player, -1)
            player["invincible"] = 90   # ~1.5 s of invincibility
            break


def draw_penguins(surface, penguins):
    """Draw each penguin using the sprite image (flip if going left)."""
    for p in penguins:
        img = PENGUIN_IMG_LEFT if p["facing"] == -1 else PENGUIN_IMG_RIGHT
        surface.blit(img, (int(p["x"]), int(p["y"])))



# ============================================================
#  FUNCTION 13 — update_health()
# ============================================================
def update_health(player, amount):
    player["health"] += amount
    player["health"]  = max(0, min(MAX_HEALTH, player["health"]))


# ============================================================
#  FUNCTION 14 — increase_game_speed()
# ============================================================
def increase_game_speed(elapsed_seconds):
    steps     = elapsed_seconds // SPEED_UP_INTERVAL
    new_speed = ICE_SPEED_START + steps * 0.5
    return min(new_speed, ICE_SPEED_MAX)


# ============================================================
#  FUNCTION 15 — draw_elements()
#  Now also draws penguins and the fish-caught counter.
# ============================================================
def draw_elements(screen, assets, player, blocks, fish_list, penguins,
                  score, ice_speed, fish_caught):

    # background
    if assets["background"]:
        screen.blit(assets["background"], (0, 0))
    else:
        screen.fill(ICE_BLUE)

    # water overlay
    water_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT - GROUND_Y - 60), pygame.SRCALPHA)
    water_surf.fill((60, 140, 200, 130))
    screen.blit(water_surf, (0, GROUND_Y + 60))

    # ice blocks
    for block in blocks:
        img = assets["ice_blocks"][block["image"]].copy()
        img.set_alpha(block["alpha"])
        screen.blit(img, (block["x"], block["y"]))

    # fish
    for fish in fish_list:
        screen.blit(assets["fish"][fish["image"]], (fish["x"], fish["y"]))

    # penguins
    for p in penguins:
        sprite = assets["penguin"]
        if p["facing"] == 1:
            # Sprite faces left by default (belly-slider art), flip for right
            sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, (p["x"], p["y"]))

    # player (blink when invincible)
    show_player = not (player["invincible"] > 0 and (player["invincible"] // 6) % 2 == 0)
    if show_player:
        if player["is_jumping"]:
            frame_list = assets["jump_frames"]
            fi = min(player["frame"], len(frame_list) - 1)
        else:
            frame_list = assets["walk_frames"]
            fi = player["frame"] % len(frame_list)
        sprite = frame_list[fi]
        if player["facing"] == -1:
            sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, (player["x"], player["y"]))

    # hearts (top-left)
    for i in range(player["health"]):
        screen.blit(assets["heart"], (10 + i * 36, 10))

    # score (top-right)
    sc = assets["font_small"].render(f"Score: {score}", True, WHITE)
    screen.blit(sc, (SCREEN_WIDTH - 160, 10))

    sp = assets["font_small"].render(f"Speed: {ice_speed:.1f}", True, WHITE)
    screen.blit(sp, (SCREEN_WIDTH - 160, 38))

    # fish caught counter — shows progress toward the win
    fish_color = GOLD if fish_caught >= WIN_FISH_COUNT else WHITE
    fc = assets["font_small"].render(f"Fish: {fish_caught}/{WIN_FISH_COUNT}", True, fish_color)
    screen.blit(fc, (SCREEN_WIDTH // 2 - fc.get_width() // 2, 10))

    pygame.display.flip()


# ============================================================
#  FUNCTION 16 — check_game_over()
# ============================================================
def check_game_over(screen,assets, score, fish_collected):
    screen.blit(DIM_SURFACE, (0, 0))

    if DEFEAT_IMG:
        img_rect = DEFEAT_IMG.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        screen.blit(DEFEAT_IMG, img_rect)

    font = pygame.font.SysFont("Arial", 32, bold=True)
    score_text = font.render(f"Fish: {fish_collected}   Score: {score}   Press R to restart", True, (255, 220, 80))
    score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
    screen.blit(score_text, score_rect)


# ============================================================
#  FUNCTION 17 — check_win()
#  Shows a win screen when the player has caught 10 fish.
# ============================================================
def check_win(screen,assets, score, fish_collected):
    screen.blit(DIM_SURFACE, (0, 0))

    if VICTORY_IMG:
        img_rect = VICTORY_IMG.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        screen.blit(VICTORY_IMG, img_rect)

    font = pygame.font.SysFont("Arial", 32, bold=True)
    score_text = font.render(f"Fish: {fish_collected}   Score: {score}   Press R to play again", True, (255, 220, 80))
    score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
    screen.blit(score_text, score_rect)

# ============================================================
#  FUNCTION 18 — main_game_loop()
# ============================================================
def main_game_loop():
    screen, clock = initialize_game()
    assets        = load_assets()
    player        = create_player()
    blocks        = create_ice_blocks()
    fish_list     = []
    penguins      = []
    fish_caught   = 0         # counts fish the player has touched
    bonus_score   = 0         # extra score from fish
    score         = 0
    start_ticks   = pygame.time.get_ticks()
    ice_speed     = ICE_SPEED_START
    game_over     = False
    game_won      = False

    while True:

        # ── events ──────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and (game_over or game_won):
                    main_game_loop()
                    return

        # ── pause updates when game is over or won ───────────
        if game_over or game_won:
            clock.tick(FPS)
            continue

        # ── timing ──────────────────────────────────────────
        elapsed_s = (pygame.time.get_ticks() - start_ticks) / 1000
        score     = int(elapsed_s) + bonus_score

        # ── update speed ────────────────────────────────────
        ice_speed = increase_game_speed(elapsed_s)

        # ── update player ───────────────────────────────────
        handle_player_movement(player)
        apply_gravity(player)
        detect_platform_collision(player, blocks)

        # ── update world ────────────────────────────────────
        move_ice_blocks(blocks, ice_speed, elapsed_s)
        handle_ice_melting(blocks)
        move_fish(fish_list)
        update_penguins(penguins, blocks, ice_speed)

        # ── collisions ──────────────────────────────────────
        caught = detect_fish_collision(player, fish_list)
        if caught:
            fish_caught += caught
            bonus_score += caught * FISH_POINTS

        detect_penguin_collision(player, penguins)

        # ── draw ────────────────────────────────────────────
        draw_elements(screen, assets, player, blocks, fish_list, penguins,
                      score, ice_speed, fish_caught)

        # ── win / game-over checks ───────────────────────────
        if check_win(screen, assets, fish_caught, score):
            game_won = True
        elif check_game_over(screen, assets, player, score):
            game_over = True

        # ── cap FPS ─────────────────────────────────────────
        clock.tick(FPS)


# ============================================================
#  ENTRY POINT
# ============================================================
if __name__ == "__main__":
    main_game_loop()
