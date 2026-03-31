import pygame
import random

# On utilise les dimensions de ton projet principal
WIDTH, HEIGHT = 900, 600


class EcoBeach:  # J'ai gardé le nom EcoHome pour que ton menu fonctionne
    def __init__(self, manager):
        self.manager = manager
        self.police = pygame.font.SysFont(None, 36)
        self.grande_police = pygame.font.SysFont(None, 50)

        # Couleurs
        self.noir = (0, 0, 0)
        self.blanc = (255, 255, 255)

        # Chronomètre et Score
        self.score = 0
        self.temps_max = 30
        self.temps_depart = pygame.time.get_ticks()
        self.temps_restant = self.temps_max

        # Configuration du lancement
        self.banc_x = 120
        self.banc_y = 330
        self.dechets = []  # Liste de listes : [x, y, taille, vx, vy, gravite, type]

        # Timer personnalisé pour le lancement des déchets
        self.LANCER_DECHET = pygame.USEREVENT + 2  # +2 pour ne pas entrer en conflit avec d'autres jeux
        pygame.time.set_timer(self.LANCER_DECHET, 1200)

        self.game_over = False

    def creer_dechet(self):
        x = self.banc_x + 110
        y = self.banc_y - 10
        taille = random.randint(25, 35)
        vx = random.randint(4, 7)
        vy = random.randint(-8, -5)
        gravite = 0.3
        type_dechet = random.randint(1, 3)  # 1 bouteille, 2 canette, 3 papier
        return [x, y, taille, vx, vy, gravite, type_dechet]

    def handle_events(self, events):
        for event in events:
            # Événement de lancement automatique
            if event.type == self.LANCER_DECHET and not self.game_over:
                self.dechets.append(self.creer_dechet())

            # Gestion du clic
            if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over:
                souris_x, souris_y = pygame.mouse.get_pos()
                self.cliquer_dechet(souris_x, souris_y)

    def cliquer_dechet(self, souris_x, souris_y):
        # On parcourt la liste à l'envers pour supprimer sans bug
        for i in range(len(self.dechets) - 1, -1, -1):
            d = self.dechets[i]
            x, y, taille = d[0], d[1], d[2]

            if x <= souris_x <= x + taille and y <= souris_y <= y + taille:
                self.dechets.pop(i)
                self.score += 1
                break

    def update(self):
        if self.game_over:
            return

        # Calcul du temps restant
        temps_actuel = pygame.time.get_ticks()
        self.temps_restant = self.temps_max - (temps_actuel - self.temps_depart) // 1000

        if self.temps_restant <= 0:
            self.temps_restant = 0
            self.game_over = True

        # Mise à jour de la physique des déchets
        for d in self.dechets:
            d[0] += d[3]  # Mise à jour X (vx)
            d[1] += d[4]  # Mise à jour Y (vy)
            d[4] += d[5]  # Gravité appliquée à vy

            # Collision avec le sol
            sol = 470
            if d[1] >= sol:
                d[1] = sol
                d[3] = 0  # S'arrête d'avancer
                d[4] = 0  # S'arrête de tomber

    def draw(self, screen):
        screen.fill((135, 206, 235))  # Bleu ciel

        # Dessin du sol (la plage)
        pygame.draw.rect(screen, (238, 214, 175), (0, 480, WIDTH, 120))

        # Dessin du banc
        pygame.draw.rect(screen, (139, 69, 19), (self.banc_x, self.banc_y, 150, 40))

        # Dessin des déchets
        for d in self.dechets:
            # Couleur simplifiée selon le type
            couleur = (50, 50, 200) if d[6] == 1 else (200, 50, 50)
            pygame.draw.rect(screen, couleur, (d[0], d[1], d[2], d[2]))
            pygame.draw.rect(screen, self.noir, (d[0], d[1], d[2], d[2]), 1)  # Contour

        # Affichage Score et Temps
        texte_score = self.police.render(f"Score : {self.score}", True, self.noir)
        texte_temps = self.police.render(f"Temps : {self.temps_restant}", True, self.noir)
        screen.blit(texte_score, (20, 20))
        screen.blit(texte_temps, (20, 60))

        # Écran de fin
        if self.game_over:
            pygame.draw.rect(screen, self.noir, (WIDTH // 2 - 230, HEIGHT // 2 - 30, 460, 60))
            texte_fin = self.grande_police.render(f"Fin du jeu ! Score : {self.score}", True, self.blanc)
            screen.blit(texte_fin, (WIDTH // 2 - 200, HEIGHT // 2 - 15))


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("EcoBeach")
    clock = pygame.time.Clock()

    # Dummy manager (since EcoBeach expects one)
    class DummyManager:
        pass

    game = EcoBeach(DummyManager())

    running = True
    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        game.handle_events(events)
        game.update()
        game.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()