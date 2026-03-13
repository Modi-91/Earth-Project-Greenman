import pygame
import random

# On récupère les dimensions depuis le projet principal si besoin,
# ou on les définit par défaut ici.
WIDTH, HEIGHT = 800, 600


class EcoCatch:
    def __init__(self, manager):
        self.manager = manager

        # Poubelle (Joueur)
        self.basket_w, self.basket_h = 100, 60
        self.basket = pygame.Rect(WIDTH // 2 - self.basket_w // 2, HEIGHT - 70, self.basket_w, self.basket_h)
        self.basket_color = (100, 100, 100)  # Gris

        # Objets qui tombent
        self.items = []
        self.spawn_timer = 0

        # Statistiques
        self.score = 0
        self.speed = 4
        self.font = pygame.font.SysFont("Arial", 30, bold=True)

    def handle_events(self, events):
        # Déplacement avec les touches fléchées
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.basket.left > 0:
            self.basket.x -= 10
        if keys[pygame.K_RIGHT] and self.basket.right < WIDTH:
            self.basket.x += 10

    def update(self):
        # Apparition aléatoire des objets
        self.spawn_timer += 1
        if self.spawn_timer > 40:  # Un objet toutes les 40 frames environ
            x_pos = random.randint(0, WIDTH - 30)
            # Chaque objet est un dictionnaire avec un Rect et une couleur
            new_item = {
                "rect": pygame.Rect(x_pos, -30, 30, 30),
                "color": random.choice([(255, 0, 0), (0, 255, 0), (255, 255, 0)])  # Rouge, Vert ou Jaune
            }
            self.items.append(new_item)
            self.spawn_timer = 0

        # Mise à jour de la position des objets
        for item in self.items[:]:
            item["rect"].y += self.speed

            # Collision avec la poubelle
            if item["rect"].colliderect(self.basket):
                self.items.remove(item)
                self.score += 1
                self.speed += 0.1  # Augmente la difficulté à chaque fois !

            # Sortie de l'écran (Déchet perdu)
            elif item["rect"].y > HEIGHT:
                self.items.remove(item)
                self.score -= 1

    def draw(self, screen):
        # Fond (Ciel)
        screen.fill((135, 206, 235))

        # Dessin de la poubelle
        pygame.draw.rect(screen, self.basket_color, self.basket, border_radius=5)
        pygame.draw.rect(screen, (50, 50, 50), self.basket, 3, border_radius=5)  # Contour

        # Dessin des objets
        for item in self.items:
            pygame.draw.ellipse(screen, item["color"], item["rect"])

        # Affichage du score
        score_surface = self.font.render(f"Déchets ramassés : {self.score}", True, (255, 255, 255))
        screen.blit(score_surface, (20, 20))

        # Petite aide
        help_txt = self.font.render("ESC pour quitter", True, (50, 50, 50))
        screen.blit(help_txt, (WIDTH - 200, 20))