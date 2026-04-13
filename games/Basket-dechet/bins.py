"""
bins.py — Poubelles, déchets et décor de la déchèterie
Tout est dessiné en pur pygame.draw (aucune image externe).
"""

import pygame
import math
from settings import *


class Poubelle:
    def __init__(self, nom, couleur, cx):
        self.nom = nom
        self.couleur = couleur
        self.cx = cx
        self.x = cx - POUBELLE_W // 2
        self.y = HAUTEUR - POUBELLE_H - 10
        self.w = POUBELLE_W
        self.h = POUBELLE_H
        self.flash = 0

    def dessiner(self, surface):
        x, y, w, h = self.x, self.y, self.w, self.h
        c = self.couleur
        cc = tuple(min(255, v + 50) for v in c)
        cf = tuple(max(0, v - 50) for v in c)
        rr = max(10, w // 8)

        # Ombre
        pygame.draw.ellipse(surface, (30, 30, 30), (x - 6, y + h + 4, w + 12, 12))
        # Roues
        for rx in [x + rr + 4, x + w - rr - 4]:
            pygame.draw.circle(surface, (55, 55, 65), (rx, y + h - rr + 4), rr)
            pygame.draw.circle(surface, (100, 100, 110), (rx, y + h - rr + 4), rr // 3)
        # Corps
        corps = [(x+4, y+30), (x+w-4, y+30), (x+w+3, y+h-rr+2), (x-3, y+h-rr+2)]
        pygame.draw.polygon(surface, c, corps)
        pygame.draw.polygon(surface, cf, corps, 3)
        # Reflet
        pygame.draw.polygon(surface, cc,
                            [(x+8, y+34), (x+22, y+34), (x+20, y+h-rr-2), (x+7, y+h-rr-2)])
        # Couvercle + poignée + ouverture
        pygame.draw.rect(surface, cf, (x-3, y+18, w+6, 16), border_radius=4)
        pg_w = w // 3
        pygame.draw.rect(surface, (70, 70, 80),
                         (x + w//2 - pg_w//2, y+8, pg_w, 12), border_radius=5)
        pygame.draw.ellipse(surface, (20, 20, 20), (x + w//4, y+22, w//2, 9))
        # Symbole recyclage
        sx, sy, rad = x + w//2, y + h//2 + 10, max(16, w//5)
        pygame.draw.circle(surface, BLANC, (sx, sy), rad, 3)
        for ang in [90, 210, 330]:
            a = math.radians(ang)
            pt  = (sx + int(rad * math.cos(a)),       sy - int(rad * math.sin(a)))
            pt2 = (sx + int((rad-6)*math.cos(math.radians(ang-30))),
                   sy - int((rad-6)*math.sin(math.radians(ang-30))))
            pt3 = (sx + int((rad-6)*math.cos(math.radians(ang+30))),
                   sy - int((rad-6)*math.sin(math.radians(ang+30))))
            pygame.draw.polygon(surface, BLANC, [pt, pt2, pt3])
        # Étiquette
        font = pygame.font.SysFont("arial", max(11, w//7), bold=True)
        texte = font.render(self.nom, True, BLANC)
        rect_t = texte.get_rect(center=(x + w//2, y + h + 18))
        pygame.draw.rect(surface, cf, rect_t.inflate(14, 7), border_radius=6)
        surface.blit(texte, rect_t)
        # Flash
        if self.flash > 0:
            s = pygame.Surface((w+20, h+20), pygame.SRCALPHA)
            pygame.draw.rect(s, (255, 255, 255, int(self.flash)), (0, 0, w+20, h+20), border_radius=10)
            surface.blit(s, (x-10, y))
            self.flash = max(0, self.flash - 4)

    def contient(self, px, py):
        marge = 30
        return (self.x - marge <= px <= self.x + self.w + marge and
                self.y - 10 <= py <= self.y + self.h + 30)


def dessiner_dechet(surface, nom, x, y, echelle=1.0):
    cx, cy = int(x), int(y)
    def r(v): return max(1, int(v * echelle))

    if nom == "Bouteille plastique":
        pygame.draw.rect(surface, (90, 175, 255), (cx-r(11), cy-r(22), r(22), r(44)), border_radius=r(7))
        pygame.draw.rect(surface, BLANC, (cx-r(5), cy-r(30), r(10), r(10)), border_radius=r(3))
        pygame.draw.line(surface, (170, 215, 255), (cx-r(5), cy-r(14)), (cx-r(5), cy+r(14)), r(2))
        pygame.draw.rect(surface, (200, 225, 255), (cx-r(8), cy-r(4), r(16), r(10)), border_radius=r(2))

    elif nom == "Canette alu":
        pygame.draw.rect(surface, ROUGE, (cx-r(10), cy-r(20), r(20), r(40)), border_radius=r(6))
        pygame.draw.rect(surface, GRIS, (cx-r(10), cy-r(20), r(20), r(7)), border_radius=r(3))
        pygame.draw.ellipse(surface, GRIS_F, (cx-r(4), cy-r(22), r(8), r(5)))

    elif nom == "Journal":
        pygame.draw.rect(surface, (240, 235, 220), (cx-r(20), cy-r(15), r(40), r(30)))
        pygame.draw.rect(surface, NOIR, (cx-r(16), cy-r(12), r(32), r(5)))
        for i in range(4):
            pygame.draw.line(surface, GRIS_F, (cx-r(16), cy-r(4)+r(i*6)), (cx+r(16), cy-r(4)+r(i*6)), 1)
        pygame.draw.rect(surface, GRIS_F, (cx-r(20), cy-r(15), r(40), r(30)), 1)

    elif nom == "Carton de lait":
        pygame.draw.rect(surface, BLANC, (cx-r(12), cy-r(22), r(24), r(42)), border_radius=r(3))
        pygame.draw.polygon(surface, (230, 230, 240), [(cx-r(12), cy-r(22)), (cx, cy-r(30)), (cx+r(12), cy-r(22))])
        pygame.draw.rect(surface, BLEU, (cx-r(9), cy-r(8), r(18), r(14)), border_radius=r(2))

    elif nom == "Trognon de pomme":
        pygame.draw.ellipse(surface, (175, 140, 80), (cx-r(9), cy-r(16), r(18), r(32)))
        pygame.draw.line(surface, MARRON_F, (cx, cy-r(16)), (cx+r(3), cy-r(24)), r(2))
        pygame.draw.ellipse(surface, VERT_BIN, (cx+r(2), cy-r(26), r(9), r(5)))

    elif nom == "Peau de banane":
        pygame.draw.ellipse(surface, (235, 210, 50), (cx-r(20), cy-r(7), r(40), r(14)))
        pygame.draw.ellipse(surface, (225, 200, 40), (cx-r(6), cy-r(20), r(12), r(22)))

    elif nom == "Bouteille en verre":
        pygame.draw.rect(surface, (95, 175, 95), (cx-r(11), cy-r(18), r(22), r(36)), border_radius=r(5))
        pygame.draw.rect(surface, (75, 155, 75), (cx-r(5), cy-r(28), r(10), r(12)), border_radius=r(3))
        pygame.draw.rect(surface, BLANC, (cx-r(8), cy-r(2), r(16), r(9)), border_radius=r(2))

    elif nom == "Bocal en verre":
        pygame.draw.rect(surface, (175, 215, 200), (cx-r(14), cy-r(14), r(28), r(30)), border_radius=r(4))
        pygame.draw.rect(surface, (195, 170, 55), (cx-r(14), cy-r(18), r(28), r(7)), border_radius=r(2))

    elif nom == "Ampoule grillée":
        pygame.draw.circle(surface, (255, 255, 215), (cx, cy-r(6)), r(14))
        pygame.draw.circle(surface, (225, 225, 195), (cx, cy-r(6)), r(14), r(2))
        pygame.draw.rect(surface, GRIS, (cx-r(6), cy+r(7), r(12), r(12)), border_radius=r(2))
        pygame.draw.lines(surface, ORANGE, False, [(cx-r(3), cy+r(4)), (cx, cy-r(10)), (cx+r(3), cy+r(4))], 1)

    elif nom == "Sac plastique":
        pts = [(cx, cy-r(20)), (cx+r(16), cy-r(6)), (cx+r(12), cy+r(16)),
               (cx-r(11), cy+r(13)), (cx-r(16), cy-r(2))]
        pygame.draw.polygon(surface, (215, 215, 225), pts)
        pygame.draw.polygon(surface, GRIS, pts, r(2))
        pygame.draw.arc(surface, GRIS, (cx-r(8), cy-r(24), r(16), r(10)), 0, math.pi, r(2))


def _dessiner_immeuble(surface, x, y_base, largeur, hauteur, couleur):
    pygame.draw.rect(surface, couleur, (x, y_base - hauteur, largeur, hauteur))
    pygame.draw.rect(surface, tuple(max(0, v-30) for v in couleur),
                     (x + largeur, y_base - hauteur, largeur//6, hauteur))
    pygame.draw.rect(surface, (150, 150, 160), (x, y_base - hauteur, largeur, hauteur), 1)
    fw, fh = max(8, largeur//6), max(10, hauteur//10)
    for col in range(max(2, largeur//(fw+6))):
        for row in range(max(2, hauteur//(fh+8))):
            fc = (200, 220, 235) if (col+row) % 3 != 0 else (120, 135, 155)
            pygame.draw.rect(surface, fc, (x+5+col*(fw+6), y_base-hauteur+8+row*(fh+8), fw, fh))


def _dessiner_tas_dechets(surface, cx, y_base):
    pts = [(cx-110, y_base), (cx-80, y_base-55), (cx-30, y_base-80),
           (cx+20, y_base-70), (cx+60, y_base-90), (cx+100, y_base-60), (cx+130, y_base)]
    pygame.draw.polygon(surface, (100, 75, 50), pts)
    pygame.draw.rect(surface, (160, 120, 70), (cx-70, y_base-75, 45, 8), border_radius=2)
    pygame.draw.rect(surface, (200, 60, 50), (cx+40, y_base-62, 14, 24), border_radius=4)
    pygame.draw.polygon(surface, (220, 215, 80),
                        [(cx+75, y_base-48), (cx+95, y_base-40), (cx+90, y_base-20), (cx+70, y_base-22)])
    pygame.draw.rect(surface, (180, 140, 80), (cx-50, y_base-30, 30, 20))


def _dessiner_camion_benne(surface, x, y_base):
    # Benne
    pygame.draw.rect(surface, (100, 115, 140), (x+60, y_base-110, 150, 90), border_radius=4)
    pygame.draw.rect(surface, (75, 90, 115),   (x+60, y_base-110, 150, 90), 2, border_radius=4)
    # Cabine
    pygame.draw.rect(surface, (230, 160, 30), (x, y_base-95, 75, 75), border_radius=5)
    pygame.draw.rect(surface, (190, 130, 20), (x, y_base-95, 75, 75), 2, border_radius=5)
    pygame.draw.rect(surface, (185, 220, 240), (x+10, y_base-85, 57, 30), border_radius=3)
    pygame.draw.rect(surface, (185, 220, 240), (x+8,  y_base-47, 55, 16), border_radius=2)
    pygame.draw.rect(surface, (255, 245, 150), (x+3,  y_base-75, 14, 10), border_radius=2)
    # Châssis + roues
    pygame.draw.rect(surface, (80, 80, 90), (x, y_base-25, 220, 18), border_radius=2)
    for rx in [x+30, x+80, x+155, x+195]:
        pygame.draw.circle(surface, (40, 40, 45),   (rx, y_base-14), 22)
        pygame.draw.circle(surface, (65, 65, 75),   (rx, y_base-14), 22, 3)
        pygame.draw.circle(surface, (110, 110, 120),(rx, y_base-14), 7)
    # Fumée
    pygame.draw.rect(surface, (90, 90, 100), (x+220, y_base-55, 7, 30), border_radius=3)
    for fy, fa in [(y_base-70, 80), (y_base-85, 45)]:
        s = pygame.Surface((20, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (200, 200, 200, fa), (0, 0, 20, 14))
        surface.blit(s, (x+218, fy))


def dessiner_environnement(surface):
    sol_y = HAUTEUR - POUBELLE_H - 55

    # Ciel dégradé chaud
    for i in range(sol_y):
        t = i / max(1, sol_y)
        if t < 0.45:
            tt = t / 0.45
            col = (int(245-45*tt), int(245-30*tt), 255)
        elif t < 0.75:
            tt = (t-0.45)/0.30
            col = (int(245-20*tt), int(200-40*tt), int(170+30*tt))
        else:
            tt = (t-0.75)/0.25
            col = (int(225-80*tt), int(160-30*tt), int(200+20*tt))
        pygame.draw.line(surface, col, (0, i), (LARGEUR, i))

    # Soleil
    pygame.draw.circle(surface, (255, 252, 210), (LARGEUR//2+40, sol_y - int(HAUTEUR*0.28)), 22)

    # Immeubles
    for bx, bh, bw, bcol in [
        (LARGEUR//2-60,  int(HAUTEUR*.55), 80, (215,218,225)),
        (LARGEUR//2+30,  int(HAUTEUR*.65), 70, (205,210,218)),
        (LARGEUR//2-150, int(HAUTEUR*.48), 60, (218,220,228)),
        (LARGEUR//2+110, int(HAUTEUR*.50), 55, (210,215,222)),
        (LARGEUR//2+175, int(HAUTEUR*.42), 50, (220,222,230)),
        (LARGEUR//2-225, int(HAUTEUR*.38), 48, (215,218,226)),
    ]:
        _dessiner_immeuble(surface, bx, sol_y, bw, bh, bcol)

    # Herbe
    pygame.draw.rect(surface, (85, 155, 65), (0, sol_y, LARGEUR, HAUTEUR - sol_y))
    pygame.draw.rect(surface, (65, 130, 50), (0, sol_y, LARGEUR, 6))
    for gx in range(0, LARGEUR, 18):
        pygame.draw.polygon(surface, (95, 170, 72),
                            [(gx, sol_y), (gx+5, sol_y-(4+gx%7)), (gx+10, sol_y)])

    # Tas de déchets + camion
    _dessiner_tas_dechets(surface, LARGEUR // 6, sol_y)
    _dessiner_camion_benne(surface, LARGEUR - 290, sol_y)

    # Bande goudron
    pygame.draw.rect(surface, (70, 70, 75), (0, sol_y, LARGEUR, 10))
    for lx in range(0, LARGEUR, 40):
        pygame.draw.rect(surface, (210, 200, 100), (lx, sol_y+3, 20, 4))