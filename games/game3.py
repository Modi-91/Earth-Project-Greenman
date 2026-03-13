import pygame
import math

# Configuration
WIDTH, HEIGHT = 800, 600


class BasketTri:
    def __init__(self, manager):
        self.manager = manager
        self.font = pygame.font.SysFont("Arial", 25, bold=True)

        # État du déchet
        self.reset_waste()

        # Paramètres de tir
        self.angle = 45  # Degrés
        self.power = 50  # Puissance de 1 à 100
        self.is_shooting = False
        self.time = 0

        # Poubelles (Cibles)
        # Chaque poubelle est un Rect avec une couleur et un nom
        self.bins = [
            {"rect": pygame.Rect(500, 450, 80, 100), "color": (255, 215, 0), "type": "Jaune"},  # Plastique
            {"rect": pygame.Rect(650, 450, 80, 100), "color": (34, 139, 34), "type": "Vert"}  # Verre
        ]

        self.score = 0
        self.message = "Règle l'angle avec HAUT/BAS et tire avec ESPACE !"

    def reset_waste(self):
        """Remet le déchet au point de départ."""
        self.waste_pos = [100, 500]
        self.start_pos = [100, 500]
        self.is_shooting = False
        self.time = 0

    def handle_events(self, events):
        keys = pygame.key.get_pressed()

        if not self.is_shooting:
            # Réglage de l'angle
            if keys[pygame.K_UP] and self.angle < 90:
                self.angle += 2
            if keys[pygame.K_DOWN] and self.angle > 0:
                self.angle -= 2
            # Réglage de la puissance
            if keys[pygame.K_RIGHT] and self.power < 100:
                self.power += 1
            if keys[pygame.K_LEFT] and self.power > 10:
                self.power -= 1
            # Tirer
            if keys[pygame.K_SPACE]:
                self.is_shooting = True

    def update(self):
        if self.is_shooting:
            self.time += 0.2

            # Formules de physique (Trajectoire parabolique)
            # rad = angle en radians
            rad = math.radians(self.angle)

            # X = vitesse_horizontale * temps
            # Y = vitesse_verticale * temps - (0.5 * gravité * temps^2)
            v_x = self.power * math.cos(rad) * 0.2
            v_y = self.power * math.sin(rad) * 0.2

            self.waste_pos[0] = self.start_pos[0] + (v_x * self.time * 10)
            self.waste_pos[1] = self.start_pos[1] - (v_y * self.time * 10 - 0.5 * 9.8 * (self.time ** 2))

            # Vérification des collisions avec les poubelles
            waste_rect = pygame.Rect(self.waste_pos[0], self.waste_pos[1], 20, 20)
            for b in self.bins:
                if waste_rect.colliderect(b["rect"]):
                    self.score += 10
                    self.message = f"Bien visé ! Dans la poubelle {b['type']} !"
                    self.reset_waste()
                    break

            # Si le déchet sort de l'écran
            if self.waste_pos[1] > HEIGHT or self.waste_pos[0] > WIDTH:
                self.message = "Raté ! Réessaie."
                self.reset_waste()

    def draw(self, screen):
        screen.fill((220, 240, 255))  # Fond ciel

        # Dessin du sol
        pygame.draw.rect(screen, (100, 100, 100), (0, 550, WIDTH, 50))

        # Dessin des poubelles
        for b in self.bins:
            pygame.draw.rect(screen, b["color"], b["rect"])
            pygame.draw.rect(screen, (0, 0, 0), b["rect"], 2)  # Bordure
            label = self.font.render(b["type"], True, (0, 0, 0))
            screen.blit(label, (b["rect"].x + 5, b["rect"].y - 30))

        # Dessin du déchet
        pygame.draw.circle(screen, (139, 69, 19), (int(self.waste_pos[0]), int(self.waste_pos[1])), 10)

        # Dessin de la ligne de visée (quand on ne tire pas)
        if not self.is_shooting:
            # On calcule la fin du trait rouge (la visée)
            # Vérifie bien qu'il y a bien ".power" après "self" à la fin de ces deux lignes :
            target_x = self.waste_pos[0] + math.cos(math.radians(self.angle)) * self.power
            target_y = self.waste_pos[1] - math.sin(math.radians(self.angle)) * self.power

            pygame.draw.line(screen, (255, 0, 0), (self.waste_pos[0], self.waste_pos[1]), (target_x, target_y), 2)
            # ---------------------------------------------

            # UI (Le reste du code pour afficher le score...)
        txt_score = self.font.render(f"Points: {self.score}", True, (0, 0, 0))
