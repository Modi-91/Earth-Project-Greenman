"""
eco_basket.py — Jeu éducatif Éco-Basket (fichier unique)
Lance les déchets dans la bonne poubelle !
Usage : pip install pygame && python eco_basket.py
"""

import pygame
import sys
import math
import random

# ═══════════════════════════════════════════════════════════════
#  SETTINGS
# ═══════════════════════════════════════════════════════════════
LARGEUR, HAUTEUR = 1024, 700
FPS              = 60
TITRE            = "Éco-Basket — Trie tes déchets !"

BLANC     = (255, 255, 255)
NOIR      = ( 30,  30,  30)
ROUGE     = (220,  60,  50)
BLEU      = ( 70, 130, 200)
JAUNE     = (255, 215,   0)
JAUNE_BIN = (200, 168,   0)
MARRON    = (122,  78,  26)
MARRON_F  = (100,  60,  30)
VERT_BIN  = ( 30, 122,  46)
NOIR_BIN  = ( 58,  58,  64)
GRIS      = (180, 180, 180)
GRIS_F    = (110, 110, 110)
ORANGE    = (255, 160,  40)
VERT_ARBRE= ( 50, 130,  50)

OBJECTIF     = 10
POS_DEPART   = (LARGEUR // 2, 575)
VITESSE_ANIM = 0.017
POUBELLE_Y   = 175
POUBELLE_W   = 88
POUBELLE_H   = 105

BINS = [
    ("Recyclable",     JAUNE_BIN, 155),
    ("Organique",      MARRON,    365),
    ("Verre",          VERT_BIN,  575),
    ("Non-recyclable", NOIR_BIN,  785),
]

DECHETS = [
    ("Bouteille plastique", 0),
    ("Canette alu",         0),
    ("Journal",             0),
    ("Carton de lait",      0),
    ("Trognon de pomme",    1),
    ("Peau de banane",      1),
    ("Bouteille en verre",  2),
    ("Bocal en verre",      2),
    ("Ampoule grillée",     3),
    ("Sac plastique",       3),
]


# ═══════════════════════════════════════════════════════════════
#  PHYSIQUE
# ═══════════════════════════════════════════════════════════════
class Trajectoire:
    def __init__(self):
        self.x0 = self.y0 = self.cible_x = self.cible_y = 0
        self.t        = 0.0
        self.terminee = False
        self.pos      = (0, 0, 1.0)

    def lancer(self, x0, y0, cible_x, cible_y):
        self.x0, self.y0     = x0, y0
        self.cible_x, self.cible_y = cible_x, cible_y
        self.t        = 0.0
        self.terminee = False

    def maj(self):
        self.t = min(1.0, self.t + VITESSE_ANIM)
        t = self.t
        x = self.x0 + (self.cible_x - self.x0) * t
        y = self.y0 + (self.cible_y - self.y0) * t - 4 * 200 * t * (1 - t)
        e = 1.0 - 0.4 * t
        self.pos = (x, y, e)
        if self.t >= 1.0:
            self.terminee = True
        return self.pos

    @staticmethod
    def apercu(x0, y0, cx, cy, nb_pts=30):
        pts = []
        for i in range(nb_pts):
            t = i / (nb_pts - 1)
            x = x0 + (cx - x0) * t
            y = y0 + (cy - y0) * t - 4 * 200 * t * (1 - t)
            pts.append((int(x), int(y)))
        return pts


# ═══════════════════════════════════════════════════════════════
#  PARTICULE
# ═══════════════════════════════════════════════════════════════
class Particule:
    def __init__(self, x, y, couleur):
        a = random.uniform(0, 2 * math.pi)
        v = random.uniform(1.5, 5)
        self.x, self.y = x, y
        self.vx  = math.cos(a) * v
        self.vy  = math.sin(a) * v - 2
        self.vie = random.randint(25, 50)
        self.couleur = couleur
        self.rayon   = random.randint(3, 7)

    def maj(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += 0.12
        self.vie -= 1

    def dessiner(self, surface):
        if self.vie <= 0:
            return
        alpha = int(255 * self.vie / 50)
        taille = self.rayon * 2
        s = pygame.Surface((taille, taille), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.couleur, alpha),
                           (self.rayon, self.rayon), self.rayon)
        surface.blit(s, (int(self.x) - self.rayon,
                         int(self.y) - self.rayon))


# ═══════════════════════════════════════════════════════════════
#  POUBELLE
# ═══════════════════════════════════════════════════════════════
class Poubelle:
    def __init__(self, nom, couleur, cx):
        self.nom     = nom
        self.couleur = couleur
        self.cx      = cx
        self.x       = cx - POUBELLE_W // 2
        self.y       = POUBELLE_Y
        self.w       = POUBELLE_W
        self.h       = POUBELLE_H
        self.flash   = 0

    def dessiner(self, surface):
        x, y, w, h = self.x, self.y, self.w, self.h
        c  = self.couleur
        cl = tuple(min(255, v + 50) for v in c)
        cd = tuple(max(0,   v - 40) for v in c)

        # Ombre
        omb = pygame.Surface((w + 20, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(omb, (0, 0, 0, 80), (0, 0, w + 20, 16))
        surface.blit(omb, (x - 10, y + h + 4))

        # Flash
        if self.flash > 0:
            sf = pygame.Surface((w + 20, h + 14), pygame.SRCALPHA)
            pygame.draw.rect(sf, (255, 255, 150, int(self.flash * 0.45)),
                             (0, 0, w + 20, h + 14), border_radius=10)
            surface.blit(sf, (x - 10, y - 4))

        # Corps
        corps = [(x+5,y+16),(x+w-5,y+16),(x+w+2,y+h),(x-2,y+h)]
        pygame.draw.polygon(surface, c, corps)
        pygame.draw.polygon(surface, cd, corps, 2)

        # Reflet
        reflet = [(x+9,y+20),(x+20,y+20),(x+18,y+h-4),(x+6,y+h-4)]
        pygame.draw.polygon(surface, cl, reflet)

        # Couvercle
        pygame.draw.rect(surface, cd, (x-2, y+9, w+4, 10), border_radius=3)
        pygame.draw.rect(surface, GRIS, (self.cx-10, y+4, 20, 8), border_radius=4)
        pygame.draw.ellipse(surface, (0,0,0), (self.cx-w//4, y+11, w//2, 8))

        # Symbole recyclage
        ry = y + h//2 + 8
        pygame.draw.circle(surface, (200,200,200), (self.cx, ry), 12, 2)
        for deg in [0, 120, 240]:
            rad = math.radians(deg)
            px2 = self.cx + int(12*math.cos(rad))
            py2 = ry      + int(12*math.sin(rad))
            pygame.draw.circle(surface, (180,180,180), (px2, py2), 3)

        # Étiquette
        font = pygame.font.SysFont("arial", 12, bold=True)
        texte = font.render(self.nom, True, BLANC)
        rect  = texte.get_rect(center=(self.cx, y+h+18))
        bg = pygame.Surface((rect.w+14, 20), pygame.SRCALPHA)
        pygame.draw.rect(bg, (*c, 220), (0,0,rect.w+14,20), border_radius=5)
        surface.blit(bg, (rect.x-7, rect.y-1))
        surface.blit(texte, rect)

        self.flash = max(0, self.flash - 4)

    def contient(self, px, py):
        m = 30
        return (self.x-m <= px <= self.x+self.w+m and
                self.y-10 <= py <= self.y+self.h+30)


# ═══════════════════════════════════════════════════════════════
#  DESSIN DES DÉCHETS
# ═══════════════════════════════════════════════════════════════
def dessiner_dechet(surface, nom, x, y, echelle=1.0):
    cx, cy = int(x), int(y)
    def r(v): return max(1, int(v * echelle))

    if nom == "Bouteille plastique":
        pygame.draw.rect(surface, (90,175,255),
                         (cx-r(11), cy-r(22), r(22), r(44)), border_radius=r(7))
        pygame.draw.rect(surface, BLANC,
                         (cx-r(5), cy-r(30), r(10), r(10)), border_radius=r(3))
        pygame.draw.line(surface, (170,215,255),
                         (cx-r(5), cy-r(14)), (cx-r(5), cy+r(14)), r(2))
        pygame.draw.rect(surface, (200,225,255),
                         (cx-r(8), cy-r(4), r(16), r(10)), border_radius=r(2))

    elif nom == "Canette alu":
        pygame.draw.rect(surface, ROUGE,
                         (cx-r(10), cy-r(20), r(20), r(40)), border_radius=r(6))
        pygame.draw.rect(surface, GRIS,
                         (cx-r(10), cy-r(20), r(20), r(7)), border_radius=r(3))
        pygame.draw.ellipse(surface, GRIS_F,
                            (cx-r(4), cy-r(22), r(8), r(5)))
        pygame.draw.line(surface, (255,120,120),
                         (cx-r(7), cy+r(2)), (cx+r(7), cy+r(2)), r(2))

    elif nom == "Journal":
        pygame.draw.rect(surface, (240,235,220),
                         (cx-r(20), cy-r(15), r(40), r(30)))
        pygame.draw.rect(surface, NOIR,
                         (cx-r(16), cy-r(12), r(32), r(5)))
        for i in range(4):
            yy = cy - r(4) + r(i*6)
            pygame.draw.line(surface, GRIS_F,
                             (cx-r(16), yy), (cx+r(16), yy), 1)
        pygame.draw.rect(surface, GRIS_F,
                         (cx-r(20), cy-r(15), r(40), r(30)), 1)

    elif nom == "Carton de lait":
        pygame.draw.rect(surface, BLANC,
                         (cx-r(12), cy-r(22), r(24), r(42)), border_radius=r(3))
        pygame.draw.polygon(surface, (230,230,240),
                            [(cx-r(12),cy-r(22)),(cx,cy-r(30)),(cx+r(12),cy-r(22))])
        pygame.draw.rect(surface, BLEU,
                         (cx-r(9), cy-r(8), r(18), r(14)), border_radius=r(2))
        pygame.draw.rect(surface, GRIS,
                         (cx-r(12), cy-r(22), r(24), r(42)), 1, border_radius=r(3))

    elif nom == "Trognon de pomme":
        pygame.draw.ellipse(surface, (175,140,80),
                            (cx-r(9), cy-r(16), r(18), r(32)))
        pygame.draw.line(surface, MARRON_F,
                         (cx, cy-r(16)), (cx+r(3), cy-r(24)), r(2))
        pygame.draw.ellipse(surface, VERT_ARBRE,
                            (cx+r(2), cy-r(26), r(9), r(5)))
        for dy in [0, r(6)]:
            pygame.draw.circle(surface, MARRON_F, (cx-r(2), cy+dy), r(2))

    elif nom == "Peau de banane":
        pygame.draw.ellipse(surface, (235,210,50),
                            (cx-r(20), cy-r(7), r(40), r(14)))
        pygame.draw.ellipse(surface, (225,200,40),
                            (cx-r(6), cy-r(20), r(12), r(22)))
        pygame.draw.circle(surface, (150,125,20), (cx+r(8), cy), r(2))
        pygame.draw.circle(surface, (150,125,20), (cx-r(8), cy+r(2)), r(2))

    elif nom == "Bouteille en verre":
        pygame.draw.rect(surface, (95,175,95),
                         (cx-r(11), cy-r(18), r(22), r(36)), border_radius=r(5))
        pygame.draw.rect(surface, (75,155,75),
                         (cx-r(5), cy-r(28), r(10), r(12)), border_radius=r(3))
        pygame.draw.line(surface, (155,225,155),
                         (cx-r(6), cy-r(10)), (cx-r(6), cy+r(12)), r(2))
        pygame.draw.rect(surface, BLANC,
                         (cx-r(8), cy-r(2), r(16), r(9)), border_radius=r(2))

    elif nom == "Bocal en verre":
        pygame.draw.rect(surface, (175,215,200),
                         (cx-r(14), cy-r(14), r(28), r(30)), border_radius=r(4))
        pygame.draw.rect(surface, (195,170,55),
                         (cx-r(14), cy-r(18), r(28), r(7)), border_radius=r(2))
        pygame.draw.rect(surface, (215,240,230),
                         (cx-r(10), cy-r(10), r(4), r(22)))

    elif nom == "Ampoule grillée":
        pygame.draw.circle(surface, (255,255,215), (cx, cy-r(6)), r(14))
        pygame.draw.circle(surface, (225,225,195), (cx, cy-r(6)), r(14), r(2))
        pygame.draw.rect(surface, GRIS,
                         (cx-r(6), cy+r(7), r(12), r(12)), border_radius=r(2))
        pygame.draw.lines(surface, ORANGE, False,
                          [(cx-r(3), cy+r(4)),(cx, cy-r(10)),(cx+r(3), cy+r(4))], 1)

    elif nom == "Sac plastique":
        pts = [(cx, cy-r(20)),(cx+r(16), cy-r(6)),(cx+r(12), cy+r(16)),
               (cx-r(11), cy+r(13)),(cx-r(16), cy-r(2))]
        pygame.draw.polygon(surface, (215,215,225), pts)
        pygame.draw.polygon(surface, GRIS, pts, r(2))
        pygame.draw.arc(surface, GRIS,
                        (cx-r(8), cy-r(24), r(16), r(10)), 0, math.pi, r(2))


# ═══════════════════════════════════════════════════════════════
#  ENVIRONNEMENT — déchèterie coucher de soleil
# ═══════════════════════════════════════════════════════════════
def _grad(stops, t):
    for i in range(len(stops)-1):
        t0, c0 = stops[i]
        t1, c1 = stops[i+1]
        if t0 <= t <= t1:
            f = (t-t0)/(t1-t0)
            return tuple(int(c0[j]+(c1[j]-c0[j])*f) for j in range(3))
    return stops[-1][1]


def dessiner_environnement(surface):
    W, H = surface.get_size()
    horizon = int(H * 0.58)

    # Ciel dégradé coucher de soleil
    ciel = [(0.00,(26,26,62)),(0.30,(61,32,96)),
            (0.60,(192,85,58)),(0.85,(240,146,58)),(1.00,(255,213,128))]
    for y in range(horizon + 10):
        pygame.draw.line(surface, _grad(ciel, y/max(1,horizon)), (0,y), (W,y))

    # Soleil
    sun_x, sun_y = int(W*0.72), int(H*0.52)
    for rad in range(110, 0, -1):
        t = rad/110
        if   t > 0.7: col=(255,136,0,int(200*(1-t)/0.3))
        elif t > 0.3:
            f=(t-0.3)/0.4
            col=(255,int(221+(136-221)*f),int(68-68*f),200)
        else:          col=(255,245,160,200)
        s=pygame.Surface((rad*2,rad*2),pygame.SRCALPHA)
        pygame.draw.circle(s,col,(rad,rad),rad)
        surface.blit(s,(sun_x-rad,sun_y-rad))

    # Étoiles
    for sx,sy in [(40,30),(120,18),(200,45),(280,12),(380,28),
                  (500,40),(570,15),(680,35),(730,20),(770,50)]:
        pygame.draw.circle(surface,(240,240,255),(sx,sy),2)

    # Nuages
    for nx,ny in [(80,65),(260,45),(450,70),(620,50)]:
        ns=pygame.Surface((120,50),pygame.SRCALPHA)
        for dx,dy,rw,rh in [(-28,0,45,20),(-5,-12,35,18),(20,2,30,16)]:
            pygame.draw.ellipse(ns,(60,20,80,140),(60+dx,25+dy,rw,rh))
        surface.blit(ns,(nx-60,ny-25))

    # Sol béton
    for y in range(horizon, H):
        t=(y-horizon)/max(1,H-horizon)
        pygame.draw.line(surface,
                         (int(42-30*t),int(34-24*t),int(24-14*t)),
                         (0,y),(W,y))

    # Horizon lumineux
    hl=pygame.Surface((W,8),pygame.SRCALPHA)
    hl.fill((255,160,60,45))
    surface.blit(hl,(0,int(H*0.575)))

    # Fissures béton
    for x1,y1,x2,y2 in [(50,int(H*.65),150,int(H*.68)),
                          (200,int(H*.72),320,int(H*.70)),
                          (400,int(H*.66),500,int(H*.69)),
                          (600,int(H*.75),700,int(H*.72)),
                          (100,int(H*.80),180,int(H*.78)),
                          (500,int(H*.82),620,int(H*.85))]:
        mx,my=(x1+x2)//2+10,(y1+y2)//2-5
        pygame.draw.line(surface,(0,0,0),(x1,y1),(mx,my),1)
        pygame.draw.line(surface,(0,0,0),(mx,my),(x2,y2),1)

    # Flaques d'huile
    for ox,oy,rw,rh in [(180,int(H*.63),55,10),
                          (520,int(H*.68),40,8),
                          (680,int(H*.61),35,7)]:
        sf=pygame.Surface((rw*2,rh*2),pygame.SRCALPHA)
        pygame.draw.ellipse(sf,(120,80,255,50),(0,0,rw*2,rh*2))
        pygame.draw.ellipse(sf,(255,80,120,40),(rw//4,rh//4,rw,rh))
        pygame.draw.ellipse(sf,(80,200,180,30),(rw//2,rh//2,rw//2,rh//2))
        surface.blit(sf,(ox-rw,oy-rh))

    # Usine silhouette
    UC = (14,12,20)
    pygame.draw.rect(surface,UC,(20,int(H*.28),160,int(H*.32)))
    for tx in range(20,180,20):
        pygame.draw.polygon(surface,UC,
                            [(tx,int(H*.28)),(tx+10,int(H*.28)-18),(tx+20,int(H*.28))])
    for cx2,cy2,cw,ch in [(35,int(H*.28)-40,10,40),(75,int(H*.28)-55,12,55),
                           (115,int(H*.28)-35,10,35),(145,int(H*.28)-48,11,48)]:
        for s2 in range(3):
            sf2=pygame.Surface((30,30),pygame.SRCALPHA)
            pygame.draw.circle(sf2,(80,50,100,max(0,38-s2*10)),(15,15),10+s2*4)
            surface.blit(sf2,(cx2+cw//2-15,cy2-30-s2*18))
        pygame.draw.rect(surface,UC,(cx2,cy2,cw,ch))
    for wx,wy,ww,wh,wc in [
        (30,int(H*.31),16,12,(255,200,80,230)),(55,int(H*.31),16,12,(200,140,255,180)),
        (30,int(H*.38),16,12,(255,120,80,204)),(55,int(H*.38),16,12,(255,200,80,230)),
        (85,int(H*.31),16,12,(200,140,255,180)),(110,int(H*.31),16,12,(255,200,80,230)),
        (85,int(H*.38),16,12,(255,120,80,204)),(140,int(H*.38),16,12,(200,140,255,180))]:
        sf3=pygame.Surface((ww,wh),pygame.SRCALPHA)
        sf3.fill(wc); surface.blit(sf3,(wx,wy))
        pygame.draw.line(surface,(0,0,0),(wx+ww//2,wy),(wx+ww//2,wy+wh),1)
        pygame.draw.line(surface,(0,0,0),(wx,wy+wh//2),(wx+ww,wy+wh//2),1)

    # Grue
    GC=(26,18,32)
    mat_x=int(W*0.62)
    pygame.draw.rect(surface,GC,(mat_x-6,int(H*.08),12,int(H*.52)))
    pygame.draw.rect(surface,GC,(int(W*.38),int(H*.08),int(W*.28),10))
    pygame.draw.rect(surface,GC,(int(W*.38),int(H*.08),40,22))
    cbx=int(W*0.62+W*0.16)
    pygame.draw.line(surface,(42,30,48),(cbx,int(H*.08)+10),(cbx,int(H*.08)+80),3)
    gy3=int(H*.08)+80
    pygame.draw.circle(surface,(42,30,48),(cbx,gy3),14)
    sa=pygame.Surface((16,16),pygame.SRCALPHA)
    pygame.draw.circle(sa,(255,100,50,128),(8,8),8)
    surface.blit(sa,(cbx-8,gy3-8))
    pygame.draw.rect(surface,GC,(cbx-10,gy3+14,20,24),border_radius=3)
    for ly in [gy3+20,gy3+28,gy3+34]:
        pygame.draw.line(surface,(46,32,48),(cbx-10,ly),(cbx+10,ly),2)

    # Voitures écrasées
    for vx,vy,vw,vh in [(160,int(H*.72),95,28),(168,int(H*.72)-24,88,26),
                          (174,int(H*.72)-46,78,24)]:
        pygame.draw.rect(surface,(28,20,24),(vx,vy,vw,vh),border_radius=4)
        sv=pygame.Surface((vw,vh),pygame.SRCALPHA)
        pygame.draw.rect(sv,(255,100,50,38),(0,0,vw,vh),1,border_radius=4)
        surface.blit(sv,(vx,vy))
    for rx,ry2,rr in [(162,int(H*.72)+10,10),(240,int(H*.72)+10,10),
                       (165,int(H*.72)-14,9),(242,int(H*.72)-14,9)]:
        pygame.draw.circle(surface,(17,17,17),(rx,ry2),rr)
        pygame.draw.circle(surface,(42,32,32),(rx,ry2),rr,2)

    # Pneus
    TC=[(26,16,8),(35,21,8),(18,12,5)]
    for i,(tx2,ty2,tr2) in enumerate([(310,int(H*.64),22),(338,int(H*.645),20),
        (324,int(H*.622),18),(302,int(H*.627),16),(348,int(H*.628),15),
        (318,int(H*.604),14),(336,int(H*.606),13)]):
        pygame.draw.circle(surface,TC[i%3],(tx2,ty2),tr2)
        pygame.draw.circle(surface,(0,0,0),(tx2,ty2),tr2,2)
        pygame.draw.circle(surface,(10,8,5),(tx2,ty2),int(tr2*.42))

    # Barils
    for bx2,by2 in [(430,int(H*.63)),(455,int(H*.63)),(478,int(H*.63))]:
        pygame.draw.rect(surface,(90,42,16),(bx2,by2,18,32),border_radius=3)
        pygame.draw.rect(surface,(58,26,8),(bx2,by2,18,32),2,border_radius=3)
        for ly2 in [by2+8,by2+16,by2+24]:
            pygame.draw.line(surface,(0,0,0),(bx2,ly2),(bx2+18,ly2),1)

    # Grillage
    gy4=int(H*.575)
    gs=pygame.Surface((W,45),pygame.SRCALPHA)
    gs.fill((60,40,80,178))
    for gx4 in range(0,W,18):
        pygame.draw.line(gs,(80,55,100,178),(gx4,0),(gx4,44),1)
    for dy4 in range(0,45,12):
        pygame.draw.line(gs,(80,55,100,178),(0,dy4),(W,dy4),1)
    surface.blit(gs,(0,gy4-30))
    for px2 in [0,200,430,680,W-4]:
        pygame.draw.rect(surface,(26,18,40),(px2-4,gy4-38,8,50))

    # Panneau
    pygame.draw.rect(surface,(26,18,40),(22,gy4-52,140,32))
    pygame.draw.rect(surface,(255,140,50),(22,gy4-52,140,32),2)
    fp=pygame.font.SysFont("arial",13,bold=True)
    surface.blit(fp.render("DÉCHÈTERIE",True,(255,170,68)),(32,gy4-45))

    # Lampadaires
    for lx2,ly2 in [(560,int(H*.38)),(720,int(H*.40))]:
        pygame.draw.rect(surface,(26,18,40),(lx2-3,ly2,6,H-ly2))
        pygame.draw.rect(surface,(26,18,40),(lx2-3,ly2,30,5))
        ls=pygame.Surface((130,130),pygame.SRCALPHA)
        for lr in range(60,0,-1):
            pygame.draw.circle(ls,(255,180,60,int(90*(1-lr/60))),(65,65),lr)
        surface.blit(ls,(lx2-38,ly2-60))
        pygame.draw.circle(surface,(255,224,102),(lx2+27,ly2+3),5)

    # Dalle sous les poubelles
    pygame.draw.rect(surface,(42,34,24),
                     (40,POUBELLE_Y+POUBELLE_H+2,W-80,24))
    pygame.draw.rect(surface,(255,140,50),
                     (40,POUBELLE_Y+POUBELLE_H+2,W-80,24),1)
    for dx2 in [200,400,600]:
        pygame.draw.line(surface,(0,0,0),
                         (40+dx2,POUBELLE_Y+POUBELLE_H+2),
                         (40+dx2,POUBELLE_Y+POUBELLE_H+26),1)


# ═══════════════════════════════════════════════════════════════
#  JEU
# ═══════════════════════════════════════════════════════════════
class Jeu:
    def __init__(self):
        pygame.init()
        self.ecran   = pygame.display.set_mode((LARGEUR, HAUTEUR))
        pygame.display.set_caption(TITRE)
        self.horloge = pygame.time.Clock()

        self.font_gd = pygame.font.SysFont("arial", 42, bold=True)
        self.font_md = pygame.font.SysFont("arial", 26, bold=True)
        self.font_pt = pygame.font.SysFont("arial", 18)

        self.poubelles = [Poubelle(nom, couleur, cx)
                          for nom, couleur, cx in BINS]

        self.score = 0
        self.best  = 0
        self.traj  = Trajectoire()
        self.vol_pos = (POS_DEPART[0], POS_DEPART[1], 1.0)
        self.particules = []

        self.etat  = "attente"
        self.timer = 0
        self.msg   = ""
        self.msg_c = BLANC

        self.fond = pygame.Surface((LARGEUR, HAUTEUR))
        dessiner_environnement(self.fond)

        self.pioche     = list(range(len(DECHETS)))
        random.shuffle(self.pioche)
        self.idx_pioche = 0
        self.dechet     = self.pioche[0]

    # ── Navigation ────────────────────────────────────────────
    def prochain_dechet(self):
        self.idx_pioche = (self.idx_pioche + 1) % len(self.pioche)
        if self.idx_pioche == 0:
            random.shuffle(self.pioche)
        self.dechet = self.pioche[self.idx_pioche]

    def reinitialiser(self):
        self.best  = max(self.best, self.score)
        self.score = 0
        self.etat  = "attente"
        random.shuffle(self.pioche)
        self.idx_pioche = 0
        self.dechet = self.pioche[0]

    # ── Boucle ────────────────────────────────────────────────
    def boucle(self):
        while True:
            self._evenements()
            self._update()
            self._draw()
            pygame.display.flip()
            self.horloge.tick(FPS)

    # ── Événements ────────────────────────────────────────────
    def _evenements(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:       self.reinitialiser()
                elif ev.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._clic(ev.pos)

    def _clic(self, pos):
        if self.etat == "attente":
            mx = max(80, min(LARGEUR-80, pos[0]))
            cy = POUBELLE_Y + POUBELLE_H // 2
            self.traj.lancer(POS_DEPART[0], POS_DEPART[1], mx, cy)
            self.etat = "vol"
        elif self.etat == "victoire":
            self.reinitialiser()

    # ── Logique ───────────────────────────────────────────────
    def _update(self):
        for p in self.particules: p.maj()
        self.particules = [p for p in self.particules if p.vie > 0]

        if self.etat == "vol":
            self.vol_pos = self.traj.maj()
            if self.traj.terminee:
                self._check_tri(self.vol_pos[0], self.vol_pos[1])
                self.etat = "resultat"
                self.timer = 70

        elif self.etat == "resultat":
            self.timer -= 1
            if self.timer <= 0:
                if self.score >= OBJECTIF:
                    self.best = max(self.best, self.score)
                    self.etat = "victoire"
                else:
                    self.prochain_dechet()
                    self.etat = "attente"

    def _check_tri(self, fx, fy):
        _, cat = DECHETS[self.dechet]
        touche = -1
        for i, pb in enumerate(self.poubelles):
            if pb.contient(fx, fy):
                touche = i; break

        if touche == cat:
            self.score += 1
            self.msg, self.msg_c = "Bravo ! +1", (50, 232, 120)
            self.poubelles[touche].flash = 120
            cp = (100, 255, 100)
        else:
            self.score = max(0, self.score - 1)
            self.msg   = "Mauvaise poubelle ! -1" if touche >= 0 else "Raté ! -1"
            self.msg_c = (255, 80, 80)
            cp = (255, 80, 80)

        for _ in range(20):
            self.particules.append(Particule(fx, fy, cp))

    # ── Rendu ─────────────────────────────────────────────────
    def _draw(self):
        ec = self.ecran
        ec.blit(self.fond, (0, 0))

        for pb in self.poubelles:
            pb.dessiner(ec)

        if   self.etat == "attente":   self._draw_visee(ec)
        elif self.etat == "vol":       self._draw_vol(ec)
        elif self.etat == "resultat":  self._draw_resultat(ec)
        elif self.etat == "victoire":  self._draw_victoire(ec)

        for p in self.particules:
            p.dessiner(ec)

        self._draw_hud(ec)

    def _draw_visee(self, ec):
        mx, _ = pygame.mouse.get_pos()
        cx = max(80, min(LARGEUR-80, mx))
        cy = POUBELLE_Y + POUBELLE_H // 2
        pts = Trajectoire.apercu(POS_DEPART[0], POS_DEPART[1], cx, cy)
        for i, (px, py) in enumerate(pts):
            alpha = max(40, 200 - i*8)
            rad   = max(2, 5 - i//5)
            s = pygame.Surface((rad*2, rad*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 200, 100, alpha), (rad, rad), rad)
            ec.blit(s, (px-rad, py-rad))
        pygame.draw.circle(ec, (255, 200, 100), (cx, cy), 14, 2)
        dessiner_dechet(ec, DECHETS[self.dechet][0], POS_DEPART[0], POS_DEPART[1])

    def _draw_vol(self, ec):
        ox, oy, e = self.vol_pos
        omb_y = POS_DEPART[1] + (POUBELLE_Y+POUBELLE_H-POS_DEPART[1]) * self.traj.t
        ow    = int(20*e)
        s_o = pygame.Surface((ow*2, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(s_o, (0,0,0,50), (0,0,ow*2,8))
        ec.blit(s_o, (int(ox)-ow, int(omb_y)))
        dessiner_dechet(ec, DECHETS[self.dechet][0], ox, oy, e)

    def _draw_resultat(self, ec):
        taille = 28 + int(6*math.sin(self.timer*0.2))
        font   = pygame.font.SysFont("arial", taille, bold=True)
        texte  = font.render(self.msg, True, self.msg_c)
        rect   = texte.get_rect(center=(LARGEUR//2, HAUTEUR//2+40))
        fond   = pygame.Surface((rect.w+20, rect.h+10), pygame.SRCALPHA)
        pygame.draw.rect(fond, (10,5,20,178),
                         (0,0,rect.w+20,rect.h+10), border_radius=10)
        pygame.draw.rect(fond, (*self.msg_c, 85),
                         (0,0,rect.w+20,rect.h+10), 2, border_radius=10)
        ec.blit(fond, (rect.x-10, rect.y-5))
        ec.blit(texte, rect)
        dessiner_dechet(ec, DECHETS[self.dechet][0], POS_DEPART[0], POS_DEPART[1])

    def _draw_victoire(self, ec):
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((10, 5, 20, 184))
        ec.blit(voile, (0, 0))
        t1 = self.font_gd.render("BRAVO ! Tu as gagné !", True, JAUNE)
        t2 = self.font_md.render(
            f"Score : {self.score}  |  Meilleur : {self.best}",
            True, (255, 204, 136))
        t3 = self.font_pt.render("Clique ou [R] pour rejouer",
                                 True, (255, 200, 120))
        ec.blit(t1, t1.get_rect(center=(LARGEUR//2, HAUTEUR//2-50)))
        ec.blit(t2, t2.get_rect(center=(LARGEUR//2, HAUTEUR//2+10)))
        ec.blit(t3, t3.get_rect(center=(LARGEUR//2, HAUTEUR//2+55)))

    def _draw_hud(self, ec):
        bandeau = pygame.Surface((LARGEUR, 38), pygame.SRCALPHA)
        bandeau.fill((10, 5, 20, 166))
        ec.blit(bandeau, (0, 0))
        pygame.draw.line(ec, (255,140,50), (0,38), (LARGEUR,38), 1)
        ts = self.font_pt.render(
            f"Score : {self.score}/{OBJECTIF}   ★ Meilleur : {self.best}",
            True, (255, 204, 102))
        ec.blit(ts, (15, 8))
        if self.etat == "attente":
            txt = self.font_pt.render("Clique pour lancer !", True, (255, 200, 100))
            ec.blit(txt, txt.get_rect(center=(LARGEUR//2, HAUTEUR-10)))


# ═══════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    Jeu().boucle()