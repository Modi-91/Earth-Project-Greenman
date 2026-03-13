import pygame
import random

# Configuration
WIDTH, HEIGHT = 800, 600


class WindClean:
    def __init__(self, manager):
        self.manager = manager
        self.font = pygame.font.SysFont("Arial", 28, bold=True)

        # Le joueur (L'enfant avec un filet)
        self.player_rect = pygame.Rect(WIDTH // 2, HEIGHT - 80, 60, 80)

        # Les déchets
        self.wastes = []

        # Paramètres du vent
        self.wind_force = 2.0
        self.timer = 0

        # Score et état de l'environnement
        self.caught = 0
        self.missed = 0
        self.max_missed = 10
        self.bg_color = [150, 200, 150]  # Vert herbe au début

    def handle_events(self, events):
        # On définit la vitesse de déplacement
        player_speed = 8
        keys = pygame.key.get_pressed()

        # Déplacement Horizontal (Gauche / Droite)
        if keys[pygame.K_LEFT] and self.player_rect.left > 0:
            self.player_rect.x -= player_speed
        if keys[pygame.K_RIGHT] and self.player_rect.right < WIDTH:
            self.player_rect.x += player_speed

        # Déplacement Vertical (Haut / Bas) - SANS LIMITES
        if keys[pygame.K_UP] and self.player_rect.top > 0:
            self.player_rect.y -= player_speed
        if keys[pygame.K_DOWN] and self.player_rect.bottom < HEIGHT:
            self.player_rect.y += player_speed

    def update(self):
        # Difficulté progressive : le vent augmente
        self.wind_force += 0.001

        # Apparition des déchets
        if random.random() < 0.04:
            # On les fait apparaître en haut à gauche pour qu'ils traversent avec le vent
            x_start = random.randint(0, WIDTH // 2)
            self.wastes.append({
                "rect": pygame.Rect(x_start, -20, 25, 25),
                "speed_y": random.uniform(2, 5)
            })

        # Mise à jour des déchets
        for waste in self.wastes[:]:
            # Physique : Gravité + Vent
            waste["rect"].y += waste["speed_y"]
            waste["rect"].x += self.wind_force

            # Collision avec le joueur
            if waste["rect"].colliderect(self.player_rect):
                self.wastes.remove(waste)
                self.caught += 1

            # Déchet perdu (sort de l'écran)
            elif waste["rect"].y > HEIGHT or waste["rect"].x > WIDTH:
                self.wastes.remove(waste)
                self.missed += 1
                # L'herbe jaunit/devient grise à chaque déchet manqué
                if self.bg_color[0] < 180: self.bg_color[0] += 5  # Plus de rouge
                if self.bg_color[1] > 100: self.bg_color[1] -= 5  # Moins de vert
                if self.bg_color[2] < 180: self.bg_color[2] += 5  # Plus de bleu

    def draw(self, screen):
        # Couleur de fond dynamique selon la pollution
        screen.fill(tuple(self.bg_color))

        # Dessin du joueur (Filet)
        pygame.draw.rect(screen, (0, 0, 150), self.player_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), self.player_rect, 2, border_radius=10)

        # Dessin des déchets
        for waste in self.wastes:
            pygame.draw.rect(screen, (200, 200, 200), waste["rect"])
            pygame.draw.rect(screen, (0, 0, 0), waste["rect"], 1)

        # UI
        txt_wind = self.font.render(f"Force du vent : {self.wind_force:.1f}", True, (50, 50, 50))
        txt_score = self.font.render(f"Ramassés : {self.caught} | Ratés : {self.missed}", True, (0, 0, 0))

        screen.blit(txt_wind, (20, 20))
        screen.blit(txt_score, (20, 60))

        if self.missed >= self.max_missed:
            over_txt = self.font.render("Trop de pollution ! La nature a jauni...", True, (150, 0, 0))
            screen.blit(over_txt, (WIDTH // 2 - 200, HEIGHT // 2))