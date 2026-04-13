"""bins.py — Poubelles, déchets et décor (pur pygame.draw)"""
import pygame, math
from settings import *

class Poubelle:
    """Représente une poubelle de tri colorée."""
    def __init__(self, nom, couleur, cx):
        self.nom, self.couleur, self.cx = nom, couleur, cx
        self.x, self.y = cx - POUBELLE_W // 2, POUBELLE_Y
        self.w, self.h  = POUBELLE_W, POUBELLE_H
        self.flash = 0

    def dessiner(self, surface):
        x, y, w, h, c = self.x, self.y, self.w, self.h, self.couleur
        cl = tuple(min(255, v+45) for v in c)
        cf = tuple(max(0, v-35) for v in c)
        pygame.draw.ellipse(surface, (0,0,0,40), (x-4, y+h-6, w+8, 14))
        corps = [(x+6,y+18),(x+w-6,y+18),(x+w+2,y+h),(x-2,y+h)]
        pygame.draw.polygon(surface, c, corps)
        pygame.draw.polygon(surface, cf, corps, 2)
        pygame.draw.polygon(surface, cl,
            [(x+10,y+22),(x+22,y+22),(x+20,y+h-4),(x+6,y+h-4)])
        pygame.draw.rect(surface, cf, (x-2,y+10,w+4,11), border_radius=3)
        pygame.draw.rect(surface, GRIS, (x+w//2-10,y+5,20,8), border_radius=4)
        pygame.draw.ellipse(surface, (0,0,0), (x+w//4,y+12,w//2,7))
        ccx, ccy = x+w//2, y+h//2+8
        pygame.draw.circle(surface, BLANC, (ccx, ccy), 14, 2)
        for a in [0, 120, 240]:
            rad = math.radians(a)
            pygame.draw.circle(surface, BLANC,
                (ccx+int(14*math.cos(rad)), ccy+int(14*math.sin(rad))), 3)
        f = pygame.font.SysFont("arial", 13, bold=True)
        txt = f.render(self.nom, True, BLANC)
        r = txt.get_rect(center=(x+w//2, y+h+16))
        pygame.draw.rect(surface, c, r.inflate(12,6), border_radius=6)
        surface.blit(txt, r)
        if self.flash > 0:
            s = pygame.Surface((w+20,h+20), pygame.SRCALPHA)
            pygame.draw.rect(s,(255,255,255,int(self.flash)),(0,0,w+20,h+20),border_radius=8)
            surface.blit(s, (x-10,y+5))
            self.flash = max(0, self.flash - 4)

    def contient(self, px, py):
        m = 30
        return (self.x-m <= px <= self.x+self.w+m and
                self.y-10 <= py <= self.y+self.h+30)

# ── Dessin des 10 déchets ──────────────────────────────────
def dessiner_dechet(surf, nom, x, y, s=1.0):
    """Dessine un objet reconnaissable centré en (x,y)."""
    cx, cy = int(x), int(y)
    def r(v): return max(1, int(v*s))
    if nom == "Bouteille plastique":
        pygame.draw.rect(surf,(90,175,255),(cx-r(11),cy-r(22),r(22),r(44)),border_radius=r(7))
        pygame.draw.rect(surf,BLANC,(cx-r(5),cy-r(30),r(10),r(10)),border_radius=r(3))
        pygame.draw.line(surf,(170,215,255),(cx-r(5),cy-r(14)),(cx-r(5),cy+r(14)),r(2))
        pygame.draw.rect(surf,(200,225,255),(cx-r(8),cy-r(4),r(16),r(10)),border_radius=r(2))
    elif nom == "Canette alu":
        pygame.draw.rect(surf,ROUGE,(cx-r(10),cy-r(20),r(20),r(40)),border_radius=r(6))
        pygame.draw.rect(surf,GRIS,(cx-r(10),cy-r(20),r(20),r(7)),border_radius=r(3))
        pygame.draw.ellipse(surf,GRIS_F,(cx-r(4),cy-r(22),r(8),r(5)))
        pygame.draw.line(surf,(255,120,120),(cx-r(7),cy+r(2)),(cx+r(7),cy+r(2)),r(2))
    elif nom == "Journal":
        pygame.draw.rect(surf,(240,235,220),(cx-r(20),cy-r(15),r(40),r(30)))
        pygame.draw.rect(surf,NOIR,(cx-r(16),cy-r(12),r(32),r(5)))
        for i in range(4):
            pygame.draw.line(surf,GRIS_F,(cx-r(16),cy-r(4)+r(i*6)),(cx+r(16),cy-r(4)+r(i*6)),1)
        pygame.draw.rect(surf,GRIS_F,(cx-r(20),cy-r(15),r(40),r(30)),1)
    elif nom == "Carton de lait":
        pygame.draw.rect(surf,BLANC,(cx-r(12),cy-r(22),r(24),r(42)),border_radius=r(3))
        pts = [(cx-r(12),cy-r(22)),(cx,cy-r(30)),(cx+r(12),cy-r(22))]
        pygame.draw.polygon(surf,(230,230,240),pts)
        pygame.draw.rect(surf,BLEU,(cx-r(9),cy-r(8),r(18),r(14)),border_radius=r(2))
        pygame.draw.rect(surf,GRIS,(cx-r(12),cy-r(22),r(24),r(42)),1,border_radius=r(3))
    elif nom == "Trognon de pomme":
        pygame.draw.ellipse(surf,(175,140,80),(cx-r(9),cy-r(16),r(18),r(32)))
        pygame.draw.line(surf,MARRON_F,(cx,cy-r(16)),(cx+r(3),cy-r(24)),r(2))
        pygame.draw.ellipse(surf,VERT_BIN,(cx+r(2),cy-r(26),r(9),r(5)))
        for dy in [0,r(6)]: pygame.draw.circle(surf,MARRON_F,(cx-r(2),cy+dy),r(2))
    elif nom == "Peau de banane":
        pygame.draw.ellipse(surf,(235,210,50),(cx-r(20),cy-r(7),r(40),r(14)))
        pygame.draw.ellipse(surf,(225,200,40),(cx-r(6),cy-r(20),r(12),r(22)))
        pygame.draw.circle(surf,(150,125,20),(cx+r(8),cy),r(2))
        pygame.draw.circle(surf,(150,125,20),(cx-r(8),cy+r(2)),r(2))
    elif nom == "Bouteille en verre":
        pygame.draw.rect(surf,(95,175,95),(cx-r(11),cy-r(18),r(22),r(36)),border_radius=r(5))
        pygame.draw.rect(surf,(75,155,75),(cx-r(5),cy-r(28),r(10),r(12)),border_radius=r(3))
        pygame.draw.line(surf,(155,225,155),(cx-r(6),cy-r(10)),(cx-r(6),cy+r(12)),r(2))
        pygame.draw.rect(surf,BLANC,(cx-r(8),cy-r(2),r(16),r(9)),border_radius=r(2))
    elif nom == "Bocal en verre":
        pygame.draw.rect(surf,(175,215,200),(cx-r(14),cy-r(14),r(28),r(30)),border_radius=r(4))
        pygame.draw.rect(surf,(195,170,55),(cx-r(14),cy-r(18),r(28),r(7)),border_radius=r(2))
        pygame.draw.rect(surf,(215,240,230),(cx-r(10),cy-r(10),r(4),r(22)))
    elif nom == "Ampoule grillée":
        pygame.draw.circle(surf,(255,255,215),(cx,cy-r(6)),r(14))
        pygame.draw.circle(surf,(225,225,195),(cx,cy-r(6)),r(14),r(2))
        pygame.draw.rect(surf,GRIS,(cx-r(6),cy+r(7),r(12),r(12)),border_radius=r(2))
        pygame.draw.lines(surf,ORANGE,False,[(cx-r(3),cy+r(4)),(cx,cy-r(10)),(cx+r(3),cy+r(4))],1)
    elif nom == "Sac plastique":
        pts = [(cx,cy-r(20)),(cx+r(16),cy-r(6)),(cx+r(12),cy+r(16)),
               (cx-r(11),cy+r(13)),(cx-r(16),cy-r(2))]
        pygame.draw.polygon(surf,(215,215,225),pts)
        pygame.draw.polygon(surf,GRIS,pts,r(2))
        pygame.draw.arc(surf,GRIS,(cx-r(8),cy-r(24),r(16),r(10)),0,math.pi,r(2))

# ── Décor de la déchèterie ─────────────────────────────────
def dessiner_environnement(surf):
    # ciel dégradé
    for i in range(HAUTEUR//2):
        t = i/(HAUTEUR//2)
        pygame.draw.line(surf,(int(135+60*t),int(200-30*t),int(245-40*t)),(0,i),(LARGEUR,i))
    # nuages
    for nx,ny in [(150,50),(500,35),(820,65)]:
        for dx,dy,rx,ry in [(-20,0,35,18),(15,-5,30,16),(0,8,25,13)]:
            pygame.draw.ellipse(surf,BLANC,(nx+dx,ny+dy,rx,ry))
    # sol et grillage
    pygame.draw.rect(surf, SOL, (0,HAUTEUR//2+20,LARGEUR,HAUTEUR))
    pygame.draw.rect(surf, BEIGE, (0,HAUTEUR//2+20,LARGEUR,30))
    for i in range(5):
        yy = HAUTEUR//2+55+i*45
        pygame.draw.line(surf,(180,165,125),(80+i*15,yy),(LARGEUR-80-i*15,yy),1)
    gy = HAUTEUR//2-20
    pygame.draw.rect(surf,(160,160,160),(0,gy,LARGEUR,45))
    pygame.draw.rect(surf,(140,140,140),(0,gy,LARGEUR,45),2)
    for gx in range(0,LARGEUR,18):
        pygame.draw.line(surf,(140,140,140),(gx,gy),(gx,gy+45),1)
    for dy in range(0,45,12):
        pygame.draw.line(surf,(140,140,140),(0,gy+dy),(LARGEUR,gy+dy),1)
    for px in [0,200,450,700,LARGEUR-2]:
        pygame.draw.rect(surf,GRIS_F,(px,gy-10,6,60))
    # arbres
    for tx,th in [(60,80),(940,70),(480,55)]:
        pygame.draw.rect(surf,BOIS,(tx,gy-th,10,th))
        pygame.draw.circle(surf,VERT_ARBRE,(tx+5,gy-th),28)
        pygame.draw.circle(surf,(65,150,60),(tx+5,gy-th-5),20)
    # panneau
    pygame.draw.rect(surf,BOIS,(25,gy-55,8,55))
    pygame.draw.rect(surf,BLANC,(5,gy-75,120,30),border_radius=4)
    pygame.draw.rect(surf,VERT_BIN,(5,gy-75,120,30),2,border_radius=4)
    f = pygame.font.SysFont("arial",14,bold=True)
    surf.blit(f.render("DÉCHÈTERIE",True,VERT_BIN),(15,gy-70))
    # cônes
    for cx in [LARGEUR//2-180, LARGEUR//2+180]:
        pygame.draw.polygon(surf,ORANGE,[(cx,HAUTEUR-80),(cx-8,HAUTEUR-50),(cx+8,HAUTEUR-50)])
        pygame.draw.rect(surf,NOIR,(cx-10,HAUTEUR-52,20,5))