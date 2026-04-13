"""
world_map.py — Menu de niveaux Earth Map
Carte de la Terre scrollable avec personnage animé (Z/Q/S/D)
et 5 balises rouges qui lancent chaque mini-jeu.
"""

import pygame
import sys
import os
import subprocess
import math

# ─────────────────────────────────────────────────────────────
#  CHEMINS
# ─────────────────────────────────────────────────────────────
HERE       = os.path.dirname(os.path.abspath(__file__))
ASSETS     = os.path.join(HERE, "assets", "hero")
CHAR_ORIG  = os.path.join(HERE, "games", "Save the fish", "assets", "char")

# ─────────────────────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────────────────────
WIN_W, WIN_H = 1280, 720
MAP_COLS, MAP_ROWS = 60, 40
TILE_SIZE = 32
MAP_W = MAP_COLS * TILE_SIZE   # 1920
MAP_H = MAP_ROWS * TILE_SIZE   # 1280
FPS   = 60

# Couleurs palette (dessin procédural de la carte)
C_SPACE     = (10,  10,  30)
C_OCEAN     = (40, 100, 180)
C_OCEAN2    = (55, 120, 200)
C_BORDER    = (30,  80, 150)
C_LAND      = (80, 160,  60)
C_LAND2     = (100,180,  75)
C_FOREST    = (40, 110,  40)
C_ICE       = (210,235,255)
C_CLOUD     = (220,230,240)
C_BEACON    = (220,  30,  30)
C_BEACON_HL = (255, 100, 100)
C_WHITE     = (255, 255, 255)
C_YELLOW    = (255, 215,   0)
C_BLACK     = ( 20,  20,  20)
C_HUD_BG    = ( 10,   5,  20, 170)
C_SHADOW    = (  0,   0,   0,  80)

# ─────────────────────────────────────────────────────────────
#  DONNÉES TMX — couche 0 (terre=202/249, espace=76)
# ─────────────────────────────────────────────────────────────
LAYER0_RAW = """76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,249,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,249,249,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,76,76,
76,76,76,76,76,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,76,76,76,76,76,
76,76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,
76,76,76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,76,76,
76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,
76,76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,76,
76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,
76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,
76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,
76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,
76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,
76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,
76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,
76,76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,76,
76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,
76,76,76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,76,76,76,76,
76,76,76,76,76,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,
76,76,76,76,76,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,76,76,76,76,76,
76,76,76,76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,249,249,249,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,202,249,249,249,249,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,249,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,
76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76,76"""

def parse_layer(raw):
    grid = []
    for line in raw.strip().split('\n'):
        row = [int(x.strip()) for x in line.strip().rstrip(',').split(',') if x.strip()]
        if row:
            grid.append(row)
    return grid

LAYER0 = parse_layer(LAYER0_RAW)


# ─────────────────────────────────────────────────────────────
#  BALISES — 5 jeux
# ─────────────────────────────────────────────────────────────
BEACONS = [
    {
        "name":   "Save the Fish",
        "tile":   (30, 33),        # Sud-bas centre
        "color":  (220, 30,  30),
        "script": os.path.join(HERE, "games", "Save the fish", "icemeltingfct.py"),
        "key":    "ENTER",
    },
    {
        "name":   "Sauvons la Plage",
        "tile":   (12, 20),        # Ouest
        "color":  (220, 30,  30),
        "script": os.path.join(HERE, "games", "beachgame", "beachgame.py"),
        "key":    "ENTER",
    },
    {
        "name":   "Cuisine Verte",
        "tile":   (48, 20),        # Est
        "color":  (220, 30,  30),
        "script": os.path.join(HERE, "games", "kitchen_game_file", "kitchen_game.py"),
        "key":    "ENTER",
    },
    {
        "name":   "Éco-Basket",
        "tile":   (30, 7),         # Nord
        "color":  (220, 30,  30),
        "script": os.path.join(HERE, "games", "Basket-dechet", "Eco Basket.py"),
        "key":    "ENTER",
    },
    {
        "name":   "Tri des Déchets",
        "tile":   (22, 29),        # Sud-Ouest
        "color":  (220, 30,  30),
        "script": os.path.join(HERE, "games", "tri-dechet", "game_ethan.py"),
        "key":    "ENTER",
    },
]

# Convertir tuiles → pixels (centre de la tuile)
for b in BEACONS:
    col, row = b["tile"]
    b["px"] = col * TILE_SIZE + TILE_SIZE // 2
    b["py"] = row * TILE_SIZE + TILE_SIZE // 2


# ─────────────────────────────────────────────────────────────
#  GÉNÉRATION PROCÉDURALE DE LA CARTE
# ─────────────────────────────────────────────────────────────
def build_map_surface():
    """Dessine la carte Terre en procédural à partir des données TMX."""
    surf = pygame.Surface((MAP_W, MAP_H))

    # ── Fond espace étoilé ─────────────────────────────────
    surf.fill(C_SPACE)
    import random as _r
    rng = _r.Random(42)
    for _ in range(800):
        sx = rng.randint(0, MAP_W - 1)
        sy = rng.randint(0, MAP_H - 1)
        if LAYER0[sy // TILE_SIZE][sx // TILE_SIZE] == 76:
            b = rng.randint(100, 255)
            r2 = rng.randint(1, 2)
            pygame.draw.circle(surf, (b, b, b), (sx, sy), r2)

    # ── Tuiles de la carte ─────────────────────────────────
    for row in range(MAP_ROWS):
        for col in range(MAP_COLS):
            tid = LAYER0[row][col]
            rx  = col * TILE_SIZE
            ry  = row * TILE_SIZE

            if tid == 76:
                # espace — déjà dessiné
                pass
            elif tid == 249:
                # Bordure/côte de la Terre
                pygame.draw.rect(surf, C_BORDER,  (rx, ry, TILE_SIZE, TILE_SIZE))
                pygame.draw.rect(surf, C_OCEAN2,  (rx+2, ry+2, TILE_SIZE-4, TILE_SIZE-4))
            elif tid == 202:
                # Continent
                # Variation de couleur selon position (continents)
                nx = (col - 30) / 20
                ny = (row - 20) / 15
                r2 = nx*nx + ny*ny
                if r2 < 0.3:
                    col_c = C_LAND2
                elif r2 < 0.8:
                    col_c = C_LAND
                else:
                    col_c = C_OCEAN2
                pygame.draw.rect(surf, col_c, (rx, ry, TILE_SIZE, TILE_SIZE))
                # Petite grille subtile
                pygame.draw.rect(surf, (col_c[0]-8, col_c[1]-8, col_c[2]-8),
                                 (rx, ry, TILE_SIZE, TILE_SIZE), 1)

    # ── Zones spéciales (forêts, glaces, océans) ───────────
    # Océans intérieurs simulés (zones bleues sur la carte)
    ocean_zones = [
        (15, 8,  8, 8),   # Nord-Ouest
        (38, 5,  6, 5),   # Nord-Est haut
        (42, 12, 5, 6),   # Est milieu
        (16, 28, 7, 5),   # Sud-Ouest
        (38, 28, 8, 6),   # Sud-Est
    ]
    for (oc, or2, ow, oh) in ocean_zones:
        for dr in range(oh):
            for dc in range(ow):
                r2, c2 = or2 + dr, oc + dc
                if 0 <= r2 < MAP_ROWS and 0 <= c2 < MAP_COLS:
                    if LAYER0[r2][c2] == 202:
                        rx2, ry2 = c2 * TILE_SIZE, r2 * TILE_SIZE
                        pygame.draw.rect(surf, C_OCEAN2,
                                         (rx2, ry2, TILE_SIZE, TILE_SIZE))

    # Forêts (zones vertes foncées)
    forest_zones = [
        (20, 12, 5, 4),
        (30, 14, 4, 5),
        (25, 22, 6, 4),
        (40, 16, 5, 5),
        (14, 24, 4, 4),
    ]
    for (fc, fr, fw, fh) in forest_zones:
        for dr in range(fh):
            for dc in range(fw):
                r2, c2 = fr + dr, fc + dc
                if 0 <= r2 < MAP_ROWS and 0 <= c2 < MAP_COLS:
                    if LAYER0[r2][c2] == 202:
                        rx2, ry2 = c2 * TILE_SIZE, r2 * TILE_SIZE
                        pygame.draw.rect(surf, C_FOREST,
                                         (rx2, ry2, TILE_SIZE, TILE_SIZE))
                        # Dessiner un petit arbre
                        tx2 = rx2 + TILE_SIZE // 2
                        ty2 = ry2 + TILE_SIZE // 2
                        pygame.draw.polygon(surf, (30, 90, 30),
                                            [(tx2, ty2-9), (tx2-7, ty2+5), (tx2+7, ty2+5)])

    # Glaces polaires (Nord et Sud)
    for col in range(12, 48):
        for row in [3, 4, 35, 36]:
            if 0 <= row < MAP_ROWS and LAYER0[row][col] in (202, 249):
                pygame.draw.rect(surf, C_ICE,
                                 (col*TILE_SIZE, row*TILE_SIZE, TILE_SIZE, TILE_SIZE))

    # ── Nuages décoratifs ──────────────────────────────────
    cloud_pos = [(250,60),(500,40),(800,80),(1100,50),(1400,70),
                 (300,120),(700,100),(1200,130),(1600,90),(1800,110),
                 (150,200),(600,180),(1000,210),(1500,190)]
    for cx2, cy2 in cloud_pos:
        for dx, dy, rr in [(-20, 0, 18), (0, -10, 15), (18, 2, 14), (0, 8, 12)]:
            s2 = pygame.Surface((rr*2, rr*2), pygame.SRCALPHA)
            pygame.draw.circle(s2, (220, 230, 240, 120), (rr, rr), rr)
            surf.blit(s2, (cx2+dx-rr, cy2+dy-rr))

    return surf


# ─────────────────────────────────────────────────────────────
#  CHARGEMENT DES SPRITES HÉROS
# ─────────────────────────────────────────────────────────────
HERO_SIZE = (48, 48)

def load_hero_sprites():
    """Charge les 4 directions × N frames du héros."""
    dirs = {
        "east":  "walk_east",
        "west":  "walk_west",
        "north": "walk_north",
        "south": "walk_south",
    }
    sprites = {}
    for direction, folder in dirs.items():
        path = os.path.join(ASSETS, folder)
        frames = []
        if os.path.isdir(path):
            files = sorted(f for f in os.listdir(path) if f.endswith(".png"))
            for f in files:
                try:
                    img = pygame.image.load(os.path.join(path, f)).convert_alpha()
                    img = pygame.transform.scale(img, HERO_SIZE)
                    frames.append(img)
                except Exception:
                    pass
        if not frames:
            # Fallback : carré coloré animé
            for i in range(4):
                s2 = pygame.Surface(HERO_SIZE, pygame.SRCALPHA)
                c = (50+i*30, 180, 80)
                pygame.draw.rect(s2, c, (4, 8, 40, 36), border_radius=6)
                pygame.draw.circle(s2, (255, 220, 160), (24, 8), 10)
                frames.append(s2)
        sprites[direction] = frames
    return sprites

def make_idle_sprite():
    """Sprite statique quand le héros est immobile."""
    s2 = pygame.Surface(HERO_SIZE, pygame.SRCALPHA)
    pygame.draw.rect(s2, (50, 180, 80),   (4,  8, 40, 36), border_radius=6)
    pygame.draw.circle(s2, (255, 220, 160), (24,  8), 10)
    return s2


# ─────────────────────────────────────────────────────────────
#  CLASSE HÉROS
# ─────────────────────────────────────────────────────────────
class Hero:
    SPEED = 3

    def __init__(self, x, y, sprites):
        self.x, self.y = float(x), float(y)
        self.sprites   = sprites
        self.direction = "south"
        self.frame     = 0
        self.frame_timer = 0
        self.FRAME_DELAY = 8  # frames avant changement de sprite
        self.moving = False

    def update(self, keys):
        dx = dy = 0
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx =  self.SPEED
        if keys[pygame.K_q] or keys[pygame.K_LEFT]:  dx = -self.SPEED
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy =  self.SPEED
        if keys[pygame.K_z] or keys[pygame.K_UP]:    dy = -self.SPEED

        if dx != 0 and dy != 0:
            dx = int(dx * 0.707)
            dy = int(dy * 0.707)

        self.moving = (dx != 0 or dy != 0)

        # Mise à jour direction
        if   dx > 0: self.direction = "east"
        elif dx < 0: self.direction = "west"
        elif dy > 0: self.direction = "south"
        elif dy < 0: self.direction = "north"

        # Contraindre à la zone de la Terre
        new_x = max(TILE_SIZE, min(MAP_W - TILE_SIZE, self.x + dx))
        new_y = max(TILE_SIZE, min(MAP_H - TILE_SIZE, self.y + dy))

        tile_col = int(new_x) // TILE_SIZE
        tile_row = int(new_y) // TILE_SIZE

        # Autoriser le mouvement seulement sur la terre ou la bordure
        if 0 <= tile_row < MAP_ROWS and 0 <= tile_col < MAP_COLS:
            tid = LAYER0[tile_row][tile_col]
            if tid in (202, 249):
                self.x, self.y = new_x, new_y

        # Animation
        if self.moving:
            self.frame_timer += 1
            if self.frame_timer >= self.FRAME_DELAY:
                self.frame_timer = 0
                frames = self.sprites[self.direction]
                self.frame = (self.frame + 1) % len(frames)
        else:
            self.frame = 0
            self.frame_timer = 0

    def get_sprite(self):
        frames = self.sprites[self.direction]
        return frames[self.frame % len(frames)]

    def rect(self):
        w, h = HERO_SIZE
        return pygame.Rect(int(self.x) - w//2, int(self.y) - h//2, w, h)


# ─────────────────────────────────────────────────────────────
#  DESSIN DES BALISES
# ─────────────────────────────────────────────────────────────
def draw_beacon(surf, bx, by, tick, active=False):
    """Dessine une balise rouge animée."""
    pulse = 0.5 + 0.5 * math.sin(tick * 0.08)

    # Halo pulsant
    halo_r = int(22 + 8 * pulse)
    halo_s = pygame.Surface((halo_r*2, halo_r*2), pygame.SRCALPHA)
    pygame.draw.circle(halo_s, (220, 50, 50, int(80 * pulse)),
                       (halo_r, halo_r), halo_r)
    surf.blit(halo_s, (bx - halo_r, by - halo_r))

    # Corps principal
    col = (255, 120, 120) if active else (220, 30, 30)
    pygame.draw.circle(surf, col, (bx, by), 14)
    pygame.draw.circle(surf, (255, 200, 200), (bx, by), 14, 2)

    # Icône exclamation
    font = pygame.font.SysFont("arial", 16, bold=True)
    txt  = font.render("!", True, C_WHITE)
    surf.blit(txt, (bx - txt.get_width()//2, by - txt.get_height()//2))


def draw_beacon_label(surf, bx, by, name, font):
    """Étiquette du nom du jeu au-dessus de la balise."""
    txt  = font.render(name, True, C_WHITE)
    bg_w = txt.get_width() + 16
    bg_h = txt.get_height() + 8
    bg   = pygame.Surface((bg_w, bg_h), pygame.SRCALPHA)
    pygame.draw.rect(bg, (10, 5, 20, 190), (0, 0, bg_w, bg_h), border_radius=6)
    pygame.draw.rect(bg, (220, 30, 30, 180), (0, 0, bg_w, bg_h), 2, border_radius=6)
    surf.blit(bg,  (bx - bg_w//2, by - 38))
    surf.blit(txt, (bx - txt.get_width()//2, by - 35))


# ─────────────────────────────────────────────────────────────
#  ÉCRAN DE TRANSITION AVANT LANCEMENT
# ─────────────────────────────────────────────────────────────
def launch_transition(screen, beacon, font_big, font_med):
    """Affiche un écran de compte à rebours avant de lancer le jeu."""
    clock = pygame.time.Clock()
    for count in range(3, 0, -1):
        for _ in range(60):
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()

            screen.fill((10, 5, 20))
            # Titre du jeu
            t1 = font_big.render(beacon["name"], True, C_YELLOW)
            screen.blit(t1, t1.get_rect(center=(WIN_W//2, WIN_H//2 - 60)))
            # Compte à rebours
            t2 = font_big.render(str(count), True, (220, 50, 50))
            screen.blit(t2, t2.get_rect(center=(WIN_W//2, WIN_H//2 + 20)))
            t3 = font_med.render("Lancement...", True, (180, 180, 180))
            screen.blit(t3, t3.get_rect(center=(WIN_W//2, WIN_H//2 + 80)))

            pygame.display.flip()
            clock.tick(60)


def launch_game(beacon, screen, font_big, font_med):
    """Lance le mini-jeu dans un subprocess et attend la fin."""
    launch_transition(screen, beacon, font_big, font_med)

    script = beacon["script"]
    if not os.path.isfile(script):
        # Jeu non trouvé — afficher un message
        show_error(screen, f"Fichier introuvable :\n{script}", font_med)
        return

    # Lancer le jeu dans le même répertoire que son script
    script_dir = os.path.dirname(script)
    try:
        proc = subprocess.Popen(
            [sys.executable, script],
            cwd=script_dir
        )
        # Pendant que le jeu tourne, on attend en affichant un écran d'attente
        waiting_clock = pygame.time.Clock()
        while proc.poll() is None:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    proc.terminate()
                    pygame.quit(); sys.exit()
            screen.fill((10, 5, 20))
            t = font_med.render(f"{beacon['name']} en cours...", True, (180, 180, 180))
            t2 = font_med.render("Ferme le jeu pour revenir à la carte.", True, (120, 120, 120))
            screen.blit(t,  t.get_rect(center=(WIN_W//2, WIN_H//2 - 20)))
            screen.blit(t2, t2.get_rect(center=(WIN_W//2, WIN_H//2 + 20)))
            pygame.display.flip()
            waiting_clock.tick(10)
    except Exception as e:
        show_error(screen, str(e), font_med)


def show_error(screen, msg, font):
    clock = pygame.time.Clock()
    waiting = True
    while waiting:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN: waiting = False
        screen.fill((30, 0, 0))
        for i, line in enumerate(msg.split('\n')):
            t = font.render(line, True, (255, 100, 100))
            screen.blit(t, t.get_rect(center=(WIN_W//2, WIN_H//2 - 30 + i*35)))
        t2 = font.render("Appuie sur une touche pour continuer", True, (200, 200, 200))
        screen.blit(t2, t2.get_rect(center=(WIN_W//2, WIN_H//2 + 80)))
        pygame.display.flip()
        clock.tick(30)


# ─────────────────────────────────────────────────────────────
#  BOUCLE PRINCIPALE
# ─────────────────────────────────────────────────────────────
def run_world_map():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Earth — Sélection des niveaux")
    clock = pygame.time.Clock()

    font_big  = pygame.font.SysFont("arial", 42, bold=True)
    font_med  = pygame.font.SysFont("arial", 22)
    font_sm   = pygame.font.SysFont("arial", 16)
    font_hud  = pygame.font.SysFont("arial", 18, bold=True)

    # Construction de la surface de carte (une seule fois)
    print("Génération de la carte...")
    map_surf = build_map_surface()
    print("Carte générée.")

    # Chargement des sprites
    sprites = load_hero_sprites()

    # Spawn du héros au centre de la Terre
    hero = Hero(MAP_W // 2, MAP_H // 2, sprites)

    # Caméra
    cam_x = int(hero.x - WIN_W // 2)
    cam_y = int(hero.y - WIN_H // 2)

    tick      = 0
    near_beacon = None   # balise la plus proche

    PROXIMITY = 40       # distance en pixels pour activer une balise

    while True:
        # ── Événements ──────────────────────────────────────
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if near_beacon is not None:
                        launch_game(near_beacon, screen, font_big, font_med)

        # ── Logique ─────────────────────────────────────────
        keys = pygame.key.get_pressed()
        hero.update(keys)
        tick += 1

        # Caméra douce centrée sur le héros
        target_cx = int(hero.x - WIN_W // 2)
        target_cy = int(hero.y - WIN_H // 2)
        cam_x += (target_cx - cam_x) // 6
        cam_y += (target_cy - cam_y) // 6
        cam_x = max(0, min(MAP_W - WIN_W, cam_x))
        cam_y = max(0, min(MAP_H - WIN_H, cam_y))

        # Balise proche ?
        near_beacon = None
        min_dist    = PROXIMITY
        for b in BEACONS:
            dist = math.hypot(hero.x - b["px"], hero.y - b["py"])
            if dist < min_dist:
                min_dist    = dist
                near_beacon = b

        # ── Rendu ───────────────────────────────────────────
        # 1. Carte
        screen.blit(map_surf, (0, 0), (cam_x, cam_y, WIN_W, WIN_H))

        # 2. Balises
        for b in BEACONS:
            sx = b["px"] - cam_x
            sy = b["py"] - cam_y
            if -50 < sx < WIN_W + 50 and -50 < sy < WIN_H + 50:
                is_near = (b is near_beacon)
                draw_beacon(screen, sx, sy, tick, active=is_near)
                if is_near or math.hypot(hero.x - b["px"], hero.y - b["py"]) < 120:
                    draw_beacon_label(screen, sx, sy, b["name"], font_sm)

        # 3. Ombre héros
        shad = pygame.Surface((36, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shad, (0, 0, 0, 70), (0, 0, 36, 12))
        screen.blit(shad, (int(hero.x) - cam_x - 18, int(hero.y) - cam_y + 18))

        # 4. Héros
        spr = hero.get_sprite()
        screen.blit(spr, (int(hero.x) - cam_x - HERO_SIZE[0]//2,
                           int(hero.y) - cam_y - HERO_SIZE[1]//2))

        # 5. HUD en haut
        hud = pygame.Surface((WIN_W, 38), pygame.SRCALPHA)
        hud.fill((10, 5, 20, 170))
        screen.blit(hud, (0, 0))
        pygame.draw.line(screen, (255, 140, 50), (0, 38), (WIN_W, 38), 1)
        title_t = font_hud.render("EARTH — Choisis ton niveau", True, (255, 215, 0))
        screen.blit(title_t, (WIN_W//2 - title_t.get_width()//2, 8))
        esc_t = font_sm.render("[ECHAP] Quitter", True, (180, 180, 180))
        screen.blit(esc_t, (WIN_W - esc_t.get_width() - 12, 12))

        # 6. Message "Appuie sur ENTRÉE" si balise proche
        if near_beacon:
            msg_bg = pygame.Surface((420, 44), pygame.SRCALPHA)
            pygame.draw.rect(msg_bg, (10, 5, 20, 200), (0, 0, 420, 44), border_radius=8)
            pygame.draw.rect(msg_bg, (220, 30, 30, 180), (0, 0, 420, 44), 2, border_radius=8)
            screen.blit(msg_bg, (WIN_W//2 - 210, WIN_H - 60))
            m1 = font_med.render(f"[ENTRÉE]  →  {near_beacon['name']}", True, C_WHITE)
            screen.blit(m1, (WIN_W//2 - m1.get_width()//2, WIN_H - 52))

        # 7. Mini-carte (coin bas-droite)
        draw_minimap(screen, hero, cam_x, cam_y)

        pygame.display.flip()
        clock.tick(FPS)


# ─────────────────────────────────────────────────────────────
#  MINI-CARTE
# ─────────────────────────────────────────────────────────────
MINI_W, MINI_H = 160, 110
MINI_SCALE_X   = MINI_W / MAP_W
MINI_SCALE_Y   = MINI_H / MAP_H

_minimap_cache = None

def build_minimap():
    global _minimap_cache
    ms = pygame.Surface((MINI_W, MINI_H))
    ms.fill((10, 10, 30))
    for row in range(MAP_ROWS):
        for col in range(MAP_COLS):
            tid = LAYER0[row][col]
            if tid == 202:
                col_c = C_LAND
            elif tid == 249:
                col_c = C_BORDER
            else:
                col_c = C_SPACE
            mx2 = int(col * MINI_SCALE_X)
            my2 = int(row * MINI_SCALE_Y)
            ms.set_at((min(mx2, MINI_W-1), min(my2, MINI_H-1)), col_c)
    _minimap_cache = ms

def draw_minimap(screen, hero, cam_x, cam_y):
    global _minimap_cache
    if _minimap_cache is None:
        build_minimap()

    px2, py2 = WIN_W - MINI_W - 12, WIN_H - MINI_H - 12

    # Fond
    bg = pygame.Surface((MINI_W + 4, MINI_H + 4), pygame.SRCALPHA)
    pygame.draw.rect(bg, (10, 5, 20, 200), (0, 0, MINI_W+4, MINI_H+4), border_radius=4)
    screen.blit(bg, (px2 - 2, py2 - 2))
    screen.blit(_minimap_cache, (px2, py2))
    pygame.draw.rect(screen, (255, 140, 50), (px2, py2, MINI_W, MINI_H), 1)

    # Balises
    for b in BEACONS:
        bx2 = px2 + int(b["px"] * MINI_SCALE_X)
        by2 = py2 + int(b["py"] * MINI_SCALE_Y)
        pygame.draw.circle(screen, (220, 30, 30), (bx2, by2), 3)

    # Héros
    hx = px2 + int(hero.x * MINI_SCALE_X)
    hy = py2 + int(hero.y * MINI_SCALE_Y)
    pygame.draw.circle(screen, C_YELLOW, (hx, hy), 4)

    # Viewport
    vx = px2 + int(cam_x * MINI_SCALE_X)
    vy = py2 + int(cam_y * MINI_SCALE_Y)
    vw = int(WIN_W * MINI_SCALE_X)
    vh = int(WIN_H * MINI_SCALE_Y)
    pygame.draw.rect(screen, (255, 255, 255, 120), (vx, vy, vw, vh), 1)


# ─────────────────────────────────────────────────────────────
#  POINT D'ENTRÉE
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    run_world_map()