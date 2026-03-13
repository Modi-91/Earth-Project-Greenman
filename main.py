import pygame
import random
import sys
from games.game1 import EcoCatch
from games.game2 import EcoBeach
from games.game3.mainBASKET import BasketTri
from games.game4 import WindClean

# --- CONFIGURATION GLOBALE ---
WIDTH, HEIGHT = 800, 600
FPS = 60

# Couleurs
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
RED = (200, 0, 0)
BLUE = (0, 0, 255)
GREY = (100, 100, 100)


# --- CLASSES DE STRUCTURE ---

class GameManager:
    """Gère le passage entre le menu et les jeux."""

    def __init__(self):
        self.state = "MENU"
        self.current_game = None

    def change_state(self, new_state, game_instance=None):
        self.state = new_state
        self.current_game = game_instance


class MiniGame:
    """Classe parente pour tous les mini-jeux."""

    def __init__(self, manager):
        self.manager = manager

    def handle_events(self, events): pass

    def update(self): pass

    def draw(self, screen): pass


# --- MINI-JEU 1 : ECO-CATCH ---

class EcoCatch(MiniGame):
    def __init__(self, manager):
        super().__init__(manager)
        self.basket = pygame.Rect(WIDTH // 2 - 50, HEIGHT - 60, 100, 50)
        self.items = []
        self.score = 0
        self.speed = 5
        self.font = pygame.font.SysFont(None, 36)

    def handle_events(self, events):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.basket.left > 0:
            self.basket.x -= 8
        if keys[pygame.K_RIGHT] and self.basket.right < WIDTH:
            self.basket.x += 8

    def update(self):
        # Créer de nouveaux objets aléatoirement
        if random.random() < 0.03:
            obj = pygame.Rect(random.randint(0, WIDTH - 30), -30, 30, 30)
            self.items.append(obj)

        # Faire tomber les objets
        for obj in self.items[:]:
            obj.y += self.speed
            if obj.colliderect(self.basket):
                self.items.remove(obj)
                self.score += 1
                self.speed += 0.1  # Difficulté progressive
            elif obj.y > HEIGHT:
                self.items.remove(obj)
                self.score -= 1

    def draw(self, screen):
        screen.fill((200, 230, 255))  # Ciel bleu clair
        pygame.draw.rect(screen, BLACK, self.basket)  # La poubelle
        for obj in self.items:
            pygame.draw.ellipse(screen, RED, obj)  # Les déchets

        score_txt = self.font.render(f"Score: {self.score}", True, BLACK)
        screen.blit(score_txt, (10, 10))
        hint_txt = self.font.render("ECHAP pour Menu", True, GREY)
        screen.blit(hint_txt, (WIDTH - 220, 10))


# --- CLASSES MENU ET MAIN ---

class Menu:
    def __init__(self, manager):
        self.manager = manager
        self.font_title = pygame.font.SysFont(None, 72)
        self.font_options = pygame.font.SysFont(None, 48)
        self.options = ["1. Eco-Catch", "2. Eco-Beach", "3. Basket-Tri", "4. Wind-Clean"]

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    self.manager.change_state("GAME", EcoCatch(self.manager))
                elif event.key == pygame.K_2:
                    self.manager.change_state("GAME", EcoBeach(self.manager))
                elif event.key == pygame.K_3:
                    self.manager.change_state("GAME", BasketTri(self.manager))
                elif event.key == pygame.K_4:
                    self.manager.change_state("GAME", WindClean(self.manager))
                elif event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

    def draw(self, screen):
        screen.fill(GREEN)
        title = self.font_title.render("Eco-Games", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        for i, opt in enumerate(self.options):
            txt = self.font_options.render(opt, True, WHITE)
            screen.blit(txt, (150, 250 + i * 60))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Greenman Eco-Project")
    clock = pygame.time.Clock()

    manager = GameManager()
    menu = Menu(manager)

    while True:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                manager.change_state("MENU")

        if manager.state == "MENU":
            menu.handle_events(events)
            menu.draw(screen)
        elif manager.state == "GAME":
            manager.current_game.handle_events(events)
            manager.current_game.update()
            manager.current_game.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()