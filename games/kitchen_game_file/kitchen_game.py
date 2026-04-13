import pygame
import sys
import random
import math
import time

pygame.init()
pygame.mixer.init()

W, H = 1280, 720
FPS = 60

GBC_BLACK   = (8,   8,   8)
GBC_DARK    = (24,  24,  40)
GBC_WHITE   = (248, 248, 248)
GBC_LGRAY   = (176, 176, 176)
GBC_GRAY    = (104, 104, 104)
GBC_WALL_K  = (248, 224, 152)
GBC_WALL_K2 = (216, 184, 104)
GBC_FLOOR_K = (88,  56,  24)
GBC_FLOOR_K2= (120, 80,  40)
GBC_WALL_S  = (152, 200, 248)
GBC_WALL_S2 = (104, 152, 216)
GBC_FLOOR_S = (200, 152, 88)
GBC_FLOOR_S2= (232, 184, 120)
GBC_RED     = (232, 32,  32)
GBC_LRED    = (248, 128, 128)
GBC_GREEN   = (56,  192, 56)
GBC_LGREEN  = (128, 240, 128)
GBC_YELLOW  = (248, 216, 0)
GBC_LYELLOW = (248, 240, 128)
GBC_BLUE    = (40,  112, 248)
GBC_LBLUE   = (128, 192, 255)
GBC_CYAN    = (56,  216, 216)
GBC_ORANGE  = (248, 128, 0)
GBC_LORNG   = (248, 192, 80)
GBC_PURPLE  = (176, 56,  248)
GBC_BROWN   = (136, 72,  24)
GBC_LBROWN  = (192, 120, 56)
GBC_SILVER  = (192, 200, 216)
GBC_LSILVER = (224, 232, 248)
GBC_STEEL   = (96,  112, 136)

def _pf(size, bold=True):
    for name in ["Press Start 2P", "Courier New", "Courier", "monospace"]:
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except Exception:
            pass
    return pygame.font.SysFont(None, size, bold=bold)

FONT_BIG   = _pf(36, True)
FONT_MED   = _pf(22, True)
FONT_SMALL = _pf(16, True)
FONT_TINY  = _pf(13, True)

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("GREENMAN – Sauve la Planete !")
clock = pygame.time.Clock()

try:
    TABLEAU_IMG = pygame.image.load(r"C:\Users\larsb\Desktop\laitère.jpg")
    TABLEAU_IMG = pygame.transform.scale(TABLEAU_IMG, (134, 124))
    print("Laitière chargée OK")
except Exception as e:
    print("Erreur laitière :", e)
    TABLEAU_IMG = None

try:
    TABLEAU_IMG2 = pygame.image.load(r"C:\Users\larsb\Desktop\tungtung.jpg")
    TABLEAU_IMG2 = pygame.transform.scale(TABLEAU_IMG2, (134, 124))
    print("TungTung chargé OK")
except Exception as e:
    print("Erreur TungTung :", e)
    TABLEAU_IMG2 = None

# ── CHARGEMENT DES IMAGES DE RECYCLAGE ─────────────────────────────────────
try:
    # L'utilisation de .convert_alpha() permet de garder la transparence des PNG
    IMG_DECHET_PAPIER = pygame.image.load(r"C:\Users\larsb\Desktop\dechet_papier.jpg").convert_alpha()
    IMG_DECHET_PAPIER = pygame.transform.scale(IMG_DECHET_PAPIER, (40, 40)) # Taille de la collision

    IMG_DECHET_PLASTIQUE = pygame.image.load(r"C:\Users\larsb\Desktop\dechet_plastique.jpg").convert_alpha()
    IMG_DECHET_PLASTIQUE = pygame.transform.scale(IMG_DECHET_PLASTIQUE, (40, 40))

    IMG_POUBELLE_PAPIER = pygame.image.load(r"C:\Users\larsb\Desktop\poubelle_jaune.jpg").convert_alpha()
    IMG_POUBELLE_PAPIER = pygame.transform.scale(IMG_POUBELLE_PAPIER, (56, 64))

    IMG_POUBELLE_PLASTIQUE = pygame.image.load(r"C:\Users\larsb\Desktop\poubelle_bleue.jpg").convert_alpha()
    IMG_POUBELLE_PLASTIQUE = pygame.transform.scale(IMG_POUBELLE_PLASTIQUE, (56, 64))
    print("Images de recyclage chargées OK")
except Exception as e:
    print("Erreur recyclage :", e)
    # On met None si ça plante pour éviter de faire crasher le jeu
    IMG_DECHET_PAPIER, IMG_DECHET_PLASTIQUE, IMG_POUBELLE_PAPIER, IMG_POUBELLE_PLASTIQUE = None, None, None, None

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def px(surf, color, x, y, w, h):
    pygame.draw.rect(surf, color, (x, y, w, h))

def pxb(surf, color, border_color, x, y, w, h, bw=2):
    pygame.draw.rect(surf, color, (x, y, w, h))
    pygame.draw.rect(surf, border_color, (x, y, w, h), bw)

def shadow_block(surf, color, x, y, w, h, sw=4):
    pygame.draw.rect(surf, GBC_BLACK, (x+sw, y+sw, w, h))
    pygame.draw.rect(surf, color,     (x,    y,    w, h))
    pygame.draw.rect(surf, GBC_BLACK, (x,    y,    w, h), 2)

def draw_text_gbc(surf, text, font, color, x, y, shadow=True):
    if shadow:
        surf.blit(font.render(text, True, GBC_BLACK), (x+2, y+2))
    surf.blit(font.render(text, True, color), (x, y))

def draw_text_centered_gbc(surf, text, font, color, cx, cy, shadow=True):
    t = font.render(text, True, color)
    if shadow:
        s = font.render(text, True, GBC_BLACK)
        surf.blit(s, s.get_rect(center=(cx+2, cy+2)))
    surf.blit(t, t.get_rect(center=(cx, cy)))

def pixel_checkerboard(surf, c1, c2, rx, ry, rw, rh, tile=8):
    for i in range(0, rw, tile):
        for j in range(0, rh, tile):
            c = c1 if ((i//tile + j//tile) % 2 == 0) else c2
            pygame.draw.rect(surf, c, (rx+i, ry+j, min(tile, rw-i), min(tile, rh-j)))

def pixel_stripes_h(surf, c1, c2, rx, ry, rw, rh, tile=8):
    for j in range(0, rh, tile):
        c = c1 if (j//tile) % 2 == 0 else c2
        pygame.draw.rect(surf, c, (rx, ry+j, rw, min(tile, rh-j)))

def draw_alert_pixel(surf, x, y, t_now):
    if int(t_now * 4) % 2 == 0:
        return
    S = 20
    shadow_block(surf, GBC_RED, x - S//2, y - S//2, S, S, 3)
    pygame.draw.rect(surf, GBC_WHITE, (x-2, y-8, 4, 8))
    pygame.draw.rect(surf, GBC_WHITE, (x-2, y+2, 4, 4))

OBJECTS_KITCHEN = [
    {"id": "robinet",    "label": "Robinet ouvert !",       "tip": "Un robinet ouvert gaspille 12 L/min !", "rect": pygame.Rect(100, 280, 100, 110), "active": False, "points": 15, "co2": 1.2},
    {"id": "frigo",      "label": "Frigo ouvert !",         "tip": "Frigo ouvert = 4x plus d'energie !",   "rect": pygame.Rect(460, 150, 120, 250), "active": False, "points": 20, "co2": 2.0},
    {"id": "lampe",      "label": "Lumiere allumee !",      "tip": "Eteins la lumiere en partant !",        "rect": pygame.Rect(640, 110, 88, 90),  "active": False, "points": 10, "co2": 0.8},
    {"id": "four",       "label": "Four oublie !",          "tip": "Four vide allume = gaspillage !",       "rect": pygame.Rect(260, 310, 150, 120), "active": False, "points": 25, "co2": 3.0},
    {"id": "micro_ondes","label": "Micro-ondes en veille!", "tip": "La veille consomme jusqu'a 10W !",      "rect": pygame.Rect(590, 260, 136, 92), "active": False, "points": 12, "co2": 0.6},
]

OBJECTS_SALON = [
    {"id": "tv",         "label": "TV sans personne !",     "tip": "TV en veille = energie perdue !",           "rect": pygame.Rect(150, 190, 210, 140), "active": False, "points": 20, "co2": 2.5},
    {"id": "chargeur",   "label": "Chargeur branche !",     "tip": "Chargeur branche = conso en continu !",     "rect": pygame.Rect(420, 420, 80, 80),  "active": False, "points": 10, "co2": 0.5},
    {"id": "fenetre",    "label": "Fenetre ouverte !",      "tip": "Fenetre + chauffage = CO2 !",               "rect": pygame.Rect(610, 150, 140, 190), "active": False, "points": 25, "co2": 3.5},
    {"id": "lampe_salon","label": "Lampe inutile !",        "tip": "Profite de la lumiere naturelle !",         "rect": pygame.Rect(810, 190, 88, 170), "active": False, "points": 10, "co2": 0.8},
    {"id": "console",    "label": "Console en veille !",    "tip": "Console en veille = autant qu'un frigo !",  "rect": pygame.Rect(210, 385, 140, 65), "active": False, "points": 15, "co2": 1.5},
]


# ── DESSIN CUISINE – style Game Boy Color ────────────────────────────────────
def draw_kitchen(surf, objects, t):
    RX, RY, RW, RH = 60, 100, 870, 510
    FLOOR_Y = RY + 340

    # ── Sol : carrelage damier ────────────────────────────────────────────────
    pixel_checkerboard(surf, GBC_FLOOR_K, GBC_FLOOR_K2, RX, FLOOR_Y, RW, RH - 340, 24)
    pygame.draw.rect(surf, GBC_BLACK, (RX, FLOOR_Y, RW, 3))

    # ── Mur : carrelage cuisine ───────────────────────────────────────────────
    pixel_checkerboard(surf, GBC_WALL_K, GBC_WALL_K2, RX, RY, RW, FLOOR_Y - RY, 32)

    # ── Plan de travail ───────────────────────────────────────────────────────
    px(surf, GBC_BROWN,  RX, FLOOR_Y - 64, RW, 64)
    px(surf, GBC_LBROWN, RX, FLOOR_Y - 64, RW, 12)
    pygame.draw.rect(surf, GBC_BLACK, (RX, FLOOR_Y - 64, RW, 64), 2)

    obj_map = {o["id"]: o for o in objects}

    # ── ÉVIER + ROBINET ───────────────────────────────────────────────────────
    o = obj_map["robinet"]
    # Évier (bloc gris)
    pxb(surf, GBC_SILVER,  GBC_BLACK, 90,  340, 200, 64, 2)
    pxb(surf, GBC_STEEL,   GBC_BLACK, 100, 348, 180, 48, 2)
    # Robinet – corps vertical
    pxb(surf, GBC_LSILVER, GBC_BLACK, 168, 296, 24, 48, 2)
    # Robinet – bras horizontal
    pxb(surf, GBC_LSILVER, GBC_BLACK, 152, 294, 56, 12, 2)
    # Tête du robinet
    pxb(surf, GBC_SILVER,  GBC_BLACK, 160, 282, 32, 16, 2)

    if o["active"]:
        # Eau qui coule : colonnes de pixels bleus animés
        phase = int(t * 8) % 8
        for row in range(6):
            wy = 346 + row * 10 + ((phase + row * 3) % 8)
            for col in range(3):
                wx = 174 + col * 4
                c = GBC_LBLUE if (row + col) % 2 == 0 else GBC_BLUE
                pygame.draw.rect(surf, c, (wx, wy, 4, 8))
        draw_alert_pixel(surf, o["rect"].centerx, o["rect"].top - 16, t)
    # Hover highlight
    if o["active"]:
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── PLACARD / ÉTAGÈRES ────────────────────────────────────────────────────
    pxb(surf, GBC_LBROWN, GBC_BLACK, 90, 116, 140, 160, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, 98, 124,  56,  64, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, 162, 124, 56,  64, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, 98, 196,  56,  64, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, 162, 196, 56,  64, 2)
    # Poignées
    for dy in [148, 220]:
        pxb(surf, GBC_SILVER, GBC_BLACK, 118, dy, 16, 8, 2)
        pxb(surf, GBC_SILVER, GBC_BLACK, 182, dy, 16, 8, 2)

    # ── FRIGO ─────────────────────────────────────────────────────────────────
    o = obj_map["frigo"]
    fx, fy = 460, 150
    # Corps
    pxb(surf, GBC_LSILVER, GBC_BLACK, fx,    fy,    120, 250, 2)
    # Séparateur congélateur / frigo
    px(surf, GBC_BLACK, fx, fy + 80, 120, 4)
    # Poignées
    pxb(surf, GBC_STEEL, GBC_BLACK, fx+102, fy+30, 10, 32, 2)
    pxb(surf, GBC_STEEL, GBC_BLACK, fx+102, fy+105, 10, 32, 2)

    if o["active"]:
        # Porte ouverte = panneau décalé vers la gauche
        door_pts = [(fx, fy), (fx-48, fy+12), (fx-48, fy+250), (fx, fy+250)]
        pygame.draw.polygon(surf, GBC_LSILVER, door_pts)
        pygame.draw.polygon(surf, GBC_BLACK,   door_pts, 2)
        # Intérieur visible (rayures froides)
        for row in range(0, 250, 16):
            c = GBC_LBLUE if (row // 16) % 2 == 0 else GBC_LSILVER
            pygame.draw.rect(surf, c, (fx+4, fy+4+row, 96, min(14, 246-row)))
        # Vapeur froide (carrés cyan qui montent)
        phase = int(t * 5) % 16
        for i in range(3):
            vx = fx - 28 + i * 14
            vy = fy + 160 - phase * 3 - i * 20
            if vy > fy:
                pygame.draw.rect(surf, GBC_CYAN, (vx, vy, 8, 8))
        draw_alert_pixel(surf, fx+60, fy - 16, t)
    else:
        # Intérieur opaque fermé avec logo
        pxb(surf, GBC_STEEL, GBC_BLACK, fx+8, fy+8, 104, 68, 1)
        pxb(surf, GBC_STEEL, GBC_BLACK, fx+8, fy+88, 104, 154, 1)

    if o["active"]:
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── LAMPE AU PLAFOND ──────────────────────────────────────────────────────
    o = obj_map["lampe"]
    lx, ly = 684, 100
    # Fil
    pygame.draw.rect(surf, GBC_BLACK, (lx+8, ly, 4, 28))
    # Abat-jour : trapèze pixel art
    lamp_pts = [(lx, ly+28), (lx+20, ly+28), (lx+28, ly+60), (lx-8, ly+60)]
    pygame.draw.polygon(surf, GBC_LORNG, lamp_pts)
    pygame.draw.polygon(surf, GBC_BLACK, lamp_pts, 2)
    # Ampoule
    pxb(surf, GBC_LYELLOW if o["active"] else GBC_GRAY, GBC_BLACK, lx+4, ly+56, 12, 12, 2)

    if o["active"]:
        # Halo en carrés concentriques
        for sz in [48, 36, 24]:
            alpha_c = lerp_color(GBC_LYELLOW, GBC_WALL_K, sz/48)
            # 4 rectangles autour de l'ampoule
            cx2, cy2 = lx+10, ly+60
            pygame.draw.rect(surf, alpha_c, (cx2-sz//2, cy2-sz//2, sz, sz), 2)
        draw_alert_pixel(surf, lx+10, ly - 12, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── FOUR ──────────────────────────────────────────────────────────────────
    o = obj_map["four"]
    fx2, fy2 = 258, 308
    # Corps four
    pxb(surf, GBC_DARK,  GBC_BLACK, fx2,     fy2,     154, 124, 2)
    # Vitre
    vitre_c = GBC_ORANGE if o["active"] else (48, 72, 104)
    if o["active"] and int(t*4) % 2 == 0:
        vitre_c = GBC_LORNG
    pxb(surf, vitre_c, GBC_BLACK, fx2+12, fy2+12, 110, 72, 2)
    # Boutons (3 cercles → carrés en pixel art)
    for i in range(3):
        bx = fx2 + 16 + i * 40
        pxb(surf, GBC_LGRAY, GBC_BLACK, bx, fy2+96, 20, 16, 2)

    if o["active"]:
        # Flammes pixel art
        phase = int(t * 6) % 4
        flame_cols = [GBC_RED, GBC_ORANGE, GBC_YELLOW, GBC_LORNG]
        for i in range(5):
            flx = fx2 + 18 + i * 20
            for row in range(4):
                fy3 = fy2 + 55 - row * 8 + (phase if i % 2 == 0 else -phase)
                c = flame_cols[(row + i + phase) % 4]
                pygame.draw.rect(surf, c, (flx, fy3, 10, 8))
        draw_alert_pixel(surf, fx2+77, fy2 - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── MICRO-ONDES ───────────────────────────────────────────────────────────
    o = obj_map["micro_ondes"]
    mx, my = 590, 258
    pxb(surf, (40, 48, 56), GBC_BLACK, mx,    my,    136, 92,  2)
    # Vitre micro-ondes
    pxb(surf, (24, 72, 48), GBC_BLACK, mx+8,  my+8,  84,  72,  2)
    # Panneau LED
    led_c = GBC_GREEN if o["active"] else (16, 40, 24)
    pxb(surf, led_c, GBC_BLACK, mx+100, my+10, 28, 40, 2)
    # Bouton rond → carré
    pxb(surf, GBC_LRED, GBC_BLACK, mx+108, my+58, 14, 14, 2)

    if o["active"]:
        # LED clignote
        if int(t*4)%2==0:
            pxb(surf, GBC_LYELLOW, GBC_BLACK, mx+104, my+14, 8, 8, 1)
        draw_alert_pixel(surf, mx+68, my - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── TABLE SOUS LE MICRO-ONDES ─────────────────────────────────────────────
    # Plateau
    pxb(surf, GBC_LBROWN, GBC_BLACK, mx-8, my+92, 160, 16, 2)
    # Pieds (2 pieds carrés style pixel)
    pxb(surf, GBC_BROWN,  GBC_BLACK, mx+4,   my+108, 16, 220, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, mx+124, my+108, 16, 220, 2)
    # Barre de renfort horizontale entre les pieds
    pxb(surf, GBC_BROWN,  GBC_BLACK, mx+4,   my+220, 136, 12, 2)

    # ── TABLEAU : LA LAITIÈRE DE VERMEER ────────────────────────────────────
    px_tx, px_ty = 740, 118
    px_tw, px_th = 130, 110

    # 2. Draw the Image ON TOP of the frames
    if TABLEAU_IMG:
        surf.blit(TABLEAU_IMG, (px_tx+8, px_ty+8))
    else:
        # Fallback if image fails to load
        px(surf, (72, 96, 160), px_tx+8, px_ty+8, px_tw-16, px_th-16)


# ── DESSIN SALON – style Game Boy Color ──────────────────────────────────────
def draw_salon(surf, objects, t):
    RX, RY, RW, RH = 60, 100, 870, 510
    FLOOR_Y = RY + 330

    # ── Sol : parquet bandes horizontales ────────────────────────────────────
    pixel_stripes_h(surf, GBC_FLOOR_S, GBC_FLOOR_S2, RX, FLOOR_Y, RW, RH - 330, 16)
    pygame.draw.rect(surf, GBC_BLACK, (RX, FLOOR_Y, RW, 3))

    # ── Mur : papier peint damier bleu pastel ─────────────────────────────────
    pixel_checkerboard(surf, GBC_WALL_S, GBC_WALL_S2, RX, RY, RW, FLOOR_Y - RY, 32)

    # ── Plinthe ────────────────────────────────────────────────────────────────
    px(surf, GBC_LBROWN, RX, FLOOR_Y - 12, RW, 12)
    pygame.draw.rect(surf, GBC_BLACK, (RX, FLOOR_Y - 12, RW, 12), 2)

    obj_map = {o["id"]: o for o in objects}

    # ── CANAPÉ ────────────────────────────────────────────────────────────────
    # Accoudoirs
    pxb(surf, GBC_BROWN,  GBC_BLACK, 138, 336, 48, 104, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, 462, 336, 48, 104, 2)
    # Dossier
    pxb(surf, GBC_LBROWN, GBC_BLACK, 186, 336, 276, 56, 2)
    # Assise
    pxb(surf, GBC_LBROWN, GBC_BLACK, 186, 392, 276, 56, 2)
    # Coussins pixel art
    for ci in range(3):
        cx2 = 196 + ci * 88
        pxb(surf, GBC_LORNG, GBC_BLACK, cx2, 348, 72, 40, 2)
        # croix décorative
        pygame.draw.rect(surf, GBC_ORANGE, (cx2+32, 356, 8, 24))
        pygame.draw.rect(surf, GBC_ORANGE, (cx2+20, 364, 32, 8))

    # ── TABLE BASSE ────────────────────────────────────────────────────────────
    pxb(surf, GBC_BROWN,  GBC_BLACK, 210, 430, 220, 18, 2)
    pxb(surf, GBC_LBROWN, GBC_BLACK, 216, 448,  10, 20, 2)
    pxb(surf, GBC_LBROWN, GBC_BLACK, 414, 448,  10, 20, 2)

    # ── TV ────────────────────────────────────────────────────────────────────
    o = obj_map["tv"]
    tvx, tvy = 148, 188
    # Support TV
    pxb(surf, GBC_STEEL, GBC_BLACK, tvx+88, tvy+140, 32, 20, 2)
    pxb(surf, GBC_STEEL, GBC_BLACK, tvx+68, tvy+158, 72, 10, 2)
    # Cadre TV
    pxb(surf, GBC_DARK,  GBC_BLACK, tvx,    tvy,     208, 140, 2)
    # Écran
    if o["active"]:
        # Écran animé GBC : barres de couleur
        frame_idx = int(t * 3) % 4
        bar_colors = [
            [GBC_RED, GBC_YELLOW, GBC_GREEN, GBC_BLUE, GBC_PURPLE],
            [GBC_BLUE, GBC_CYAN,  GBC_GREEN, GBC_YELLOW, GBC_RED],
            [GBC_GREEN, GBC_BLUE, GBC_PURPLE,GBC_RED, GBC_ORANGE],
            [GBC_YELLOW, GBC_RED, GBC_CYAN,  GBC_GREEN, GBC_BLUE],
        ]
        colors = bar_colors[frame_idx]
        bar_w = 198 // 5
        for bi, bc in enumerate(colors):
            pygame.draw.rect(surf, bc, (tvx+8+bi*bar_w, tvy+8, bar_w, 122))
        # Scanlines
        for sy in range(tvy+8, tvy+128, 4):
            pygame.draw.line(surf, GBC_BLACK, (tvx+8, sy), (tvx+198, sy), 1)
        draw_alert_pixel(surf, tvx+104, tvy - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)
    else:
        pxb(surf, (16, 16, 24), GBC_BLACK, tvx+8, tvy+8, 192, 124, 1)
        # Reflet
        pygame.draw.rect(surf, GBC_STEEL, (tvx+16, tvy+16, 40, 24))
    # Bouton power
    pxb(surf, GBC_LRED, GBC_BLACK, tvx+192, tvy+8, 8, 8, 1)

    # Meuble TV (étagère sous la TV)
    pxb(surf, GBC_BROWN,  GBC_BLACK, tvx-8, tvy+148, 224, 24, 2)
    pxb(surf, GBC_LBROWN, GBC_BLACK, tvx-8, tvy+148, 224, 8,  1)
    # Pieds du meuble
    pxb(surf, GBC_BROWN, GBC_BLACK, tvx,      tvy+172, 12, 28, 2)
    pxb(surf, GBC_BROWN, GBC_BLACK, tvx+200,  tvy+172, 12, 28, 2)

    # ── FIGURINE GOLDORAK (pixel art 8-bit) ──────────────────────────────────
    gx, gy = tvx + 216, tvy + 96   # positionné à droite de la TV, sur le meuble
    # Jambes
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx+6,  gy+44, 8,  16, 1)  # jambe gauche
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx+18, gy+44, 8,  16, 1)  # jambe droite
    # Pieds
    pxb(surf, (24, 32, 140),  GBC_BLACK, gx+4,  gy+58, 10,  6, 1)
    pxb(surf, (24, 32, 140),  GBC_BLACK, gx+18, gy+58, 10,  6, 1)
    # Corps / torse
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx+4,  gy+24, 24, 22, 1)
    # Bande centrale du torse
    px(surf,  GBC_WHITE,                 gx+13, gy+26, 6,  18)
    # Épaules larges
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx,    gy+22, 32, 8,  1)
    # Bras gauche
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx,    gy+28, 6,  18, 1)
    # Bras droit (levé légèrement)
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx+26, gy+24, 6,  18, 1)
    # Corne gauche du bras droit (lance-hache)
    pxb(surf, (200, 200, 40), GBC_BLACK, gx+30, gy+18, 4, 8, 1)
    # Cou
    pxb(surf, (40, 56, 200),  GBC_BLACK, gx+12, gy+16, 8,  8,  1)
    # Tête (casque)
    pxb(surf, (48, 64, 220),  GBC_BLACK, gx+8,  gy+2,  16, 16, 1)
    # Visière / yeux rouges
    pxb(surf, GBC_RED,        GBC_BLACK, gx+10, gy+7,  4,  4,  1)
    pxb(surf, GBC_RED,        GBC_BLACK, gx+18, gy+7,  4,  4,  1)
    # Cornes du casque (signature Goldorak)
    pxb(surf, (200, 200, 40), GBC_BLACK, gx+6,  gy-4,  4,  8,  1)  # corne gauche
    pxb(surf, (200, 200, 40), GBC_BLACK, gx+22, gy-4,  4,  8,  1)  # corne droite
    pxb(surf, (200, 200, 40), GBC_BLACK, gx+13, gy-8,  6,  6,  1)  # corne centrale

    # ── TABLEAU : TUNGTUNG ───────────────────────────────────────────────────
    pt_tx, pt_ty = 440, 118 # Same relative position as in the kitchen
    pt_tw, pt_th = 130, 110


    # 2. Draw Image
    if TABLEAU_IMG2:
        surf.blit(TABLEAU_IMG2, (pt_tx+8, pt_ty+8))
    else:
        px(surf, (150, 100, 150), pt_tx+8, pt_ty+8, pt_tw-16, pt_th-16)


    # Plaquette titre
    pxb(surf, GBC_DARK, GBC_BLACK, pt_tx+20, pt_ty+pt_th-14, pt_tw-40, 10, 1)
    vt2 = FONT_TINY.render("TUNGTUNG", True, GBC_WHITE)
    surf.blit(vt2, vt2.get_rect(center=(pt_tx+pt_tw//2, pt_ty+pt_th-9)))

    # ── CHARGEUR ──────────────────────────────────────────────────────────────
    o = obj_map["chargeur"]
    cx2, cy2 = 418, 422
    # Prise murale
    pxb(surf, GBC_LGRAY,  GBC_BLACK, cx2-16, cy2,    32, 44, 2)
    pxb(surf, GBC_GRAY,   GBC_BLACK, cx2-4,  cy2+10,  8, 16, 2)
    pxb(surf, GBC_GRAY,   GBC_BLACK, cx2+4,  cy2+10,  8, 16, 2)
    # Bloc chargeur
    pxb(surf, (48, 48, 56), GBC_BLACK, cx2-24, cy2+36, 48, 32, 2)
    # Câble pixel art (segments)
    pts = [(cx2+8, cy2+68), (cx2+32, cy2+88), (cx2+56, cy2+80)]
    for i in range(len(pts)-1):
        pygame.draw.line(surf, GBC_BLACK, pts[i], pts[i+1], 4)
        pygame.draw.line(surf, GBC_GRAY,  pts[i], pts[i+1], 2)

    if o["active"]:
        led2 = GBC_GREEN if int(t*4)%2==0 else GBC_LGREEN
        pxb(surf, led2, GBC_BLACK, cx2-4, cy2+46, 8, 8, 1)
        draw_alert_pixel(surf, cx2, cy2 - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)
    else:
        pxb(surf, GBC_DARK, GBC_BLACK, cx2-4, cy2+46, 8, 8, 1)

    # ── FENÊTRE ───────────────────────────────────────────────────────────────
    o = obj_map["fenetre"]
    wx2, wy2 = 608, 148
    # Encadrement
    pxb(surf, GBC_LBROWN, GBC_BLACK, wx2, wy2, 144, 192, 2)
    # Ciel pixelisé (damier bleu/blanc = ciel GBC)
    pixel_checkerboard(surf, (88, 168, 248), GBC_LBLUE, wx2+8, wy2+8, 128, 176, 16)
    # Nuages pixel art
    for cx3, cy3 in [(wx2+16, wy2+24), (wx2+72, wy2+48)]:
        for dx, dy, dw, dh in [(0,8,40,16),(8,0,24,12),(16,20,32,12)]:
            pxb(surf, GBC_WHITE, GBC_BLACK, cx3+dx, cy3+dy, dw, dh, 1)
    # Croisillon
    px(surf, GBC_LBROWN, wx2+68, wy2+8, 8, 176)
    px(surf, GBC_LBROWN, wx2+8, wy2+100, 128, 8)
    pygame.draw.rect(surf, GBC_BLACK, (wx2+68, wy2+8, 8, 176), 1)
    pygame.draw.rect(surf, GBC_BLACK, (wx2+8, wy2+100, 128, 8), 1)

    if o["active"]:
        # Vent : flèches pixel art
        phase = int(t*4) % 16
        for row in range(3):
            wy3 = wy2 + 40 + row * 48
            wlen = 40 + phase
            # trait horizontal
            pygame.draw.rect(surf, GBC_LBLUE, (wx2-wlen, wy3, wlen, 4))
            # tête de flèche
            for ddy in [-4, 0, 4, 8]:
                pygame.draw.rect(surf, GBC_LBLUE, (wx2-8, wy3+ddy, 8-abs(ddy), 4))
        # Rideau qui se soulève
        curtain_off = int(4 * math.sin(t * 2))
        pxb(surf, GBC_WALL_S, GBC_BLACK, wx2-16, wy2+curtain_off, 20, 192, 2)
        draw_alert_pixel(surf, wx2+72, wy2 - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # Radiateur sous fenêtre (blocs pixel)
    pxb(surf, GBC_LSILVER, GBC_BLACK, wx2+8, wy2+196, 128, 32, 2)
    for i in range(6):
        pxb(surf, GBC_SILVER, GBC_BLACK, wx2+12+i*20, wy2+200, 14, 24, 1)

    # ── LAMPE DE SALON ────────────────────────────────────────────────────────
    o = obj_map["lampe_salon"]
    lsx, lsy = 812, 188
    # Pied continu : de la base jusqu'au bas de l'abat-jour (lsy+56)
    pxb(surf, GBC_BROWN,  GBC_BLACK, lsx+20, lsy+56, 8, 156, 2)   # pied complet
    pxb(surf, GBC_LBROWN, GBC_BLACK, lsx+22, lsy+58, 4, 152, 0)   # reflet pixel sur le pied
    # Base
    pxb(surf, GBC_LBROWN, GBC_BLACK, lsx+4,  lsy+208, 40, 10, 2)
    pxb(surf, GBC_BROWN,  GBC_BLACK, lsx+8,  lsy+216, 32, 6,  2)
    # Abat-jour trapèze pixel (au-dessus du pied)
    shade_pts = [(lsx, lsy+56), (lsx+48, lsy+56), (lsx+40, lsy), (lsx+8, lsy)]
    pygame.draw.polygon(surf, GBC_LORNG,  shade_pts)
    pygame.draw.polygon(surf, GBC_BLACK,  shade_pts, 2)
    # Ampoule (entre abat-jour et pied)
    bulb_c = GBC_LYELLOW if o["active"] else GBC_GRAY
    pxb(surf, bulb_c, GBC_BLACK, lsx+16, lsy+48, 16, 16, 2)

    if o["active"]:
        # Halo carré concentrique
        for sz, sc in [(56, GBC_LYELLOW), (40, GBC_LORNG), (24, GBC_YELLOW)]:
            cx4, cy4 = lsx+24, lsy+55
            pygame.draw.rect(surf, sc, (cx4-sz//2, cy4-sz//2, sz, sz), 2)
        draw_alert_pixel(surf, lsx+24, lsy - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)

    # ── CONSOLE ───────────────────────────────────────────────────────────────
    o = obj_map["console"]
    cox, coy = 208, 382
    pxb(surf, (32, 32, 48),  GBC_BLACK, cox,    coy,    144, 56, 2)
    pxb(surf, (24, 24, 36),  GBC_BLACK, cox+8,  coy+8,   80, 40, 2)
    # Slot disque
    pxb(surf, GBC_BLACK,     GBC_BLACK, cox+20, coy+22,  56,  8, 1)
    # Boutons déco
    for i, bc in enumerate([GBC_RED, GBC_GREEN, GBC_BLUE]):
        pxb(surf, bc, GBC_BLACK, cox+96+i*14, coy+16, 10, 10, 1)
    # Voyant LED
    led3 = GBC_GREEN if o["active"] else (20, 40, 20)
    if o["active"] and int(t*3)%2==0:
        led3 = GBC_LGREEN
    pxb(surf, led3, GBC_BLACK, cox+128, coy+8, 8, 8, 1)

    if o["active"]:
        # Ventilateur pixel (croix tournante)
        ang = t * 4
        cx5, cy5 = cox+12, coy+12
        for i in range(4):
            a = ang + i * math.pi / 2
            ex = int(cx5 + 8 * math.cos(a))
            ey = int(cy5 + 8 * math.sin(a))
            pygame.draw.rect(surf, GBC_LGRAY, (ex-2, ey-2, 6, 6))
        draw_alert_pixel(surf, cox+72, coy - 16, t)
        pygame.draw.rect(surf, GBC_YELLOW, o["rect"], 3)


# ── Classe principale du jeu ──────────────────────────────────────────────────
class EcoGame:
    def __init__(self):
        self.screen_state = "menu"
        self.score = 0
        self.co2_saved = 0.0
        self.time_left = 120
        self.last_tick = time.time()
        self.objects_k = [dict(o) for o in OBJECTS_KITCHEN]
        self.objects_s = [dict(o) for o in OBJECTS_SALON]
        self.active_since = {}
        self.feedback = []
        self.spawn_timer = 0.0
        self.spawn_interval = 4.0
        self.planet_health = 100
        self.total_fixed = 0
        self.t = 0.0
        self.level = 1
        self.room = "kitchen"
        self.room_switch_timer = 0
        self.room_switch_interval = 30
        # ── COMBO ────────────────────────────────────────────────────────────
        self.combo = 0
        self.combo_timer = 0.0
        self.combo_window = 2.0
        self.combo_multiplier = 1
        self.combo_display_timer = 0.0
        # ── PLANTE ───────────────────────────────────────────────────────────
        self.plant_stage = 0
        self.plant_rect = pygame.Rect(315, 330, 56, 80)
        self.plant_water_anim = 0.0
        # ── RECYCLAGE ────────────────────────────────────────────────────────
        self.trash_active = False
        self.trash_rect = pygame.Rect(0, 0, 40, 40)
        self.trash_type = "paper"
        self.trash_drag = False
        self.trash_spawn_timer = 0.0
        self.trash_spawn_interval = 20.0
        self.bin_paper   = pygame.Rect(700, 420, 56, 64)
        self.bin_plastic = pygame.Rect(780, 420, 56, 64)
        # ── CRISES ───────────────────────────────────────────────────────────
        self.crisis_active = False
        self.crisis_type = None
        self.crisis_timer = 0.0
        self.crisis_duration = 7.0
        self.crisis_cooldown = 0.0
        self.crisis_cooldown_max = 35.0
        self.screen_shake = 0.0
        # ── SONS ─────────────────────────────────────────────────────────────
        self._init_sounds()
        self._activate_random()

    def _init_sounds(self):
        try:
            import numpy as np
            sr = 22050
            def beep(freq, dur=0.08, vol=0.3):
                t2 = __import__('numpy').linspace(0, dur, int(sr*dur), False)
                wave = (__import__('numpy').sign(__import__('numpy').sin(2*3.14159*freq*t2))*vol*32767).astype(__import__('numpy').int16)
                stereo = __import__('numpy').column_stack([wave, wave])
                return pygame.sndarray.make_sound(stereo)
            self.snd_fix    = [beep(440), beep(523), beep(659), beep(784), beep(1047)]
            self.snd_combo  = beep(1047, 0.15, 0.4)
            self.snd_crisis = beep(220, 0.3, 0.5)
            self.snd_plant  = beep(880, 0.12, 0.3)
            self.snd_recycle= beep(1320, 0.2, 0.4)
            self.sounds_ok  = True
        except Exception:
            self.sounds_ok = False

    def _activate_random(self):
        objects = self.objects_k if self.room == "kitchen" else self.objects_s
        inactive = [o for o in objects if not o["active"]]
        if inactive:
            chosen = random.choice(inactive)
            chosen["active"] = True
            self.active_since[chosen["id"]] = time.time()

    def _objects(self):
        return self.objects_k if self.room == "kitchen" else self.objects_s

    def _trigger_crisis(self):
        self.crisis_active = True
        self.crisis_timer = 0
        self.crisis_type = random.choice(["pic", "canicule"])
        self.crisis_cooldown = 0
        if self.sounds_ok:
            self.snd_crisis.play()
        self.feedback.append(("! CRISE !", GBC_RED, W//2, H//2, time.time()))
        if self.crisis_type == "pic":
            all_objs = self.objects_k + self.objects_s
            inactive = [o for o in all_objs if not o["active"]]
            for o in random.sample(inactive, min(4, len(inactive))):
                o["active"] = True
                self.active_since[o["id"]] = time.time()
        elif self.crisis_type == "canicule":
            for o in self.objects_k:
                if o["id"] == "frigo":
                    o["active"] = True
                    self.active_since[o["id"]] = time.time()

    def _register_fix(self, o):
        now = time.time()
        elapsed = now - self.active_since.get(o["id"], now)
        bonus = max(0, int(15 - elapsed))
        self.combo_timer = 0
        self.combo += 1
        self.combo_multiplier = min(4, 1 + max(0, self.combo - 2))
        pts = (o["points"] + bonus) * self.combo_multiplier
        self.score += pts
        self.co2_saved += o["co2"]
        self.total_fixed += 1
        if self.combo_multiplier > 1:
            self.combo_display_timer = 2.0
            self.screen_shake = min(self.screen_shake + 0.15, 0.5)
        if self.sounds_ok:
            self.snd_fix[min(self.combo - 1, 4)].play()
            if self.combo_multiplier > 1:
                self.snd_combo.play()
        label = f"+{pts}!" if self.combo_multiplier == 1 else f"x{self.combo_multiplier} +{pts}!"
        self.feedback.append((label, GBC_GREEN if self.combo_multiplier == 1 else GBC_YELLOW, o["rect"].centerx, o["rect"].centery - 20, now))
        self.feedback.append((o["tip"], GBC_YELLOW, W//2, H - 60, now))

    def update(self):
        now = time.time()
        dt = now - self.last_tick
        self.last_tick = now
        self.t += dt

        if self.screen_state not in ("kitchen", "salon"):
            return

        self.time_left -= dt
        if self.time_left <= 0:
            self.screen_state = "result"
            return

        self.room_switch_timer += dt
        if self.room_switch_timer >= self.room_switch_interval:
            self.room_switch_timer = 0
            self.room = "salon" if self.room == "kitchen" else "kitchen"
            self.screen_state = self.room
            self._activate_random()

        self.spawn_timer += dt
        interval = max(1.5, self.spawn_interval - self.level * 0.3)
        if self.spawn_timer >= interval:
            self.spawn_timer = 0
            self._activate_random()

        for o in self._objects():
            if o["active"]:
                self.planet_health = max(0, self.planet_health - o["co2"] * dt / 300)

        self.feedback = [(tx, c, x, y, b) for tx, c, x, y, b in self.feedback if now - b < 1.8]

        # Combo decay
        if self.combo > 0:
            self.combo_timer += dt
            if self.combo_timer > self.combo_window:
                self.combo = 0
                self.combo_multiplier = 1
        if self.combo_display_timer > 0:
            self.combo_display_timer -= dt
        if self.screen_shake > 0:
            self.screen_shake = max(0, self.screen_shake - dt * 8)
        if self.plant_water_anim > 0:
            self.plant_water_anim -= dt

        # Recyclage spawn
        if not self.trash_active:
            self.trash_spawn_timer += dt
            if self.trash_spawn_timer >= self.trash_spawn_interval:
                self.trash_spawn_timer = 0
                self.trash_active = True
                self.trash_type = random.choice(["paper", "plastic"])
                self.trash_rect.x = random.randint(100, 500)
                self.trash_rect.y = random.randint(350, 420)

        # Crises
        if self.crisis_active:
            self.crisis_timer += dt
            if self.crisis_timer >= self.crisis_duration:
                self.crisis_active = False
                self.crisis_timer = 0
                self.crisis_cooldown = 0
        else:
            self.crisis_cooldown += dt
            if self.crisis_cooldown >= self.crisis_cooldown_max:
                self._trigger_crisis()

    def handle_click(self, pos):
        if self.screen_state == "menu":
            if pygame.Rect(W//2-130, H//2+30, 260, 64).collidepoint(pos):
                self.screen_state = "kitchen"
                self.room = "kitchen"
            return
        if self.screen_state == "result":
            if pygame.Rect(W//2-130, H-110, 260, 58).collidepoint(pos):
                self.__init__()
            return

        for o in self._objects():
            if o["active"] and o["rect"].collidepoint(pos):
                o["active"] = False
                self._register_fix(o)

        # Plante (salon)
        if self.room == "salon":
            if self.plant_rect.collidepoint(pos) and self.plant_stage < 2:
                self.plant_stage += 1
                self.plant_water_anim = 1.2
                heal = 8 * self.plant_stage
                self.planet_health = min(100, self.planet_health + heal)
                self.score += 20 * self.plant_stage
                self.feedback.append((f"+{20*self.plant_stage} PLANTE!", GBC_LGREEN, self.plant_rect.centerx, self.plant_rect.top - 10, time.time()))
                if self.sounds_ok:
                    self.snd_plant.play()
            # Debut drag déchet
            if self.trash_active and not self.trash_drag and self.trash_rect.collidepoint(pos):
                self.trash_drag = True

        if pygame.Rect(W-210, 18, 185, 50).collidepoint(pos):
            self.room = "salon" if self.room == "kitchen" else "kitchen"
            self.screen_state = self.room
            self.room_switch_timer = 0

    def handle_drag(self, pos):
        if self.trash_drag:
            self.trash_rect.center = pos

    def handle_release(self, pos):
        if not self.trash_drag:
            return
        self.trash_drag = False
        correct = (self.trash_type == "paper"   and self.bin_paper.colliderect(self.trash_rect)) or                   (self.trash_type == "plastic"  and self.bin_plastic.colliderect(self.trash_rect))
        if correct:
            self.trash_active = False
            self.trash_spawn_timer = 0
            self.score += 40
            self.planet_health = min(100, self.planet_health + 5)
            self.feedback.append(("+40 RECYCLE!", GBC_CYAN, pos[0], pos[1]-20, time.time()))
            if self.sounds_ok:
                self.snd_recycle.play()
        else:
            self.trash_rect.x = random.randint(100, 500)
            self.trash_rect.y = 400

    def draw(self):
        if self.screen_shake > 0:
            ox = int(random.uniform(-self.screen_shake, self.screen_shake) * 8)
            oy = int(random.uniform(-self.screen_shake, self.screen_shake) * 8)
            tmp = pygame.Surface((W, H))
            tmp.fill(GBC_DARK)
            self._draw_all(tmp)
            screen.fill(GBC_DARK)
            screen.blit(tmp, (ox, oy))
        else:
            screen.fill(GBC_DARK)
            self._draw_all(screen)
        pygame.display.flip()

    def _draw_all(self, surf):
        if self.screen_state == "menu":
            self._draw_menu(surf)
        elif self.screen_state == "result":
            self._draw_result(surf)
        elif self.screen_state in ("kitchen", "salon"):
            self._draw_game(surf)

    # ── MENU ─────────────────────────────────────────────────────────────────
    def _draw_menu(self, surf=None):
        if surf is None: surf = screen
        # Fond : damier vert GBC
        pixel_checkerboard(surf, (24, 80, 24), (32, 112, 32), 0, 0, W, H, 32)

        # Bordure décorative
        pygame.draw.rect(surf, GBC_YELLOW, (16, 16, W-32, H-32), 4)
        pygame.draw.rect(surf, GBC_GREEN,  (24, 24, W-48, H-48), 2)

        # Titre bloc pixel
        shadow_block(surf, GBC_DARK,  W//2-280, 60, 560, 80, 6)
        pygame.draw.rect(surf, GBC_YELLOW, (W//2-280, 60, 560, 80), 3)
        draw_text_centered_gbc(surf, "ECO-HEROS", FONT_BIG, GBC_YELLOW, W//2, 100)

        shadow_block(surf, (24, 64, 24), W//2-240, 158, 480, 44, 4)
        draw_text_centered_gbc(surf, "Sauve la Planete !", FONT_MED, GBC_LGREEN, W//2, 180)

        # Instructions en blocs
        for i, line in enumerate([
            "Clique sur les objets qui gaspi-",
            "llent de l'energie pour les eteindre !",
            "Robinet * Frigo * TV * Chargeur...",
        ]):
            draw_text_centered_gbc(surf, line, FONT_TINY, GBC_WHITE, W//2, 240 + i * 26)

        # Bouton JOUER pixel
        btn = pygame.Rect(W//2-130, H//2+30, 260, 64)
        shadow_block(surf, GBC_GREEN, btn.x, btn.y, btn.w, btn.h, 5)
        pygame.draw.rect(surf, GBC_LGREEN, btn, 3)
        draw_text_centered_gbc(surf, "> JOUER <", FONT_MED, GBC_WHITE, W//2, H//2+63)

        # Icônes déco qui rebondissent
        icons = [("EAU", GBC_BLUE), ("FEU", GBC_RED), ("ECO", GBC_GREEN),
                 ("CO2", GBC_GRAY), ("SOL", GBC_YELLOW), ("VIE", GBC_LGREEN)]
        for i, (ic, col) in enumerate(icons):
            ix = 80 + i * 190
            iy = H - 90 + int(12 * math.sin(self.t * 2 + i * 1.1))
            shadow_block(surf, GBC_DARK, ix-4, iy-4, 64, 36, 3)
            pygame.draw.rect(surf, col, (ix-4, iy-4, 64, 36), 2)
            draw_text_centered_gbc(surf, ic, FONT_SMALL, col, ix+28, iy+14, shadow=False)

    # ── JEU ──────────────────────────────────────────────────────────────────
    def _draw_game(self, surf=None):
        if surf is None: surf = screen
        # Fond GBC room frame
        room_rect = pygame.Rect(55, 90, 880, 515)
        pygame.draw.rect(surf, GBC_BLACK, (room_rect.x+4, room_rect.y+4, room_rect.w, room_rect.h))
        pygame.draw.rect(surf, GBC_DARK,  room_rect)
        pygame.draw.rect(surf, GBC_YELLOW, room_rect, 3)

        if self.room == "kitchen":
            draw_kitchen(screen, self.objects_k, self.t)
        else:
            draw_salon(screen, self.objects_s, self.t)

        self._draw_hud(960, surf)

        # Feedbacks flottants
        now = time.time()
        for txt, col, x, y, born in self.feedback:
            age = now - born
            fy2 = int(y - age * 50)
            if len(txt) <= 6:
                lbl = FONT_MED.render(txt, True, col)
                s   = FONT_MED.render(txt, True, GBC_BLACK)
                surf.blit(s,   s.get_rect(center=(x+2, fy2+2)))
                surf.blit(lbl, lbl.get_rect(center=(x, fy2)))
            else:
                if age < 1.8:
                    tip_w = W - 130
                    shadow_block(surf, GBC_DARK, 65, H-72, tip_w, 40, 3)
                    pygame.draw.rect(surf, GBC_YELLOW, (65, H-72, tip_w, 40), 2)
                    draw_text_centered_gbc(surf, txt[:60], FONT_TINY, col, W//2, H-52, shadow=False)

        # ── Plante & recyclage (salon) ────────────────────────────────────────
        if self.room == "salon":
            self._draw_plant(surf)
            self._draw_recycling(surf)

        # ── Overlay crise ─────────────────────────────────────────────────────
        if self.crisis_active:
            self._draw_crisis_overlay(surf)

        # ── Combo display ─────────────────────────────────────────────────────
        if self.combo_display_timer > 0 and self.combo_multiplier > 1:
            self._draw_combo(surf)

        # Bouton changer de pièce – alerte si l'autre pièce a des objets actifs
        other = "SALON" if self.room == "kitchen" else "CUISINE"
        other_objs = self.objects_s if self.room == "kitchen" else self.objects_k
        other_active = [o for o in other_objs if o["active"]]
        # Couleur du bouton : rouge clignotant si gaspillage dans l'autre pièce
        if other_active and int(self.t * 4) % 2 == 0:
            btn_col, btn_border = GBC_RED, GBC_LRED
        elif other_active:
            btn_col, btn_border = (160, 16, 16), GBC_RED
        else:
            btn_col, btn_border = GBC_BLUE, GBC_LBLUE
        shadow_block(surf, btn_col, W-210, 18, 185, 50, 4)
        pygame.draw.rect(surf, btn_border, (W-210, 18, 185, 50), 2)
        draw_text_centered_gbc(surf, other, FONT_SMALL, GBC_WHITE, W-117, 33, shadow=False)
        if other_active:
            # Nombre d'objets actifs dans l'autre pièce
            count_txt = f"! {len(other_active)} ALERT !"
            draw_text_centered_gbc(surf, count_txt, FONT_TINY, GBC_LYELLOW, W-117, 52, shadow=False)

        # Nom de pièce
        room_label = "CUISINE" if self.room == "kitchen" else "SALON"
        shadow_block(surf, GBC_DARK, 62, 62, 140, 26, 3)
        draw_text_gbc(surf, room_label, FONT_SMALL, GBC_YELLOW, 68, 65)

    # ── HUD GBC ──────────────────────────────────────────────────────────────
    def _draw_plant(self, surf):
        px2, py2 = self.plant_rect.x, self.plant_rect.y
        pxb(surf, GBC_LORNG,  GBC_BLACK, px2+10, py2+56, 36, 24, 2)
        pxb(surf, GBC_ORANGE, GBC_BLACK, px2+6,  py2+52, 44, 8,  2)
        pygame.draw.rect(surf, GBC_GREEN, (px2+26, py2+20, 4, 36))
        fol = GBC_GRAY if self.plant_stage == 0 else (128, 180, 56) if self.plant_stage == 1 else GBC_LGREEN
        pygame.draw.polygon(surf, fol, [(px2+28,py2+40),(px2+8,py2+28),(px2+16,py2+20)])
        pygame.draw.polygon(surf, GBC_BLACK, [(px2+28,py2+40),(px2+8,py2+28),(px2+16,py2+20)], 1)
        pygame.draw.polygon(surf, fol, [(px2+28,py2+32),(px2+48,py2+20),(px2+40,py2+12)])
        pygame.draw.polygon(surf, GBC_BLACK, [(px2+28,py2+32),(px2+48,py2+20),(px2+40,py2+12)], 1)
        pygame.draw.polygon(surf, fol, [(px2+28,py2+20),(px2+18,py2+4),(px2+38,py2+4)])
        pygame.draw.polygon(surf, GBC_BLACK, [(px2+28,py2+20),(px2+18,py2+4),(px2+38,py2+4)], 1)
        if self.plant_water_anim > 0:
            for i in range(3):
                wy = py2 + 10 + i*14 + int(self.t*10)%8
                pygame.draw.rect(surf, GBC_LBLUE, (px2+20+i*6, wy, 6, 8))
        if self.plant_stage < 2 and int(self.t * 2) % 2 == 0:
            shadow_block(surf, GBC_GREEN, px2-8, py2-22, 72, 16, 2)
            draw_text_centered_gbc(surf, "ARROSE!", FONT_TINY, GBC_WHITE, px2+28, py2-14, shadow=False)

    def _draw_recycling(self, surf):
        # 1. Dessiner le déchet cliquable
        if self.trash_active:
            rx, ry = self.trash_rect.x, self.trash_rect.y

            # Afficher l'image correspondante
            if self.trash_type == "paper" and IMG_DECHET_PAPIER:
                surf.blit(IMG_DECHET_PAPIER, (rx, ry))
            elif self.trash_type == "plastic" and IMG_DECHET_PLASTIQUE:
                surf.blit(IMG_DECHET_PLASTIQUE, (rx, ry))
            else:
                # Secours si l'image n'est pas trouvée (bloc bleu ou jaune)
                col = GBC_LBLUE if self.trash_type == "paper" else GBC_LYELLOW
                pxb(surf, col, GBC_BLACK, rx, ry, 40, 40, 2)
                draw_text_centered_gbc(surf, "PAP" if self.trash_type=="paper" else "PLA", FONT_TINY, GBC_BLACK, rx+20, ry+20, shadow=False)

            # Texte d'aide clignotant
            if int(self.t*3)%2==0:
                shadow_block(surf, GBC_DARK, rx-4, ry-22, 80, 16, 2)
                draw_text_centered_gbc(surf, "GLISSE!", FONT_TINY, GBC_WHITE, rx+20, ry-14, shadow=False)

        # 2. Dessiner les deux poubelles
        bx, by = self.bin_paper.x, self.bin_paper.y
        if IMG_POUBELLE_PAPIER:
            surf.blit(IMG_POUBELLE_PAPIER, (bx, by))
        else:
            # Secours si image absente
            pxb(surf, GBC_BLUE, GBC_BLACK, bx, by, 56, 64, 2)
            draw_text_centered_gbc(surf, "PAP", FONT_TINY, GBC_WHITE, bx+28, by+32, shadow=False)

        yx, yy = self.bin_plastic.x, self.bin_plastic.y
        if IMG_POUBELLE_PLASTIQUE:
            surf.blit(IMG_POUBELLE_PLASTIQUE, (yx, yy))
        else:
            # Secours si image absente
            pxb(surf, GBC_YELLOW, GBC_BLACK, yx, yy, 56, 64, 2)
            draw_text_centered_gbc(surf, "PLA", FONT_TINY, GBC_BLACK, yx+28, yy+32, shadow=False)

    def _draw_crisis_overlay(self, surf):
        remaining = self.crisis_duration - self.crisis_timer
        if int(self.t * 6) % 2 == 0:
            pygame.draw.rect(surf, GBC_RED, (60, 95, 875, 518), 5)
        label = "! PIC DE CONSOMMATION !" if self.crisis_type == "pic" else "! CANICULE !"
        sub   = f"ETEINS TOUT ! {remaining:.0f}s" if self.crisis_type == "pic" else f"REFERME LE FRIGO ! {remaining:.0f}s"
        col   = GBC_RED if self.crisis_type == "pic" else GBC_ORANGE
        shadow_block(surf, GBC_DARK, 200, 102, 540, 44, 4)
        pygame.draw.rect(surf, col, (200, 102, 540, 44), 3)
        draw_text_centered_gbc(surf, label, FONT_SMALL, col,      W//2, 118, shadow=False)
        draw_text_centered_gbc(surf, sub,   FONT_TINY,  GBC_WHITE, W//2, 134, shadow=False)
        bar_w = int(540 * remaining / self.crisis_duration)
        pygame.draw.rect(surf, GBC_DARK, (200, 146, 540, 8))
        pygame.draw.rect(surf, col,      (200, 146, bar_w, 8))

    def _draw_combo(self, surf):
        cy = int(H//2 - 60 - (2.0 - self.combo_display_timer) * 20)
        shadow_block(surf, GBC_DARK, W//2-110, cy-30, 220, 60, 5)
        pygame.draw.rect(surf, GBC_YELLOW, (W//2-110, cy-30, 220, 60), 3)
        draw_text_centered_gbc(surf, f"x{self.combo_multiplier}  ECO-FEVER!", FONT_MED, GBC_YELLOW, W//2, cy, shadow=False)
        draw_text_centered_gbc(surf, f"COMBO {self.combo}", FONT_TINY, GBC_LGREEN, W//2, cy+20, shadow=False)

    def _draw_hud(self, x, surf=None):
        if surf is None: surf = screen
        # Panneau principal
        shadow_block(surf, (24, 28, 40), x-8, 88, 318, 548, 5)
        pygame.draw.rect(surf, GBC_YELLOW, (x-8, 88, 318, 548), 3)

        # Titre HUD
        shadow_block(surf, GBC_DARK, x, 96, 302, 30, 3)
        draw_text_centered_gbc(surf, "-- STATS --", FONT_SMALL, GBC_YELLOW, x+151, 111)

        # Score
        pygame.draw.rect(surf, GBC_BLACK, (x, 134, 302, 58))
        pygame.draw.rect(surf, GBC_YELLOW,(x, 134, 302, 58), 2)
        draw_text_centered_gbc(surf, "SCORE", FONT_TINY, GBC_LGRAY, x+151, 148)
        draw_text_centered_gbc(surf, str(self.score), FONT_BIG, GBC_YELLOW, x+151, 172)

        # Temps
        t_col = GBC_RED if self.time_left < 20 else GBC_LGREEN
        pygame.draw.rect(surf, GBC_BLACK, (x, 200, 302, 58))
        pygame.draw.rect(surf, t_col,     (x, 200, 302, 58), 2)
        draw_text_centered_gbc(surf, "TEMPS", FONT_TINY, GBC_LGRAY, x+151, 214)
        mins = int(self.time_left) // 60
        secs = int(self.time_left) % 60
        draw_text_centered_gbc(surf, f"{mins}:{secs:02d}", FONT_BIG, t_col, x+151, 238)

        # Barre santé planète
        pygame.draw.rect(surf, GBC_BLACK, (x, 268, 302, 50))
        pygame.draw.rect(surf, GBC_LGRAY, (x, 268, 302, 50), 2)
        draw_text_centered_gbc(surf, "SANTE PLANETE", FONT_TINY, GBC_LGRAY, x+151, 280)
        hp = max(0, int(self.planet_health))
        # Barre GBC = blocs de 8px
        bar_total = 290
        bar_filled = int(bar_total * hp / 100)
        bar_c = GBC_GREEN if hp > 60 else GBC_YELLOW if hp > 30 else GBC_RED
        pygame.draw.rect(surf, GBC_DARK,  (x+6, 290, bar_total, 16))
        if bar_filled > 0:
            # Blocs de 8px
            for bx in range(0, bar_filled, 10):
                bw = min(8, bar_filled - bx)
                pygame.draw.rect(surf, bar_c, (x+6+bx, 290, bw, 16))
        draw_text_centered_gbc(surf, f"{hp}%", FONT_TINY, GBC_WHITE, x+151, 298)

        # CO2 économisé
        pygame.draw.rect(surf, GBC_BLACK, (x, 326, 302, 50))
        pygame.draw.rect(surf, GBC_GREEN, (x, 326, 302, 50), 2)
        draw_text_centered_gbc(surf, "CO2 ECONOMISE", FONT_TINY, GBC_LGRAY, x+151, 338)
        draw_text_centered_gbc(surf, f"{self.co2_saved:.1f}g", FONT_MED, GBC_LGREEN, x+151, 358)

        # Actions corrigées
        pygame.draw.rect(surf, GBC_BLACK, (x, 384, 302, 50))
        pygame.draw.rect(surf, GBC_GREEN, (x, 384, 302, 50), 2)
        draw_text_centered_gbc(surf, "ACTIONS OK", FONT_TINY, GBC_LGRAY, x+151, 396)
        draw_text_centered_gbc(surf, str(self.total_fixed), FONT_BIG, GBC_GREEN, x+151, 418)

        # Liste objets actifs
        pygame.draw.rect(surf, GBC_BLACK, (x, 442, 302, 186))
        pygame.draw.rect(surf, GBC_RED,   (x, 442, 302, 186), 2)
        draw_text_centered_gbc(surf, "! A CORRIGER !", FONT_TINY, GBC_RED, x+151, 454)
        active_all = [o for o in self.objects_k + self.objects_s if o["active"]]
        emoji_map = {"robinet": "EAU", "frigo": "FRD", "lampe": "LMP",
                     "four": "FEU", "micro_ondes": "MIC", "tv": "TV ",
                     "chargeur": "CHG", "fenetre": "VNT", "lampe_salon": "LMP", "console": "CSL"}
        for i, o in enumerate(active_all[:6]):
            eid = emoji_map.get(o["id"], "???")
            col = GBC_RED if int(self.t*3)%2==0 else GBC_LRED
            shadow_block(surf, GBC_DARK, x+4, 466+i*26, 294, 22, 2)
            draw_text_gbc(surf, f"[{eid}] {o['label'][:22]}", FONT_TINY, col, x+8, 468+i*26)

    # ── RÉSULTAT ─────────────────────────────────────────────────────────────
    def _draw_result(self, surf=None):
        if surf is None: surf = screen
        pixel_checkerboard(surf, (16, 32, 56), (24, 48, 80), 0, 0, W, H, 32)
        pygame.draw.rect(surf, GBC_YELLOW, (16, 16, W-32, H-32), 4)

        medal = "OR" if self.score >= 400 else "ARG" if self.score >= 200 else "ECO"
        shadow_block(surf, GBC_DARK, W//2-240, 40, 480, 72, 5)
        pygame.draw.rect(surf, GBC_YELLOW, (W//2-240, 40, 480, 72), 3)
        draw_text_centered_gbc(surf, f"[{medal}] RESULTAT [{medal}]", FONT_MED, GBC_YELLOW, W//2, 77)

        # Carte stats
        shadow_block(surf, (16, 20, 36), W//2-300, 130, 600, 370, 6)
        pygame.draw.rect(surf, GBC_YELLOW, (W//2-300, 130, 600, 370), 3)

        stats = [
            ("SCORE FINAL",    str(self.score),               GBC_YELLOW),
            ("ACTIONS OK",     str(self.total_fixed),          GBC_GREEN),
            ("CO2 ECONOMISE",  f"{self.co2_saved:.1f}g",       GBC_LGREEN),
            ("SANTE PLANETE",  f"{int(self.planet_health)}%",
             lerp_color(GBC_RED, GBC_GREEN, self.planet_health/100)),
        ]
        for i, (lbl, val, col) in enumerate(stats):
            y = 150 + i * 80
            pygame.draw.rect(surf, GBC_BLACK, (W//2-288, y, 576, 70))
            pygame.draw.rect(surf, col,        (W//2-288, y, 576, 70), 2)
            draw_text_centered_gbc(surf, lbl, FONT_TINY, GBC_LGRAY, W//2, y+14)
            draw_text_centered_gbc(surf, val, FONT_MED,  col,       W//2, y+44)

        if self.planet_health > 75:
            msg = "BRAVO ! TU ES UN ECO-HEROS !"
        elif self.planet_health > 40:
            msg = "BIEN JOUE ! CONTINUE !"
        else:
            msg = "LA TERRE A BESOIN DE TOI !"
        draw_text_centered_gbc(surf, msg, FONT_SMALL, GBC_WHITE, W//2, 530)

        # Bouton rejouer
        btn = pygame.Rect(W//2-130, H-110, 260, 58)
        shadow_block(surf, GBC_GREEN, btn.x, btn.y, btn.w, btn.h, 5)
        pygame.draw.rect(surf, GBC_LGREEN, btn, 3)
        draw_text_centered_gbc(surf, "> REJOUER <", FONT_MED, GBC_WHITE, W//2, H-81)


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    game = EcoGame()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(event.pos)
            if event.type == pygame.MOUSEMOTION:
                game.handle_drag(event.pos)
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                game.handle_release(event.pos)
        game.update()
        game.draw()
        clock.tick(FPS)

if __name__ == "__main__":
    main()