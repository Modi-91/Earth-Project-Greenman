"""
bins.py — Poubelles, déchets et décor de la déchèterie
Tout est dessiné en pur pygame.draw (aucune image externe).
"""

import pygame
import math
from settings import *


# ═══════════════════════════════════════════════════════════════
#  POUBELLE — une poubelle de tri colorée
# ═══════════════════════════════════════════════════════════════
class Poubelle:
    """Représente une poubelle de tri avec sa couleur et son nom."""

    def __init__(self, nom, couleur, cx):
        self.nom = nom
        self.couleur = couleur
        self.cx = cx                      # centre horizontal
        self.x = cx - POUBELLE_W // 2     # coin gauche
        self.y = POUBELLE_Y
        self.w = POUBELLE_W
        self.h = POUBELLE_H
        self.flash = 0                    # brillance temporaire (bonne réponse)

    def dessiner(self, surface):
        """Dessiner la poubelle complète sur la surface."""
        x, y, w, h = self.x, self.y, self.w, self.h
        couleur = self.couleur
        couleur_claire = tuple(min(255, v + 45) for v in couleur)
        couleur_foncee = tuple(max(0, v - 35) for v in couleur)

        # --- Ombre au sol ---
        pygame.draw.ellipse(surface, (0, 0, 0, 40),
                            (x - 4, y + h - 6, w + 8, 14))

        # --- Corps (forme trapèze) ---
        corps = [(x + 6, y + 18), (x + w - 6, y + 18),
                 (x + w + 2, y + h), (x - 2, y + h)]
        pygame.draw.polygon(surface, couleur, corps)          # remplissage
        pygame.draw.polygon(surface, couleur_foncee, corps, 2)  # contour

        # --- Reflet vertical (bande claire à gauche) ---
        reflet = [(x + 10, y + 22), (x + 22, y + 22),
                  (x + 20, y + h - 4), (x + 6, y + h - 4)]
        pygame.draw.polygon(surface, couleur_claire, reflet)

        # --- Couvercle ---
        pygame.draw.rect(surface, couleur_foncee,
                         (x - 2, y + 10, w + 4, 11), border_radius=3)

        # --- Poignée du couvercle ---
        pygame.draw.rect(surface, GRIS,
                         (x + w // 2 - 10, y + 5, 20, 8), border_radius=4)

        # --- Ouverture ovale ---
        pygame.draw.ellipse(surface, (0, 0, 0),
                            (x + w // 4, y + 12, w // 2, 7))

        # --- Symbole recyclage (cercle + 3 points) ---
        centre_x = x + w // 2
        centre_y = y + h // 2 + 8
        pygame.draw.circle(surface, BLANC, (centre_x, centre_y), 14, 2)
        for angle in [0, 120, 240]:
            rad = math.radians(angle)
            px = centre_x + int(14 * math.cos(rad))
            py = centre_y + int(14 * math.sin(rad))
            pygame.draw.circle(surface, BLANC, (px, py), 3)

        # --- Étiquette avec le nom ---
        font = pygame.font.SysFont("arial", 13, bold=True)
        texte = font.render(self.nom, True, BLANC)
        rect = texte.get_rect(center=(x + w // 2, y + h + 16))
        pygame.draw.rect(surface, couleur, rect.inflate(12, 6),
                         border_radius=6)
        surface.blit(texte, rect)

        # --- Flash de brillance (feedback positif) ---
        if self.flash > 0:
            s = pygame.Surface((w + 20, h + 20), pygame.SRCALPHA)
            pygame.draw.rect(s, (255, 255, 255, int(self.flash)),
                             (0, 0, w + 20, h + 20), border_radius=8)
            surface.blit(s, (x - 10, y + 5))
            self.flash = max(0, self.flash - 4)

    def contient(self, px, py):
        """Le point (px, py) tombe-t-il dans la zone de la poubelle ?
        Une marge de 30px est ajoutée (tolérance pour enfants)."""
        marge = 30
        return (self.x - marge <= px <= self.x + self.w + marge and
                self.y - 10 <= py <= self.y + self.h + 30)


# ═══════════════════════════════════════════════════════════════
#  DESSIN DES 10 DÉCHETS DU QUOTIDIEN
#  Chaque objet est dessiné en vectoriel, reconnaissable.
# ═══════════════════════════════════════════════════════════════

def dessiner_dechet(surface, nom, x, y, echelle=1.0):
    """Dessine l'objet 'nom' centré en (x, y) à l'échelle donnée."""
    cx, cy = int(x), int(y)

    def r(valeur):
        """Appliquer l'échelle à une dimension."""
        return max(1, int(valeur * echelle))

    # --- Poubelle jaune (recyclable) ---

    if nom == "Bouteille plastique":
        # Corps bleu transparent
        pygame.draw.rect(surface, (90, 175, 255),
                         (cx-r(11), cy-r(22), r(22), r(44)), border_radius=r(7))
        # Bouchon blanc
        pygame.draw.rect(surface, BLANC,
                         (cx-r(5), cy-r(30), r(10), r(10)), border_radius=r(3))
        # Reflet
        pygame.draw.line(surface, (170, 215, 255),
                         (cx-r(5), cy-r(14)), (cx-r(5), cy+r(14)), r(2))
        # Étiquette
        pygame.draw.rect(surface, (200, 225, 255),
                         (cx-r(8), cy-r(4), r(16), r(10)), border_radius=r(2))

    elif nom == "Canette alu":
        # Corps rouge
        pygame.draw.rect(surface, ROUGE,
                         (cx-r(10), cy-r(20), r(20), r(40)), border_radius=r(6))
        # Dessus gris
        pygame.draw.rect(surface, GRIS,
                         (cx-r(10), cy-r(20), r(20), r(7)), border_radius=r(3))
        # Languette
        pygame.draw.ellipse(surface, GRIS_F,
                            (cx-r(4), cy-r(22), r(8), r(5)))
        # Ligne déco
        pygame.draw.line(surface, (255, 120, 120),
                         (cx-r(7), cy+r(2)), (cx+r(7), cy+r(2)), r(2))

    elif nom == "Journal":
        # Feuille de papier
        pygame.draw.rect(surface, (240, 235, 220),
                         (cx-r(20), cy-r(15), r(40), r(30)))
        # Titre en gras
        pygame.draw.rect(surface, NOIR,
                         (cx-r(16), cy-r(12), r(32), r(5)))
        # Lignes de texte
        for i in range(4):
            yy = cy - r(4) + r(i * 6)
            pygame.draw.line(surface, GRIS_F,
                             (cx-r(16), yy), (cx+r(16), yy), 1)
        # Bordure
        pygame.draw.rect(surface, GRIS_F,
                         (cx-r(20), cy-r(15), r(40), r(30)), 1)

    elif nom == "Carton de lait":
        # Corps blanc
        pygame.draw.rect(surface, BLANC,
                         (cx-r(12), cy-r(22), r(24), r(42)), border_radius=r(3))
        # Toit triangulaire
        toit = [(cx-r(12), cy-r(22)), (cx, cy-r(30)), (cx+r(12), cy-r(22))]
        pygame.draw.polygon(surface, (230, 230, 240), toit)
        # Logo bleu
        pygame.draw.rect(surface, BLEU,
                         (cx-r(9), cy-r(8), r(18), r(14)), border_radius=r(2))
        # Contour
        pygame.draw.rect(surface, GRIS,
                         (cx-r(12), cy-r(22), r(24), r(42)), 1, border_radius=r(3))

    # --- Poubelle marron (organique) ---

    elif nom == "Trognon de pomme":
        # Corps brun
        pygame.draw.ellipse(surface, (175, 140, 80),
                            (cx-r(9), cy-r(16), r(18), r(32)))
        # Tige
        pygame.draw.line(surface, MARRON_F,
                         (cx, cy-r(16)), (cx+r(3), cy-r(24)), r(2))
        # Petite feuille
        pygame.draw.ellipse(surface, VERT_BIN,
                            (cx+r(2), cy-r(26), r(9), r(5)))
        # Pépins
        for dy in [0, r(6)]:
            pygame.draw.circle(surface, MARRON_F, (cx-r(2), cy + dy), r(2))

    elif nom == "Peau de banane":
        # Peau étalée (partie basse)
        pygame.draw.ellipse(surface, (235, 210, 50),
                            (cx-r(20), cy-r(7), r(40), r(14)))
        # Partie verticale pelée
        pygame.draw.ellipse(surface, (225, 200, 40),
                            (cx-r(6), cy-r(20), r(12), r(22)))
        # Taches brunes
        pygame.draw.circle(surface, (150, 125, 20), (cx+r(8), cy), r(2))
        pygame.draw.circle(surface, (150, 125, 20), (cx-r(8), cy+r(2)), r(2))

    # --- Poubelle verte (verre) ---

    elif nom == "Bouteille en verre":
        # Corps vert
        pygame.draw.rect(surface, (95, 175, 95),
                         (cx-r(11), cy-r(18), r(22), r(36)), border_radius=r(5))
        # Goulot
        pygame.draw.rect(surface, (75, 155, 75),
                         (cx-r(5), cy-r(28), r(10), r(12)), border_radius=r(3))
        # Reflet
        pygame.draw.line(surface, (155, 225, 155),
                         (cx-r(6), cy-r(10)), (cx-r(6), cy+r(12)), r(2))
        # Étiquette blanche
        pygame.draw.rect(surface, BLANC,
                         (cx-r(8), cy-r(2), r(16), r(9)), border_radius=r(2))

    elif nom == "Bocal en verre":
        # Corps transparent bleuté
        pygame.draw.rect(surface, (175, 215, 200),
                         (cx-r(14), cy-r(14), r(28), r(30)), border_radius=r(4))
        # Couvercle doré
        pygame.draw.rect(surface, (195, 170, 55),
                         (cx-r(14), cy-r(18), r(28), r(7)), border_radius=r(2))
        # Reflet
        pygame.draw.rect(surface, (215, 240, 230),
                         (cx-r(10), cy-r(10), r(4), r(22)))

    # --- Poubelle noire (non-recyclable) ---

    elif nom == "Ampoule grillée":
        # Globe jaune pâle
        pygame.draw.circle(surface, (255, 255, 215), (cx, cy-r(6)), r(14))
        # Contour du globe
        pygame.draw.circle(surface, (225, 225, 195), (cx, cy-r(6)), r(14), r(2))
        # Culot métallique
        pygame.draw.rect(surface, GRIS,
                         (cx-r(6), cy+r(7), r(12), r(12)), border_radius=r(2))
        # Filament intérieur
        pygame.draw.lines(surface, ORANGE, False,
                          [(cx-r(3), cy+r(4)), (cx, cy-r(10)),
                           (cx+r(3), cy+r(4))], 1)

    elif nom == "Sac plastique":
        # Forme froissée irrégulière
        points = [(cx, cy-r(20)), (cx+r(16), cy-r(6)),
                  (cx+r(12), cy+r(16)), (cx-r(11), cy+r(13)),
                  (cx-r(16), cy-r(2))]
        pygame.draw.polygon(surface, (215, 215, 225), points)
        pygame.draw.polygon(surface, GRIS, points, r(2))
        # Anses du sac
        pygame.draw.arc(surface, GRIS,
                        (cx-r(8), cy-r(24), r(16), r(10)),
                        0, math.pi, r(2))


# ═══════════════════════════════════════════════════════════════
#  DÉCOR — environnement complet de la déchèterie
# ═══════════════════════════════════════════════════════════════

def dessiner_environnement(surface):
    """Dessine le fond complet : ciel, sol, grillage, arbres, panneau."""

    # --- Ciel dégradé (bleu clair → bleu foncé) ---
    for i in range(HAUTEUR // 2):
        t = i / (HAUTEUR // 2)
        rouge = int(135 + 60 * t)
        vert = int(200 - 30 * t)
        bleu = int(245 - 40 * t)
        pygame.draw.line(surface, (rouge, vert, bleu),
                         (0, i), (LARGEUR, i))

    # --- Nuages (3 groupes d'ellipses blanches) ---
    for nx, ny in [(150, 50), (500, 35), (820, 65)]:
        for dx, dy, rx, ry in [(-20, 0, 35, 18),
                                (15, -5, 30, 16),
                                (0, 8, 25, 13)]:
            pygame.draw.ellipse(surface, BLANC,
                                (nx + dx, ny + dy, rx, ry))

    # --- Sol (terre beige avec lignes de perspective) ---
    pygame.draw.rect(surface, SOL,
                     (0, HAUTEUR // 2 + 20, LARGEUR, HAUTEUR))
    pygame.draw.rect(surface, BEIGE,
                     (0, HAUTEUR // 2 + 20, LARGEUR, 30))
    for i in range(5):
        yy = HAUTEUR // 2 + 55 + i * 45
        pygame.draw.line(surface, (180, 165, 125),
                         (80 + i * 15, yy), (LARGEUR - 80 - i * 15, yy), 1)

    # --- Grillage du fond ---
    gy = HAUTEUR // 2 - 20
    # Fond gris du grillage
    pygame.draw.rect(surface, (160, 160, 160), (0, gy, LARGEUR, 45))
    pygame.draw.rect(surface, (140, 140, 140), (0, gy, LARGEUR, 45), 2)
    # Barreaux verticaux
    for gx in range(0, LARGEUR, 18):
        pygame.draw.line(surface, (140, 140, 140),
                         (gx, gy), (gx, gy + 45), 1)
    # Fils horizontaux
    for dy in range(0, 45, 12):
        pygame.draw.line(surface, (140, 140, 140),
                         (0, gy + dy), (LARGEUR, gy + dy), 1)
    # Poteaux de soutien
    for px in [0, 200, 450, 700, LARGEUR - 2]:
        pygame.draw.rect(surface, GRIS_F, (px, gy - 10, 6, 60))

    # --- Arbres en arrière-plan ---
    for tx, hauteur_tronc in [(60, 80), (940, 70), (480, 55)]:
        # Tronc
        pygame.draw.rect(surface, BOIS,
                         (tx, gy - hauteur_tronc, 10, hauteur_tronc))
        # Feuillage (2 cercles superposés)
        pygame.draw.circle(surface, VERT_ARBRE,
                           (tx + 5, gy - hauteur_tronc), 28)
        pygame.draw.circle(surface, (65, 150, 60),
                           (tx + 5, gy - hauteur_tronc - 5), 20)

    # --- Panneau "DÉCHÈTERIE" ---
    # Poteau
    pygame.draw.rect(surface, BOIS, (25, gy - 55, 8, 55))
    # Plaque
    pygame.draw.rect(surface, BLANC,
                     (5, gy - 75, 120, 30), border_radius=4)
    pygame.draw.rect(surface, VERT_BIN,
                     (5, gy - 75, 120, 30), 2, border_radius=4)
    # Texte
    font = pygame.font.SysFont("arial", 14, bold=True)
    surface.blit(font.render("DÉCHÈTERIE", True, VERT_BIN), (15, gy - 70))

    # --- Cônes de signalisation ---
    for cone_x in [LARGEUR // 2 - 180, LARGEUR // 2 + 180]:
        # Triangle orange
        pygame.draw.polygon(surface, ORANGE,
                            [(cone_x, HAUTEUR - 80),
                             (cone_x - 8, HAUTEUR - 50),
                             (cone_x + 8, HAUTEUR - 50)])
        # Base noire
        pygame.draw.rect(surface, NOIR,
                         (cone_x - 10, HAUTEUR - 52, 20, 5))