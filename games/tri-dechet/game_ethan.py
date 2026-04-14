import pygame   
import random   
import sys      

# -----------------------------------------------------------------------------
# INITIALISATION OF PYGAME
# -----------------------------------------------------------------------------
pygame.init()  # Initialize all pygame modules (display, events…)

# --- Dimensions of the window ---
WIDTH  = 600  # Width in pixels
HEIGHT  = 800  # Height in pixels

# --- Creation of the window ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("♻ Jeu de tri des déchets")  

# --- Clock to limit the speed of the game ---
clock = pygame.time.Clock()
FPS = 60  # Images per second (60 = smooth animation)

# =============================================================================
# COLORS  (format RGB : Red, Green, Blue — values between 0 and 255)
# =============================================================================
WHITE      = (255, 255, 255)
BLACK       = (0,   0,   0)
BG_GRAY  = (30,  30,  50)   # Dark blue background
LIGHT_GRAY = (180, 180, 200)
GREEN       = (80,  200, 120)  # Positive score color
RED      = (220, 80,  80)   # Negative score color
YELLOW      = (255, 220, 50)   # Title / highlight
SKY_BLUE  = (100, 180, 255)

# =============================================================================
# DATA OF TRASH
# =============================================================================
# Each trash is defined by :
#   "name"    : what we display
#   "emoji"  : the character displayed on the falling object
#   "color": color of the block
TRASH_LIST = [
    {"name": "Apple",    "emoji": "🍎", "color": (220, 60,  60 )},
    {"name": "Plastic","emoji": "🍶", "color": (80,  160, 220)},
    {"name": "Newspaper",  "emoji": "📰", "color": (200, 180, 100)},
    {"name": "Battery",     "emoji": "🔋", "color": (100, 200, 80 )},
    {"name": "Chewing",  "emoji": "🍬", "color": (220, 100, 200)},
]

# Non-recyclable objects : to avoid ! (-3 points if caught)
# Appearance rate : 15% of new objects spawned
NON_RECYCLABLES = [
    {"name": "Nuclear waste", "emoji": "☢️",  "color": (180, 50,  50 )},
    {"name": "Syringe",         "emoji": "💉",  "color": (160, 40,  40 )},
    {"name": "Skull",            "emoji": "💀",  "color": (140, 30,  30 )},
]
NON_RECYCLABLE_RATE = 0.15  # 15% chance of appearance

# =============================================================================
# CLASS : Trash  (represents a recyclable object that falls)
# =============================================================================
class Trash:
    """
    Un déchet est un bloc carré qui tombe verticalement.
    Il a une position (x, y), une taille et une speed de chute.
    """

    SIZE = 55  # Size of the square in pixels (width = height)

    def __init__(self, speed):
        """
        Creates a new recyclable trash at a random horizontal position,
        at the top of the screen.

        Paramètre :
            speed (float) : how fast the object falls (pixels/frame)
        """
        # Randomly chooses a type of trash from the list
        self.info = random.choice(TRASH_LIST)
        self.toxic = False  # Recyclable trash : no penalty

        # Random horizontal position, staying within the window
        self.x = random.randint(0, WIDTH - self.SIZE)
        self.y = -self.SIZE  # Starts from just above the screen

        self.speed = speed  # Speed of fall (increases over time)

        # Font to display the emoji on the trash
        self.font_emoji = pygame.font.SysFont("Segoe UI Emoji", 36)

    def update(self):
        """
        Makes the trash fall : we add the speed to y
        (y increases downwards in pygame).
        """
        self.y += self.speed

    def is_out(self):
        """
        Returns True if the trash has exceeded the bottom of the screen
        (it has not been caught).
        """
        return self.y > HEIGHT

    def get_rect(self):
        """
        Returns the collision rectangle of the trash (used to
        detect if the trash can keys it).
        pygame.Rect(x, y, width, height)
        """
        return pygame.Rect(self.x, self.y, self.SIZE, self.SIZE)

    def draw(self, surface):
        """
        Draws the trash on the surface (the screen) :
          1. A square of the trash's color
          2. A white border
          3. The emoji centered inside
        """
        rect = self.get_rect()

        # --- Colored background with slightly rounded corners ---
        pygame.draw.rect(surface, self.info["color"], rect, border_radius=10)
        # --- White border ---
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=10)

        # --- Emoji in the center of the square ---
        text = self.font_emoji.render(self.info["emoji"], True, WHITE)
        # Center the text in the rectangle
        tx = rect.centerx - text.get_width()  // 2
        ty = rect.centery - text.get_height() // 2
        surface.blit(text, (tx, ty))  # "blit" = paste an image on a surface


# =============================================================================
# CLASS : ToxicTrash  (NON recyclable object — to avoid!)
# =============================================================================
class ToxicTrash(Trash):
    """
    Non recyclable object that falls rarely (15% chance).
    If the player catches it, they lose 3 points.
    Visually distinct : flashing red border + dark background.
    """

    def __init__(self, speed):
        super().__init__(speed)
        self.info = random.choice(NON_RECYCLABLES)  # Replace with a toxic object
        self.toxic = True  # Marker for collision logic
        self._pulse = 0      # Counter for the border animation

    def draw(self, surface):
        """
        Draws the toxic object with a flashing red border
        to distinguish it clearly from normal trash.
        """
        rect = self.get_rect()
        self._pulse = (self._pulse + 5) % 360

        # Very dark background, red tint
        pygame.draw.rect(surface, self.info["color"], rect, border_radius=10)

        # Thick / flashing red border (thickness 3 or 5 depending on the cycle)
        epaisseur = 5 if (self._pulse // 30) % 2 == 0 else 3
        pygame.draw.rect(surface, RED, rect, epaisseur, border_radius=10)

        # Emoji in the center
        text = self.font_emoji.render(self.info["emoji"], True, WHITE)
        tx = rect.centerx - text.get_width()  // 2
        ty = rect.centery - text.get_height() // 2
        surface.blit(text, (tx, ty))

        # "⚠" label at the top of the block to alert the player
        font_warn = pygame.font.SysFont("Segoe UI Emoji", 16, bold=True)
        warn_text = font_warn.render("⚠ NON RECYCLABLE", True, YELLOW)
        surface.blit(warn_text, (rect.x, rect.y - 18))


# =============================================================================
# CLASS : TrashCan  (the character controlled by the player)
# =============================================================================
class TrashCan:
    """
    The trash can is the player's "character".
    It moves horizontally at the bottom of the screen.
    """

    WIDTH  = 90   # Width of the trash can
    HEIGHT  = 70   # Height of the trash can
    SPEED  = 7    # Pixels moved per frame when a key is pressed

    def __init__(self):
        """
        Places the trash can in the center at the bottom of the screen.
        """
        self.x = WIDTH  // 2 - self.WIDTH // 2  # Centered horizontally
        self.y = HEIGHT  - self.HEIGHT - 20        # 20px from the bottom of the screen
        self.font = pygame.font.SysFont("Segoe UI Emoji", 52)

    def move(self, direction):
        """
        Moves the trash can left or right.

        Paramètre :
            direction (int) : -1 for left, +1 for right
        """
        self.x += direction * self.SPEED

        # Prevents the trash can from going off-screen (blocks at the edges)
        self.x = max(0, min(self.x, WIDTH - self.WIDTH))

    def get_rect(self):
        """
        Returns the collision rectangle of the trash can.
        """
        return pygame.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)

    def draw(self, surface):
        """
        Draws the trash can: a gray rectangle with the ♻ symbol on it.
        """
        rect = self.get_rect()

        # Trash can body (dark green)
        pygame.draw.rect(surface, (50, 130, 80), rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, rect, 2, border_radius=8)

        # Lid (top strip)
        lid = pygame.Rect(self.x - 5, self.y, self.WIDTH + 10, 14)
        pygame.draw.rect(surface, (70, 170, 100), lid, border_radius=5)
        pygame.draw.rect(surface, WHITE, lid, 2, border_radius=5)

        # Recycling symbol in the center
        text = self.font.render("♻", True, WHITE)
        tx = rect.centerx - text.get_width()  // 2
        ty = rect.centery - text.get_height() // 2 + 5
        surface.blit(text, (tx, ty))


# =============================================================================
# CLASS : Particle  (small visual effect when catching a piece of trash)
# =============================================================================
class Particle:
    """
    Small colored dots that appear when a piece of trash is caught.
    They move upwards and gradually disappear (explosion effect).
    """

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        # Random speed in all directions
        self.vx = random.uniform(-3, 3)   # Horizontal speed
        self.vy = random.uniform(-5, -1)  # Vertical speed (upwards)
        self.lifetime = random.randint(20, 40)  # Lifespan in frames
        self.radius = random.randint(3, 7)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2       # Slight gravity on particles
        self.lifetime -= 1

    def is_dead(self):
        return self.lifetime <= 0

    def draw(self, surface):
        # Progressive transparency: the particle fades as it ages
        alpha = int(255 * (self.lifetime / 40))
        alpha = max(0, min(255, alpha))
        color = (*self.color, alpha)

        # Temporary surface to manage transparency
        surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (self.radius, self.radius), self.radius)
        surface.blit(surf, (int(self.x) - self.radius, int(self.y) - self.radius))


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def draw_background(surface):
    """
    Draws the gradient background of the game (top to bottom).
    """
    # Simple vertical gradient: draws horizontal lines
    for i in range(HEIGHT):
        ratio = i / HEIGHT  # 0.0 at the top, 1.0 at the bottom
        r = int(20  + ratio * 10)
        g = int(20  + ratio * 10)
        b = int(45  + ratio * 20)
        pygame.draw.line(surface, (r, g, b), (0, i), (WIDTH, i))


def draw_hud(surface, score, best_score, level, time_left, font, font_small):
    """
    HUD = Heads-Up Display : the information displayed permanently on the screen.
    Displays the score, best score, time and current level.
    """
    # --- Score ---
    couleur_score = GREEN if score >= 0 else RED
    text_score = font.render(f"Score : {score}/10", True, couleur_score)
    surface.blit(text_score, (15, 15))

    # --- Best score ---
    text_best = font_small.render(f"Best : {best_score}", True, LIGHT_GRAY)
    surface.blit(text_best, (15, 60))

    # --- Level (speed) ---
    text_level = font_small.render(f"Level {level}", True, YELLOW)
    surface.blit(text_level, (WIDTH - text_level.get_width() - 15, 15))

    # --- Remaining time ---
    seconds = max(0, time_left // FPS)
    couleur_temps = GREEN if seconds > 10 else RED
    text_time = font.render(f"{seconds}s", True, couleur_temps)
    surface.blit(text_time, (WIDTH // 2 - text_time.get_width() // 2, 15))

    # --- Separation line ---
    pygame.draw.line(surface, (60, 60, 90), (0, 80), (WIDTH, 80), 2)


def start_screen(surface, font_title, font, font_small):
    """
    Displays the game's start screen and waits for the player to press Space.
    Returns True if the player wants to play, False if they close the window.
    """
    waiting = True
    blink_counter = 0  # Counter to make the text "Press Space" blink

    while waiting:
        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False  # The player closed the window
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True  # The player wants to start

        # --- Drawing the start screen ---
        draw_background(surface)

        # Main title
        title = font_title.render("TRASH SORTING GAME", True, YELLOW)
        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 130))

        # Subtitle
        subtitle = font.render("Catch the trash with your trash can!", True, WHITE)
        surface.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 220))

        # Instructions
        instructions = [
            "< > or Q / D  :  move the trash can",
            "Score +1 if caught  |  -1 if missed",
            "Objective : Reach 10 points in 30 seconds !",
            "⚠ Avoid NON-RECYCLABLE objects : -3 points !",
            "The game stops immediately if your score drops below 0!",
        ]
        for i, ligne in enumerate(instructions):
            txt = font_small.render(ligne, True, LIGHT_GRAY)
            surface.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 310 + i * 35))

        # List of trash (text preview)
        noms = "  |  ".join(d["name"] for d in TRASH_LIST)
        txt_noms = font_small.render(noms, True, LIGHT_GRAY)
        surface.blit(txt_noms, (WIDTH // 2 - txt_noms.get_width() // 2, 430))

        # Blinking text
        blink_counter += 1
        if (blink_counter // 30) % 2 == 0:  # Alternates every 30 frames
            text_space = font.render(">> Press SPACE to play <<", True, GREEN)
            surface.blit(text_space, (WIDTH // 2 - text_space.get_width() // 2, 520))

        pygame.display.flip()  # Updates the display
        clock.tick(FPS)

    return False


def game_over_screen(surface, score, best_score, font_title, font, font_small):
    """
    Displays the game over screen.
    Returns True if the player wants to play again, False to quit.
    """
    waiting = True
    victory = (score >= 10)

    btn_replay = pygame.Rect(WIDTH // 2 - 120, 420, 240, 50)
    btn_map = pygame.Rect(WIDTH // 2 - 120, 490, 240, 50)

    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_r:
                    return True   # Play again
                if event.key == pygame.K_ESCAPE:
                    return False  # Quit
                if event.key == pygame.K_m and victory:
                    pygame.quit()
                    sys.exit(42)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_replay.collidepoint(event.pos):
                    return True
                if victory and btn_map.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit(42)

        draw_background(surface)

        if victory:
            title = font_title.render("VICTORY !", True, GREEN)
            msg = font_small.render("Objective reached (10 pts minimum) !", True, WHITE)
        else:
            title = font_title.render("GAME OVER", True, RED)
            msg = font_small.render("Objective : 10 pts. You didn't make it!", True, WHITE)

        surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 130))
        surface.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 200))

        # --- Final score ---
        text_score = font.render(f"Your score : {score}", True, WHITE)
        surface.blit(text_score, (WIDTH // 2 - text_score.get_width() // 2, 260))

        # --- Best score ---
        couleur_best = YELLOW if score >= best_score else LIGHT_GRAY
        text_best = font.render(f"Best score : {best_score}", True, couleur_best)
        surface.blit(text_best, (WIDTH // 2 - text_best.get_width() // 2, 310))

        if score >= best_score and score > 0:
            text_record = font_small.render("*** New record ! ***", True, YELLOW)
            surface.blit(text_record, (WIDTH // 2 - text_record.get_width() // 2, 360))

        # --- Buttons ---
        pygame.draw.rect(surface, GREEN, btn_replay, border_radius=8)
        pygame.draw.rect(surface, WHITE, btn_replay, 2, border_radius=8)
        text_rep = font_small.render("> PLAY AGAIN <", True, BLACK)
        surface.blit(text_rep, text_rep.get_rect(center=btn_replay.center))

        if victory:
            pygame.draw.rect(surface, SKY_BLUE, btn_map, border_radius=8)
            pygame.draw.rect(surface, WHITE, btn_map, 2, border_radius=8)
            text_map = font_small.render("> WORLD MAP <", True, BLACK)
            surface.blit(text_map, text_map.get_rect(center=btn_map.center))
        else:
            text_hint = font_small.render("(Reach 10 pts to quit this level)", True, LIGHT_GRAY)
            surface.blit(text_hint, text_hint.get_rect(center=(WIDTH//2, 515)))

        pygame.display.flip()
        clock.tick(FPS)

    return False


# =============================================================================
# MAIN GAME LOOP
# =============================================================================

def play(best_score, font_title, font, font_small):
    """
    Launches a complete game.
    Returns the final score of the game.
    """

    # --- Creation of game objects ---
    trash_can  = TrashCan()
    trashes   = []    # List of trash currently falling
    particles = []   # List of visual effect particles

    # --- Game variables ---
    score        = 0
    base_speed = 3.0    # Initial falling speed of trash
    level       = 1      # Level displayed (increases with score)
    time_left = 30 * FPS # 30 seconds of game

    # Delay between each trash appearance (in frames)
    spawn_delay     = 90   # One trash every 90 frames (= 1.5s at 60fps)
    spawn_counter  = 0    # Counter that increments each frame

    # Floating texts ("+1" or "-1" that appear briefly)
    floating_texts = []  # List of {text, x, y, color, duration}

    in_game = True

    # =========================================================================
    # GAME LOOP (runs 60 times per second)
    # =========================================================================
    while in_game:

        # --- 1. EVENT HANDLING (keyboard, window close…) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # --- 2. READING PRESSED KEYS ---
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]  or keys[pygame.K_q]:
            trash_can.move(-1)   # Move left
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            trash_can.move(+1)   # Move right

        # --- 3. GAME LOGIC ---

        # Calculate level based on score (every 10 points = +1 level)
        level       = 1 + max(0, score) // 10
        speed      = base_speed + (level - 1) * 0.8  # Speed increases with level
        current_delay = max(40, spawn_delay - (level - 1) * 8)  # Delay also decreases

        # Spawn a new trash every X frames
        # 15% chance of being a NON-recyclable object (penalty -3)
        spawn_counter += 1
        if spawn_counter >= current_delay:
            if random.random() < NON_RECYCLABLE_RATE:
                trashes.append(ToxicTrash(speed))  # Object to avoid!
            else:
                trashes.append(Trash(speed))         # Normal recyclable trash
            spawn_counter = 0                     # Reset the counter

        # Update each trash
        rect_trash_can = trash_can.get_rect()  # Get the trash can's rectangle once

        for trash in trashes[:]:  # Iterate over a copy to allow removal during iteration
            trash.update()

            # Collision check: does the trash touch the trash can?
            if trash.get_rect().colliderect(rect_trash_can):
                if trash.toxic:
                    # Non-recyclable object caught: -3 points!
                    score -= 3
                    for _ in range(20):
                        particles.append(Particle(trash.x + Trash.SIZE // 2,
                                                    trash.y + Trash.SIZE // 2,
                                                    RED))
                    floating_texts.append({"text": "-3 ☢", "x": trash.x, "y": trash.y,
                                             "color": RED, "lifetime": 60})
                else:
                    # Recyclable trash caught: +1 point
                    score += 1
                    for _ in range(15):
                        particles.append(Particle(trash.x + Trash.SIZE // 2,
                                                    trash.y + Trash.SIZE // 2,
                                                    trash.info["color"]))
                    floating_texts.append({"text": "+1", "x": trash.x, "y": trash.y,
                                             "color": GREEN, "lifetime": 45})
                trashes.remove(trash)  # Remove the trash (caught)

            # Did the trash miss (exit from the bottom)?
            elif trash.is_out():
                if not trash.toxic:
                    # Only missed recyclable trash loses 1 point
                    score -= 1
                    floating_texts.append({"text": "-1", "x": trash.x, "y": HEIGHT - 80,
                                             "color": RED, "lifetime": 45})
                # A toxic object exiting from the bottom = nothing (the player avoided it!)
                trashes.remove(trash)

        # Update particles
        for p in particles[:]:
            p.update()
            if p.is_dead():
                particles.remove(p)

        # Update floating texts
        for t in floating_texts[:]:
            t["y"] -= 1       # Text moves up
            t["lifetime"] -= 1
            if t["lifetime"] <= 0:
                floating_texts.remove(t)

        time_left -= 1
        if time_left <= 0:
            in_game = False

        # Game over condition: score less than 0 (toxic object caught)
        if score < 0:
            in_game = False

        # --- 4. DRAWING ---
        draw_background(screen)

        # Draw trash
        for trash in trashes:
            trash.draw(screen)

        # Draw particles
        for p in particles:
            p.draw(screen)

        # Draw trash can
        trash_can.draw(screen)

        # Draw floating texts (+1 / -1)
        for t in floating_texts:
            alpha = min(255, t["lifetime"] * 6)
            surf_txt = font.render(t["text"], True, t["color"])
            screen.blit(surf_txt, (t["x"], t["y"]))

        # Draw HUD (score, level…)
        draw_hud(screen, score, best_score, level, time_left, font, font_small)

        # Update screen
        pygame.display.flip()

        # Limit to 60 frames per second
        clock.tick(FPS)

    return score  # Return final score


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================

def main():
    """
    Main function: manages welcome, game, and game over screens.
    """
    # --- Loading fonts ---
    font_title  = pygame.font.SysFont("Arial", 52, bold=True)
    font        = pygame.font.SysFont("Arial", 28, bold=True)
    font_small = pygame.font.SysFont("Arial", 20)

    best_score = 0  # Memorizes the best score of the session

    # --- Main program loop (welcome → game → game over → restart) ---
    running = True
    while running:

        # 1. Welcome screen
        if not start_screen(screen, font_title, font, font_small):
            break  # The player closed the window

        # 2. Start the game
        score = play(best_score, font_title, font, font_small)

        # Update the best score
        if score > best_score:
            best_score = score

        # 3. Game over screen
        if not game_over_screen(screen, score, best_score, font_title, font, font_small):
            break  # The player wants to quit

    # --- Clean shutdown of pygame ---
    pygame.quit()
    sys.exit()


# This block runs only if we launch this file directly
# (not if we import it into another Python file)
if __name__ == "__main__":
    main()