import pygame
import sys
import random
import math
import time

pygame.init()
pygame.mixer.init()

# ── Constantes ──────────────────────────────────────────────────────────────
W, H = 1280, 720
FPS = 60

# ── Palette Game Boy Color ────────────────────────────────────────────────────
# On se limite à des couleurs franches, contrastées, style GBC 8-bit
GBC_BLACK   = (8,   8,   8)
GBC_DARK    = (24,  24,  40)
GBC_WHITE   = (248, 248, 248)
GBC_LGRAY   = (176, 176, 176)
GBC_GRAY    = (104, 104, 104)

# Murs / sol cuisine
GBC_WALL_K  = (248, 224, 152)   # beige chaud
GBC_WALL_K2 = (216, 184, 104)   # ombre mur
GBC_FLOOR_K = (88,  56,  24)    # brun foncé parquet
GBC_FLOOR_K2= (120, 80,  40)    # parquet clair

# Murs / sol salon
GBC_WALL_S  = (152, 200, 248)   # bleu pastel
GBC_WALL_S2 = (104, 152, 216)   # ombre mur
GBC_FLOOR_S = (200, 152, 88)    # plancher chaud
GBC_FLOOR_S2= (232, 184, 120)   # plancher clair

# Objets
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

# ── Polices pixel ─────────────────────────────────────────────────────────────
# On cherche une police monospace/pixel; fallback sur Courier Bold
def _pf(size, bold=True):
    for name in ["Press Start 2P", "Courier New", "Courier", "monospace"]:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            return f
        except Exception:
            pass
    return pygame.font.SysFont(None, size, bold=bold)

FONT_BIG   = _pf(36, True)
FONT_MED   = _pf(22, True)
FONT_SMALL = _pf(16, True)
FONT_TINY  = _pf(13, True)

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("ECO-HEROS – Sauve la Planete !")
clock = pygame.time.Clock()


# ── Helpers GBC ───────────────────────────────────────────────────────────────
def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def px(surf, color, x, y, w, h):
    """Bloc pixel plein style GBC (pas d'arrondi)."""
    pygame.draw.rect(surf, color, (x, y, w, h))

def pxb(surf, color, border_color, x, y, w, h, bw=2):
    """Bloc pixel avec bordure noire épaisse."""
    pygame.draw.rect(surf, color, (x, y, w, h))
    pygame.draw.rect(surf, border_color, (x, y, w, h), bw)

def shadow_block(surf, color, x, y, w, h, sw=4):
    """Bloc avec ombre portée dure (style GBC/NES)."""
    pygame.draw.rect(surf, GBC_BLACK, (x+sw, y+sw, w, h))
    pygame.draw.rect(surf, color,     (x,    y,    w, h))
    pygame.draw.rect(surf, GBC_BLACK, (x,    y,    w, h), 2)

def draw_text_gbc(surf, text, font, color, x, y, shadow=True):
    if shadow:
        s = font.render(text, True, GBC_BLACK)
        surf.blit(s, (x+2, y+2))
    surf.blit(font.render(text, True, color), (x, y))

def draw_text_centered_gbc(surf, text, font, color, cx, cy, shadow=True):
    t = font.render(text, True, color)
    if shadow:
        s = font.render(text, True, GBC_BLACK)
        surf.blit(s, s.get_rect(center=(cx+2, cy+2)))
    surf.blit(t, t.get_rect(center=(cx, cy)))

def blink(period=0.5):
    return int(time.time() / period) % 2 == 0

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
    """Bulle d'alerte pixel art qui clignote."""
    if int(t_now * 4) % 2 == 0:
        return
    S = 20
    shadow_block(surf, GBC_RED, x - S//2, y - S//2, S, S, 3)
    # point d'exclamation
    pygame.draw.rect(surf, GBC_WHITE, (x-2, y-8, 4, 8))
    pygame.draw.rect(surf, GBC_WHITE, (x-2, y+2, 4, 4))


# ── Définition des objets interactifs ────────────────────────────────────────
OBJECTS_KITCHEN = [
    {"id": "robinet",    "label": "Robinet ouvert !",      "fix_label": "Fermer le robinet",
     "tip": "Un robinet ouvert gaspille 12 L/min !",
     "rect": pygame.Rect(100, 280, 100, 110), "active": False, "points": 15, "co2": 1.2},
    {"id": "frigo",      "label": "Frigo ouvert !",        "fix_label": "Fermer le frigo",
     "tip": "Frigo ouvert = 4x plus d'energie !",
     "rect": pygame.Rect(460, 150, 120, 250), "active": False, "points": 20, "co2": 2.0},
    {"id": "lampe",      "label": "Lumiere allumee !",     "fix_label": "Eteindre la lumiere",
     "tip": "Eteins la lumiere en partant !",
     "rect": pygame.Rect(640, 110, 88, 90),  "active": False, "points": 10, "co2": 0.8},
    {"id": "four",       "label": "Four oublie !",         "fix_label": "Eteindre le four",
     "tip": "Four vide allume = gaspillage !",
     "rect": pygame.Rect(260, 310, 150, 120), "active": False, "points": 25, "co2": 3.0},
    {"id": "micro_ondes","label": "Micro-ondes en veille !","fix_label": "Debrancher",
     "tip": "La veille consomme jusqu'a 10W !",
     "rect": pygame.Rect(450, 300, 130, 88), "active": False, "points": 12, "co2": 0.6},
]

OBJECTS_SALON = [
    {"id": "tv",         "label": "TV sans personne !",    "fix_label": "Eteindre la TV",
     "tip": "TV en veille = energie perdue !",
     "rect": pygame.Rect(150, 190, 210, 140), "active": False, "points": 20, "co2": 2.5},
    {"id": "chargeur",   "label": "Chargeur branche !",    "fix_label": "Debrancher",
     "tip": "Chargeur branche = conso en continu !",
     "rect": pygame.Rect(420, 420, 80, 80),  "active": False, "points": 10, "co2": 0.5},
    {"id": "fenetre",    "label": "Fenetre ouverte !",     "fix_label": "Fermer la fenetre",
     "tip": "Fenetre + chauffage = CO2 !",
     "rect": pygame.Rect(610, 150, 140, 190), "active": False, "points": 25, "co2": 3.5},
    {"id": "lampe_salon","label": "Lampe inutile !",       "fix_label": "Eteindre la lampe",
     "tip": "Profite de la lumiere naturelle !",
     "rect": pygame.Rect(810, 190, 88, 170), "active": False, "points": 10, "co2": 0.8},
    {"id": "console",    "label": "Console en veille !",   "fix_label": "Eteindre la console",
     "tip": "Console en veille = autant qu'un frigo !",
     "rect": pygame.Rect(210, 385, 140, 65), "active": False, "points": 15, "co2": 1.5},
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
    mx, my = 448, 298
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
    # Pied
    px(surf, GBC_BROWN,  lsx+20, lsy+160, 8, 44)
    px(surf, GBC_BLACK,  lsx+20, lsy+160, 8, 44)
    # Base
    pxb(surf, GBC_LBROWN, GBC_BLACK, lsx+8, lsy+200, 32, 12, 2)
    # Abat-jour trapèze pixel
    shade_pts = [(lsx, lsy+56), (lsx+48, lsy+56), (lsx+40, lsy), (lsx+8, lsy)]
    pygame.draw.polygon(surf, GBC_LORNG,  shade_pts)
    pygame.draw.polygon(surf, GBC_BLACK,  shade_pts, 2)
    # Ampoule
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
        self._activate_random()

    def _activate_random(self):
        objects = self.objects_k if self.room == "kitchen" else self.objects_s
        inactive = [o for o in objects if not o["active"]]
        if inactive:
            chosen = random.choice(inactive)
            chosen["active"] = True
            self.active_since[chosen["id"]] = time.time()

    def _objects(self):
        return self.objects_k if self.room == "kitchen" else self.objects_s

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
                elapsed = time.time() - self.active_since.get(o["id"], time.time())
                bonus = max(0, int(15 - elapsed))
                pts = o["points"] + bonus
                self.score += pts
                self.co2_saved += o["co2"]
                self.total_fixed += 1
                cx = o["rect"].centerx
                cy = o["rect"].centery - 20
                self.feedback.append((f"+{pts}!", GBC_GREEN,  cx, cy, time.time()))
                self.feedback.append((o["tip"],   GBC_YELLOW, W//2, H - 60, time.time()))

        if pygame.Rect(W-210, 18, 185, 50).collidepoint(pos):
            self.room = "salon" if self.room == "kitchen" else "kitchen"
            self.screen_state = self.room
            self.room_switch_timer = 0

    def draw(self):
        screen.fill(GBC_DARK)
        if self.screen_state == "menu":
            self._draw_menu()
        elif self.screen_state == "result":
            self._draw_result()
        elif self.screen_state in ("kitchen", "salon"):
            self._draw_game()
        pygame.display.flip()

    # ── MENU ─────────────────────────────────────────────────────────────────
    def _draw_menu(self):
        # Fond : damier vert GBC
        pixel_checkerboard(screen, (24, 80, 24), (32, 112, 32), 0, 0, W, H, 32)

        # Bordure décorative
        pygame.draw.rect(screen, GBC_YELLOW, (16, 16, W-32, H-32), 4)
        pygame.draw.rect(screen, GBC_GREEN,  (24, 24, W-48, H-48), 2)

        # Titre bloc pixel
        shadow_block(screen, GBC_DARK,  W//2-280, 60, 560, 80, 6)
        pygame.draw.rect(screen, GBC_YELLOW, (W//2-280, 60, 560, 80), 3)
        draw_text_centered_gbc(screen, "ECO-HEROS", FONT_BIG, GBC_YELLOW, W//2, 100)

        shadow_block(screen, (24, 64, 24), W//2-240, 158, 480, 44, 4)
        draw_text_centered_gbc(screen, "Sauve la Planete !", FONT_MED, GBC_LGREEN, W//2, 180)

        # Instructions en blocs
        for i, line in enumerate([
            "Clique sur les objets qui gaspi-",
            "llent de l'energie pour les eteindre !",
            "Robinet * Frigo * TV * Chargeur...",
        ]):
            draw_text_centered_gbc(screen, line, FONT_TINY, GBC_WHITE, W//2, 240 + i * 26)

        # Bouton JOUER pixel
        btn = pygame.Rect(W//2-130, H//2+30, 260, 64)
        shadow_block(screen, GBC_GREEN, btn.x, btn.y, btn.w, btn.h, 5)
        pygame.draw.rect(screen, GBC_LGREEN, btn, 3)
        draw_text_centered_gbc(screen, "> JOUER <", FONT_MED, GBC_WHITE, W//2, H//2+63)

        # Icônes déco qui rebondissent
        icons = [("EAU", GBC_BLUE), ("FEU", GBC_RED), ("ECO", GBC_GREEN),
                 ("CO2", GBC_GRAY), ("SOL", GBC_YELLOW), ("VIE", GBC_LGREEN)]
        for i, (ic, col) in enumerate(icons):
            ix = 80 + i * 190
            iy = H - 90 + int(12 * math.sin(self.t * 2 + i * 1.1))
            shadow_block(screen, GBC_DARK, ix-4, iy-4, 64, 36, 3)
            pygame.draw.rect(screen, col, (ix-4, iy-4, 64, 36), 2)
            draw_text_centered_gbc(screen, ic, FONT_SMALL, col, ix+28, iy+14, shadow=False)

    # ── JEU ──────────────────────────────────────────────────────────────────
    def _draw_game(self):
        # Fond GBC room frame
        room_rect = pygame.Rect(55, 90, 880, 515)
        pygame.draw.rect(screen, GBC_BLACK, (room_rect.x+4, room_rect.y+4, room_rect.w, room_rect.h))
        pygame.draw.rect(screen, GBC_DARK,  room_rect)
        pygame.draw.rect(screen, GBC_YELLOW, room_rect, 3)

        if self.room == "kitchen":
            draw_kitchen(screen, self.objects_k, self.t)
        else:
            draw_salon(screen, self.objects_s, self.t)

        self._draw_hud(960)

        # Feedbacks flottants
        now = time.time()
        for txt, col, x, y, born in self.feedback:
            age = now - born
            fy2 = int(y - age * 50)
            if len(txt) <= 6:
                lbl = FONT_MED.render(txt, True, col)
                s   = FONT_MED.render(txt, True, GBC_BLACK)
                screen.blit(s,   s.get_rect(center=(x+2, fy2+2)))
                screen.blit(lbl, lbl.get_rect(center=(x, fy2)))
            else:
                if age < 1.8:
                    tip_w = W - 130
                    shadow_block(screen, GBC_DARK, 65, H-72, tip_w, 40, 3)
                    pygame.draw.rect(screen, GBC_YELLOW, (65, H-72, tip_w, 40), 2)
                    draw_text_centered_gbc(screen, txt[:60], FONT_TINY, col, W//2, H-52, shadow=False)

        # Bouton changer de pièce
        other = "SALON" if self.room == "kitchen" else "CUISINE"
        shadow_block(screen, GBC_BLUE, W-210, 18, 185, 50, 4)
        pygame.draw.rect(screen, GBC_LBLUE, (W-210, 18, 185, 50), 2)
        draw_text_centered_gbc(screen, other, FONT_SMALL, GBC_WHITE, W-117, 43, shadow=False)

        # Nom de pièce
        room_label = "CUISINE" if self.room == "kitchen" else "SALON"
        shadow_block(screen, GBC_DARK, 62, 62, 140, 26, 3)
        draw_text_gbc(screen, room_label, FONT_SMALL, GBC_YELLOW, 68, 65)

    # ── HUD GBC ──────────────────────────────────────────────────────────────
    def _draw_hud(self, x):
        # Panneau principal
        shadow_block(screen, (24, 28, 40), x-8, 88, 318, 548, 5)
        pygame.draw.rect(screen, GBC_YELLOW, (x-8, 88, 318, 548), 3)

        # Titre HUD
        shadow_block(screen, GBC_DARK, x, 96, 302, 30, 3)
        draw_text_centered_gbc(screen, "-- STATS --", FONT_SMALL, GBC_YELLOW, x+151, 111)

        # Score
        pygame.draw.rect(screen, GBC_BLACK, (x, 134, 302, 58))
        pygame.draw.rect(screen, GBC_YELLOW,(x, 134, 302, 58), 2)
        draw_text_centered_gbc(screen, "SCORE", FONT_TINY, GBC_LGRAY, x+151, 148)
        draw_text_centered_gbc(screen, str(self.score), FONT_BIG, GBC_YELLOW, x+151, 172)

        # Temps
        t_col = GBC_RED if self.time_left < 20 else GBC_LGREEN
        pygame.draw.rect(screen, GBC_BLACK, (x, 200, 302, 58))
        pygame.draw.rect(screen, t_col,     (x, 200, 302, 58), 2)
        draw_text_centered_gbc(screen, "TEMPS", FONT_TINY, GBC_LGRAY, x+151, 214)
        mins = int(self.time_left) // 60
        secs = int(self.time_left) % 60
        draw_text_centered_gbc(screen, f"{mins}:{secs:02d}", FONT_BIG, t_col, x+151, 238)

        # Barre santé planète
        pygame.draw.rect(screen, GBC_BLACK, (x, 268, 302, 50))
        pygame.draw.rect(screen, GBC_LGRAY, (x, 268, 302, 50), 2)
        draw_text_centered_gbc(screen, "SANTE PLANETE", FONT_TINY, GBC_LGRAY, x+151, 280)
        hp = max(0, int(self.planet_health))
        # Barre GBC = blocs de 8px
        bar_total = 290
        bar_filled = int(bar_total * hp / 100)
        bar_c = GBC_GREEN if hp > 60 else GBC_YELLOW if hp > 30 else GBC_RED
        pygame.draw.rect(screen, GBC_DARK,  (x+6, 290, bar_total, 16))
        if bar_filled > 0:
            # Blocs de 8px
            for bx in range(0, bar_filled, 10):
                bw = min(8, bar_filled - bx)
                pygame.draw.rect(screen, bar_c, (x+6+bx, 290, bw, 16))
        draw_text_centered_gbc(screen, f"{hp}%", FONT_TINY, GBC_WHITE, x+151, 298)

        # CO2 économisé
        pygame.draw.rect(screen, GBC_BLACK, (x, 326, 302, 50))
        pygame.draw.rect(screen, GBC_GREEN, (x, 326, 302, 50), 2)
        draw_text_centered_gbc(screen, "CO2 ECONOMISE", FONT_TINY, GBC_LGRAY, x+151, 338)
        draw_text_centered_gbc(screen, f"{self.co2_saved:.1f}g", FONT_MED, GBC_LGREEN, x+151, 358)

        # Actions corrigées
        pygame.draw.rect(screen, GBC_BLACK, (x, 384, 302, 50))
        pygame.draw.rect(screen, GBC_GREEN, (x, 384, 302, 50), 2)
        draw_text_centered_gbc(screen, "ACTIONS OK", FONT_TINY, GBC_LGRAY, x+151, 396)
        draw_text_centered_gbc(screen, str(self.total_fixed), FONT_BIG, GBC_GREEN, x+151, 418)

        # Liste objets actifs
        pygame.draw.rect(screen, GBC_BLACK, (x, 442, 302, 186))
        pygame.draw.rect(screen, GBC_RED,   (x, 442, 302, 186), 2)
        draw_text_centered_gbc(screen, "! A CORRIGER !", FONT_TINY, GBC_RED, x+151, 454)
        active_all = [o for o in self.objects_k + self.objects_s if o["active"]]
        emoji_map = {"robinet": "EAU", "frigo": "FRD", "lampe": "LMP",
                     "four": "FEU", "micro_ondes": "MIC", "tv": "TV ",
                     "chargeur": "CHG", "fenetre": "VNT", "lampe_salon": "LMP", "console": "CSL"}
        for i, o in enumerate(active_all[:6]):
            eid = emoji_map.get(o["id"], "???")
            col = GBC_RED if int(self.t*3)%2==0 else GBC_LRED
            shadow_block(screen, GBC_DARK, x+4, 466+i*26, 294, 22, 2)
            draw_text_gbc(screen, f"[{eid}] {o['label'][:22]}", FONT_TINY, col, x+8, 468+i*26)

    # ── RÉSULTAT ─────────────────────────────────────────────────────────────
    def _draw_result(self):
        pixel_checkerboard(screen, (16, 32, 56), (24, 48, 80), 0, 0, W, H, 32)
        pygame.draw.rect(screen, GBC_YELLOW, (16, 16, W-32, H-32), 4)

        medal = "OR" if self.score >= 400 else "ARG" if self.score >= 200 else "ECO"
        shadow_block(screen, GBC_DARK, W//2-240, 40, 480, 72, 5)
        pygame.draw.rect(screen, GBC_YELLOW, (W//2-240, 40, 480, 72), 3)
        draw_text_centered_gbc(screen, f"[{medal}] RESULTAT [{medal}]", FONT_MED, GBC_YELLOW, W//2, 77)

        # Carte stats
        shadow_block(screen, (16, 20, 36), W//2-300, 130, 600, 370, 6)
        pygame.draw.rect(screen, GBC_YELLOW, (W//2-300, 130, 600, 370), 3)

        stats = [
            ("SCORE FINAL",    str(self.score),               GBC_YELLOW),
            ("ACTIONS OK",     str(self.total_fixed),          GBC_GREEN),
            ("CO2 ECONOMISE",  f"{self.co2_saved:.1f}g",       GBC_LGREEN),
            ("SANTE PLANETE",  f"{int(self.planet_health)}%",
             lerp_color(GBC_RED, GBC_GREEN, self.planet_health/100)),
        ]
        for i, (lbl, val, col) in enumerate(stats):
            y = 150 + i * 80
            pygame.draw.rect(screen, GBC_BLACK, (W//2-288, y, 576, 70))
            pygame.draw.rect(screen, col,        (W//2-288, y, 576, 70), 2)
            draw_text_centered_gbc(screen, lbl, FONT_TINY, GBC_LGRAY, W//2, y+14)
            draw_text_centered_gbc(screen, val, FONT_MED,  col,       W//2, y+44)

        if self.planet_health > 75:
            msg = "BRAVO ! TU ES UN ECO-HEROS !"
        elif self.planet_health > 40:
            msg = "BIEN JOUE ! CONTINUE !"
        else:
            msg = "LA TERRE A BESOIN DE TOI !"
        draw_text_centered_gbc(screen, msg, FONT_SMALL, GBC_WHITE, W//2, 530)

        # Bouton rejouer
        btn = pygame.Rect(W//2-130, H-110, 260, 58)
        shadow_block(screen, GBC_GREEN, btn.x, btn.y, btn.w, btn.h, 5)
        pygame.draw.rect(screen, GBC_LGREEN, btn, 3)
        draw_text_centered_gbc(screen, "> REJOUER <", FONT_MED, GBC_WHITE, W//2, H-81)


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    game = EcoGame()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(event.pos)
        game.update()
        game.draw()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
