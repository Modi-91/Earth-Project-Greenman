"""
eco_basket.py — Educational Eco-Basket game (single file)
Throw the trash into the right bin!
Usage: pip install pygame && python eco_basket.py
"""

import pygame
import sys
import math
import random

# ═══════════════════════════════════════════════════════════════
#  SETTINGS
# ═══════════════════════════════════════════════════════════════
WIDTH, HEIGHT = 1024, 700
FPS           = 60
TITLE         = "Eco-Basket — Sort your trash!"

WHITE      = (255, 255, 255)
BLACK      = ( 30,  30,  30)
RED        = (220,  60,  50)
BLUE       = ( 70, 130, 200)
YELLOW     = (255, 215,   0)
YELLOW_BIN = (200, 168,   0)
BROWN      = (122,  78,  26)
BROWN_D    = (100,  60,  30)
GREEN_BIN  = ( 30, 122,  46)
BLACK_BIN  = ( 58,  58,  64)
GRAY       = (180, 180, 180)
GRAY_D     = (110, 110, 110)
ORANGE     = (255, 160,  40)
TREE_GREEN = ( 50, 130,  50)

GOAL         = 10
LAUNCH_POS   = (WIDTH // 2, 575)
ANIM_SPEED   = 0.017
BIN_Y        = 175
BIN_W        = 88
BIN_H        = 105

BINS = [
    ("Recyclable",     YELLOW_BIN, 155),
    ("Organic",        BROWN,      365),
    ("Glass",          GREEN_BIN,  575),
    ("Non-recyclable", BLACK_BIN,  785),
]

WASTE_ITEMS = [
    ("Plastic bottle",   0),
    ("Aluminium can",    0),
    ("Newspaper",        0),
    ("Milk carton",      0),
    ("Apple core",       1),
    ("Banana peel",      1),
    ("Glass bottle",     2),
    ("Glass jar",        2),
    ("Burnt light bulb", 3),
    ("Plastic bag",      3),
]


# ═══════════════════════════════════════════════════════════════
#  PHYSICS
# ═══════════════════════════════════════════════════════════════
class Trajectory:
    def __init__(self):
        self.x0 = self.y0 = self.target_x = self.target_y = 0
        self.t        = 0.0
        self.done     = False
        self.pos      = (0, 0, 1.0)

    def launch(self, x0, y0, target_x, target_y):
        self.x0, self.y0           = x0, y0
        self.target_x, self.target_y = target_x, target_y
        self.t    = 0.0
        self.done = False

    def update(self):
        self.t = min(1.0, self.t + ANIM_SPEED)
        t = self.t
        x = self.x0 + (self.target_x - self.x0) * t
        y = self.y0 + (self.target_y - self.y0) * t - 4 * 200 * t * (1 - t)
        e = 1.0 - 0.4 * t
        self.pos = (x, y, e)
        if self.t >= 1.0:
            self.done = True
        return self.pos

    @staticmethod
    def preview(x0, y0, cx, cy, nb_pts=30):
        pts = []
        for i in range(nb_pts):
            t = i / (nb_pts - 1)
            x = x0 + (cx - x0) * t
            y = y0 + (cy - y0) * t - 4 * 200 * t * (1 - t)
            pts.append((int(x), int(y)))
        return pts


# ═══════════════════════════════════════════════════════════════
#  PARTICLE
# ═══════════════════════════════════════════════════════════════
class Particle:
    def __init__(self, x, y, color):
        a = random.uniform(0, 2 * math.pi)
        v = random.uniform(1.5, 5)
        self.x, self.y = x, y
        self.vx     = math.cos(a) * v
        self.vy     = math.sin(a) * v - 2
        self.life   = random.randint(25, 50)
        self.color  = color
        self.radius = random.randint(3, 7)

    def update(self):
        self.x    += self.vx
        self.y    += self.vy
        self.vy   += 0.12
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha  = int(255 * self.life / 50)
        size   = self.radius * 2
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha),
                           (self.radius, self.radius), self.radius)
        surface.blit(s, (int(self.x) - self.radius,
                         int(self.y) - self.radius))


# ═══════════════════════════════════════════════════════════════
#  BIN
# ═══════════════════════════════════════════════════════════════
class Bin:
    def __init__(self, name, color, cx):
        self.name  = name
        self.color = color
        self.cx    = cx
        self.x     = cx - BIN_W // 2
        self.y     = BIN_Y
        self.w     = BIN_W
        self.h     = BIN_H
        self.flash = 0

    def draw(self, surface):
        x, y, w, h = self.x, self.y, self.w, self.h
        c  = self.color
        cl = tuple(min(255, v + 50) for v in c)
        cd = tuple(max(0,   v - 40) for v in c)

        # Shadow
        shadow = pygame.Surface((w + 20, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), (0, 0, w + 20, 16))
        surface.blit(shadow, (x - 10, y + h + 4))

        # Flash highlight
        if self.flash > 0:
            sf = pygame.Surface((w + 20, h + 14), pygame.SRCALPHA)
            pygame.draw.rect(sf, (255, 255, 150, int(self.flash * 0.45)),
                             (0, 0, w + 20, h + 14), border_radius=10)
            surface.blit(sf, (x - 10, y - 4))

        # Body
        body = [(x+5,y+16),(x+w-5,y+16),(x+w+2,y+h),(x-2,y+h)]
        pygame.draw.polygon(surface, c, body)
        pygame.draw.polygon(surface, cd, body, 2)

        # Highlight
        highlight = [(x+9,y+20),(x+20,y+20),(x+18,y+h-4),(x+6,y+h-4)]
        pygame.draw.polygon(surface, cl, highlight)

        # Lid
        pygame.draw.rect(surface, cd, (x-2, y+9, w+4, 10), border_radius=3)
        pygame.draw.rect(surface, GRAY, (self.cx-10, y+4, 20, 8), border_radius=4)
        pygame.draw.ellipse(surface, (0,0,0), (self.cx-w//4, y+11, w//2, 8))

        # Recycling symbol
        ry = y + h//2 + 8
        pygame.draw.circle(surface, (200,200,200), (self.cx, ry), 12, 2)
        for deg in [0, 120, 240]:
            rad = math.radians(deg)
            px2 = self.cx + int(12*math.cos(rad))
            py2 = ry      + int(12*math.sin(rad))
            pygame.draw.circle(surface, (180,180,180), (px2, py2), 3)

        # Label
        font  = pygame.font.SysFont("arial", 12, bold=True)
        label = font.render(self.name, True, WHITE)
        rect  = label.get_rect(center=(self.cx, y+h+18))
        bg    = pygame.Surface((rect.w+14, 20), pygame.SRCALPHA)
        pygame.draw.rect(bg, (*c, 220), (0,0,rect.w+14,20), border_radius=5)
        surface.blit(bg, (rect.x-7, rect.y-1))
        surface.blit(label, rect)

        self.flash = max(0, self.flash - 4)

    def contains(self, px, py):
        m = 30
        return (self.x-m <= px <= self.x+self.w+m and
                self.y-10 <= py <= self.y+self.h+30)


# ═══════════════════════════════════════════════════════════════
#  DRAW WASTE ITEMS
# ═══════════════════════════════════════════════════════════════
def draw_waste(surface, name, x, y, scale=1.0):
    cx, cy = int(x), int(y)
    def r(v): return max(1, int(v * scale))

    if name == "Plastic bottle":
        pygame.draw.rect(surface, (90,175,255),
                         (cx-r(11), cy-r(22), r(22), r(44)), border_radius=r(7))
        pygame.draw.rect(surface, WHITE,
                         (cx-r(5), cy-r(30), r(10), r(10)), border_radius=r(3))
        pygame.draw.line(surface, (170,215,255),
                         (cx-r(5), cy-r(14)), (cx-r(5), cy+r(14)), r(2))
        pygame.draw.rect(surface, (200,225,255),
                         (cx-r(8), cy-r(4), r(16), r(10)), border_radius=r(2))

    elif name == "Aluminium can":
        pygame.draw.rect(surface, RED,
                         (cx-r(10), cy-r(20), r(20), r(40)), border_radius=r(6))
        pygame.draw.rect(surface, GRAY,
                         (cx-r(10), cy-r(20), r(20), r(7)), border_radius=r(3))
        pygame.draw.ellipse(surface, GRAY_D,
                            (cx-r(4), cy-r(22), r(8), r(5)))
        pygame.draw.line(surface, (255,120,120),
                         (cx-r(7), cy+r(2)), (cx+r(7), cy+r(2)), r(2))

    elif name == "Newspaper":
        pygame.draw.rect(surface, (240,235,220),
                         (cx-r(20), cy-r(15), r(40), r(30)))
        pygame.draw.rect(surface, BLACK,
                         (cx-r(16), cy-r(12), r(32), r(5)))
        for i in range(4):
            yy = cy - r(4) + r(i*6)
            pygame.draw.line(surface, GRAY_D,
                             (cx-r(16), yy), (cx+r(16), yy), 1)
        pygame.draw.rect(surface, GRAY_D,
                         (cx-r(20), cy-r(15), r(40), r(30)), 1)

    elif name == "Milk carton":
        pygame.draw.rect(surface, WHITE,
                         (cx-r(12), cy-r(22), r(24), r(42)), border_radius=r(3))
        pygame.draw.polygon(surface, (230,230,240),
                            [(cx-r(12),cy-r(22)),(cx,cy-r(30)),(cx+r(12),cy-r(22))])
        pygame.draw.rect(surface, BLUE,
                         (cx-r(9), cy-r(8), r(18), r(14)), border_radius=r(2))
        pygame.draw.rect(surface, GRAY,
                         (cx-r(12), cy-r(22), r(24), r(42)), 1, border_radius=r(3))

    elif name == "Apple core":
        pygame.draw.ellipse(surface, (175,140,80),
                            (cx-r(9), cy-r(16), r(18), r(32)))
        pygame.draw.line(surface, BROWN_D,
                         (cx, cy-r(16)), (cx+r(3), cy-r(24)), r(2))
        pygame.draw.ellipse(surface, TREE_GREEN,
                            (cx+r(2), cy-r(26), r(9), r(5)))
        for dy in [0, r(6)]:
            pygame.draw.circle(surface, BROWN_D, (cx-r(2), cy+dy), r(2))

    elif name == "Banana peel":
        pygame.draw.ellipse(surface, (235,210,50),
                            (cx-r(20), cy-r(7), r(40), r(14)))
        pygame.draw.ellipse(surface, (225,200,40),
                            (cx-r(6), cy-r(20), r(12), r(22)))
        pygame.draw.circle(surface, (150,125,20), (cx+r(8), cy), r(2))
        pygame.draw.circle(surface, (150,125,20), (cx-r(8), cy+r(2)), r(2))

    elif name == "Glass bottle":
        pygame.draw.rect(surface, (95,175,95),
                         (cx-r(11), cy-r(18), r(22), r(36)), border_radius=r(5))
        pygame.draw.rect(surface, (75,155,75),
                         (cx-r(5), cy-r(28), r(10), r(12)), border_radius=r(3))
        pygame.draw.line(surface, (155,225,155),
                         (cx-r(6), cy-r(10)), (cx-r(6), cy+r(12)), r(2))
        pygame.draw.rect(surface, WHITE,
                         (cx-r(8), cy-r(2), r(16), r(9)), border_radius=r(2))

    elif name == "Glass jar":
        pygame.draw.rect(surface, (175,215,200),
                         (cx-r(14), cy-r(14), r(28), r(30)), border_radius=r(4))
        pygame.draw.rect(surface, (195,170,55),
                         (cx-r(14), cy-r(18), r(28), r(7)), border_radius=r(2))
        pygame.draw.rect(surface, (215,240,230),
                         (cx-r(10), cy-r(10), r(4), r(22)))

    elif name == "Burnt light bulb":
        pygame.draw.circle(surface, (255,255,215), (cx, cy-r(6)), r(14))
        pygame.draw.circle(surface, (225,225,195), (cx, cy-r(6)), r(14), r(2))
        pygame.draw.rect(surface, GRAY,
                         (cx-r(6), cy+r(7), r(12), r(12)), border_radius=r(2))
        pygame.draw.lines(surface, ORANGE, False,
                          [(cx-r(3), cy+r(4)),(cx, cy-r(10)),(cx+r(3), cy+r(4))], 1)

    elif name == "Plastic bag":
        pts = [(cx, cy-r(20)),(cx+r(16), cy-r(6)),(cx+r(12), cy+r(16)),
               (cx-r(11), cy+r(13)),(cx-r(16), cy-r(2))]
        pygame.draw.polygon(surface, (215,215,225), pts)
        pygame.draw.polygon(surface, GRAY, pts, r(2))
        pygame.draw.arc(surface, GRAY,
                        (cx-r(8), cy-r(24), r(16), r(10)), 0, math.pi, r(2))


# ═══════════════════════════════════════════════════════════════
#  ENVIRONMENT — sunset waste centre
# ═══════════════════════════════════════════════════════════════
def _grad(stops, t):
    for i in range(len(stops)-1):
        t0, c0 = stops[i]
        t1, c1 = stops[i+1]
        if t0 <= t <= t1:
            f = (t-t0)/(t1-t0)
            return tuple(int(c0[j]+(c1[j]-c0[j])*f) for j in range(3))
    return stops[-1][1]


def draw_environment(surface):
    W, H = surface.get_size()
    horizon = int(H * 0.58)

    # Sunset gradient sky
    sky = [(0.00,(26,26,62)),(0.30,(61,32,96)),
           (0.60,(192,85,58)),(0.85,(240,146,58)),(1.00,(255,213,128))]
    for y in range(horizon + 10):
        pygame.draw.line(surface, _grad(sky, y/max(1,horizon)), (0,y), (W,y))

    # Sun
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

    # Stars
    for sx,sy in [(40,30),(120,18),(200,45),(280,12),(380,28),
                  (500,40),(570,15),(680,35),(730,20),(770,50)]:
        pygame.draw.circle(surface,(240,240,255),(sx,sy),2)

    # Clouds
    for nx,ny in [(80,65),(260,45),(450,70),(620,50)]:
        ns=pygame.Surface((120,50),pygame.SRCALPHA)
        for dx,dy,rw,rh in [(-28,0,45,20),(-5,-12,35,18),(20,2,30,16)]:
            pygame.draw.ellipse(ns,(60,20,80,140),(60+dx,25+dy,rw,rh))
        surface.blit(ns,(nx-60,ny-25))

    # Concrete floor
    for y in range(horizon, H):
        t=(y-horizon)/max(1,H-horizon)
        pygame.draw.line(surface,
                         (int(42-30*t),int(34-24*t),int(24-14*t)),
                         (0,y),(W,y))

    # Bright horizon line
    hl=pygame.Surface((W,8),pygame.SRCALPHA)
    hl.fill((255,160,60,45))
    surface.blit(hl,(0,int(H*0.575)))

    # Concrete cracks
    for x1,y1,x2,y2 in [(50,int(H*.65),150,int(H*.68)),
                          (200,int(H*.72),320,int(H*.70)),
                          (400,int(H*.66),500,int(H*.69)),
                          (600,int(H*.75),700,int(H*.72)),
                          (100,int(H*.80),180,int(H*.78)),
                          (500,int(H*.82),620,int(H*.85))]:
        mx,my=(x1+x2)//2+10,(y1+y2)//2-5
        pygame.draw.line(surface,(0,0,0),(x1,y1),(mx,my),1)
        pygame.draw.line(surface,(0,0,0),(mx,my),(x2,y2),1)

    # Oil puddles
    for ox,oy,rw,rh in [(180,int(H*.63),55,10),
                          (520,int(H*.68),40,8),
                          (680,int(H*.61),35,7)]:
        sf=pygame.Surface((rw*2,rh*2),pygame.SRCALPHA)
        pygame.draw.ellipse(sf,(120,80,255,50),(0,0,rw*2,rh*2))
        pygame.draw.ellipse(sf,(255,80,120,40),(rw//4,rh//4,rw,rh))
        pygame.draw.ellipse(sf,(80,200,180,30),(rw//2,rh//2,rw//2,rh//2))
        surface.blit(sf,(ox-rw,oy-rh))

    # Factory silhouette
    FC = (14,12,20)
    pygame.draw.rect(surface,FC,(20,int(H*.28),160,int(H*.32)))
    for tx in range(20,180,20):
        pygame.draw.polygon(surface,FC,
                            [(tx,int(H*.28)),(tx+10,int(H*.28)-18),(tx+20,int(H*.28))])
    for cx2,cy2,cw,ch in [(35,int(H*.28)-40,10,40),(75,int(H*.28)-55,12,55),
                           (115,int(H*.28)-35,10,35),(145,int(H*.28)-48,11,48)]:
        for s2 in range(3):
            sf2=pygame.Surface((30,30),pygame.SRCALPHA)
            pygame.draw.circle(sf2,(80,50,100,max(0,38-s2*10)),(15,15),10+s2*4)
            surface.blit(sf2,(cx2+cw//2-15,cy2-30-s2*18))
        pygame.draw.rect(surface,FC,(cx2,cy2,cw,ch))
    for wx,wy,ww,wh,wc in [
        (30,int(H*.31),16,12,(255,200,80,230)),(55,int(H*.31),16,12,(200,140,255,180)),
        (30,int(H*.38),16,12,(255,120,80,204)),(55,int(H*.38),16,12,(255,200,80,230)),
        (85,int(H*.31),16,12,(200,140,255,180)),(110,int(H*.31),16,12,(255,200,80,230)),
        (85,int(H*.38),16,12,(255,120,80,204)),(140,int(H*.38),16,12,(200,140,255,180))]:
        sf3=pygame.Surface((ww,wh),pygame.SRCALPHA)
        sf3.fill(wc); surface.blit(sf3,(wx,wy))
        pygame.draw.line(surface,(0,0,0),(wx+ww//2,wy),(wx+ww//2,wy+wh),1)
        pygame.draw.line(surface,(0,0,0),(wx,wy+wh//2),(wx+ww,wy+wh//2),1)

    # Crane
    CC=(26,18,32)
    mat_x=int(W*0.62)
    pygame.draw.rect(surface,CC,(mat_x-6,int(H*.08),12,int(H*.52)))
    pygame.draw.rect(surface,CC,(int(W*.38),int(H*.08),int(W*.28),10))
    pygame.draw.rect(surface,CC,(int(W*.38),int(H*.08),40,22))
    cbx=int(W*0.62+W*0.16)
    pygame.draw.line(surface,(42,30,48),(cbx,int(H*.08)+10),(cbx,int(H*.08)+80),3)
    gy3=int(H*.08)+80
    pygame.draw.circle(surface,(42,30,48),(cbx,gy3),14)
    sa=pygame.Surface((16,16),pygame.SRCALPHA)
    pygame.draw.circle(sa,(255,100,50,128),(8,8),8)
    surface.blit(sa,(cbx-8,gy3-8))
    pygame.draw.rect(surface,CC,(cbx-10,gy3+14,20,24),border_radius=3)
    for ly in [gy3+20,gy3+28,gy3+34]:
        pygame.draw.line(surface,(46,32,48),(cbx-10,ly),(cbx+10,ly),2)

    # Crushed cars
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

    # Tyres
    TC=[(26,16,8),(35,21,8),(18,12,5)]
    for i,(tx2,ty2,tr2) in enumerate([(310,int(H*.64),22),(338,int(H*.645),20),
        (324,int(H*.622),18),(302,int(H*.627),16),(348,int(H*.628),15),
        (318,int(H*.604),14),(336,int(H*.606),13)]):
        pygame.draw.circle(surface,TC[i%3],(tx2,ty2),tr2)
        pygame.draw.circle(surface,(0,0,0),(tx2,ty2),tr2,2)
        pygame.draw.circle(surface,(10,8,5),(tx2,ty2),int(tr2*.42))

    # Barrels
    for bx2,by2 in [(430,int(H*.63)),(455,int(H*.63)),(478,int(H*.63))]:
        pygame.draw.rect(surface,(90,42,16),(bx2,by2,18,32),border_radius=3)
        pygame.draw.rect(surface,(58,26,8),(bx2,by2,18,32),2,border_radius=3)
        for ly2 in [by2+8,by2+16,by2+24]:
            pygame.draw.line(surface,(0,0,0),(bx2,ly2),(bx2+18,ly2),1)

    # Fence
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

    # Sign
    pygame.draw.rect(surface,(26,18,40),(22,gy4-52,140,32))
    pygame.draw.rect(surface,(255,140,50),(22,gy4-52,140,32),2)
    fp=pygame.font.SysFont("arial",13,bold=True)
    surface.blit(fp.render("WASTE CENTRE",True,(255,170,68)),(32,gy4-45))

    # Street lights
    for lx2,ly2 in [(560,int(H*.38)),(720,int(H*.40))]:
        pygame.draw.rect(surface,(26,18,40),(lx2-3,ly2,6,H-ly2))
        pygame.draw.rect(surface,(26,18,40),(lx2-3,ly2,30,5))
        ls=pygame.Surface((130,130),pygame.SRCALPHA)
        for lr in range(60,0,-1):
            pygame.draw.circle(ls,(255,180,60,int(90*(1-lr/60))),(65,65),lr)
        surface.blit(ls,(lx2-38,ly2-60))
        pygame.draw.circle(surface,(255,224,102),(lx2+27,ly2+3),5)

    # Slab under bins
    pygame.draw.rect(surface,(42,34,24),
                     (40,BIN_Y+BIN_H+2,W-80,24))
    pygame.draw.rect(surface,(255,140,50),
                     (40,BIN_Y+BIN_H+2,W-80,24),1)
    for dx2 in [200,400,600]:
        pygame.draw.line(surface,(0,0,0),
                         (40+dx2,BIN_Y+BIN_H+2),
                         (40+dx2,BIN_Y+BIN_H+26),1)


# ═══════════════════════════════════════════════════════════════
#  GAME
# ═══════════════════════════════════════════════════════════════
class Game:
    def __init__(self):
        pygame.init()
        self.screen  = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock   = pygame.time.Clock()

        self.font_lg = pygame.font.SysFont("arial", 42, bold=True)
        self.font_md = pygame.font.SysFont("arial", 26, bold=True)
        self.font_sm = pygame.font.SysFont("arial", 18)

        self.bins = [Bin(name, color, cx) for name, color, cx in BINS]

        self.score     = 0
        self.best      = 0
        self.traj      = Trajectory()
        self.fly_pos   = (LAUNCH_POS[0], LAUNCH_POS[1], 1.0)
        self.particles = []

        self.state = "aim"
        self.timer = 0
        self.msg   = ""
        self.msg_c = WHITE

        self.bg = pygame.Surface((WIDTH, HEIGHT))
        draw_environment(self.bg)

        self.deck     = list(range(len(WASTE_ITEMS)))
        random.shuffle(self.deck)
        self.deck_idx = 0
        self.current  = self.deck[0]

    # ── Navigation ────────────────────────────────────────────
    def next_item(self):
        self.deck_idx = (self.deck_idx + 1) % len(self.deck)
        if self.deck_idx == 0:
            random.shuffle(self.deck)
        self.current = self.deck[self.deck_idx]

    def reset(self):
        self.best  = max(self.best, self.score)
        self.score = 0
        self.state = "aim"
        random.shuffle(self.deck)
        self.deck_idx = 0
        self.current  = self.deck[0]

    # ── Main loop ─────────────────────────────────────────────
    def run(self):
        while True:
            self._events()
            self._update()
            self._draw()
            pygame.display.flip()
            self.clock.tick(FPS)

    # ── Events ────────────────────────────────────────────────
    def _events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:        self.reset()
                elif ev.key == pygame.K_m and self.state == "win": pygame.quit(); sys.exit(42)
                elif ev.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._click(ev.pos)

    def _click(self, pos):
        if self.state == "aim":
            mx  = max(80, min(WIDTH-80, pos[0]))
            cy  = BIN_Y + BIN_H // 2
            self.traj.launch(LAUNCH_POS[0], LAUNCH_POS[1], mx, cy)
            self.state = "fly"
        elif self.state == "win":
            if hasattr(self, 'btn_replay') and self.btn_replay.collidepoint(pos):
                self.reset()
            elif hasattr(self, 'btn_map') and self.btn_map.collidepoint(pos):
                pygame.quit()
                sys.exit(42)
        elif self.state == "lose":
            self.reset()

    # ── Logic ─────────────────────────────────────────────────
    def _update(self):
        for p in self.particles: p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        if self.state == "fly":
            self.fly_pos = self.traj.update()
            if self.traj.done:
                self._check_sort(self.fly_pos[0], self.fly_pos[1])
                self.state = "result"
                self.timer = 70

        elif self.state == "result":
            self.timer -= 1
            if self.timer <= 0:
                if self.score < 0:
                    self.state = "lose"
                elif self.score >= GOAL:
                    self.best = max(self.best, self.score)
                    self.state = "win"
                else:
                    self.next_item()
                    self.state = "aim"

    def _check_sort(self, fx, fy):
        _, cat = WASTE_ITEMS[self.current]
        hit = -1
        for i, b in enumerate(self.bins):
            if b.contains(fx, fy):
                hit = i; break

        if hit == cat:
            self.score += 1
            self.msg, self.msg_c = "Nice! +1", (50, 232, 120)
            self.bins[hit].flash = 120
            cp = (100, 255, 100)
        else:
            self.score -= 1
            self.msg   = "Wrong bin! -1" if hit >= 0 else "Missed! -1"
            self.msg_c = (255, 80, 80)
            cp = (255, 80, 80)

        for _ in range(20):
            self.particles.append(Particle(fx, fy, cp))

    # ── Rendering ─────────────────────────────────────────────
    def _draw(self):
        sc = self.screen
        sc.blit(self.bg, (0, 0))

        for b in self.bins:
            b.draw(sc)

        if   self.state == "aim":    self._draw_aim(sc)
        elif self.state == "fly":    self._draw_fly(sc)
        elif self.state == "result": self._draw_result(sc)
        elif self.state == "win":    self._draw_win(sc)
        elif self.state == "lose":   self._draw_lose(sc)

        for p in self.particles:
            p.draw(sc)

        self._draw_hud(sc)

    def _draw_aim(self, sc):
        mx, _ = pygame.mouse.get_pos()
        cx = max(80, min(WIDTH-80, mx))
        cy = BIN_Y + BIN_H // 2
        pts = Trajectory.preview(LAUNCH_POS[0], LAUNCH_POS[1], cx, cy)
        for i, (px, py) in enumerate(pts):
            alpha = max(40, 200 - i*8)
            rad   = max(2, 5 - i//5)
            s = pygame.Surface((rad*2, rad*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 200, 100, alpha), (rad, rad), rad)
            sc.blit(s, (px-rad, py-rad))
        pygame.draw.circle(sc, (255, 200, 100), (cx, cy), 14, 2)
        draw_waste(sc, WASTE_ITEMS[self.current][0], LAUNCH_POS[0], LAUNCH_POS[1])

    def _draw_fly(self, sc):
        ox, oy, e = self.fly_pos
        shadow_y  = LAUNCH_POS[1] + (BIN_Y+BIN_H-LAUNCH_POS[1]) * self.traj.t
        ow        = int(20*e)
        s_o = pygame.Surface((ow*2, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(s_o, (0,0,0,50), (0,0,ow*2,8))
        sc.blit(s_o, (int(ox)-ow, int(shadow_y)))
        draw_waste(sc, WASTE_ITEMS[self.current][0], ox, oy, e)

    def _draw_result(self, sc):
        size   = 28 + int(6*math.sin(self.timer*0.2))
        font   = pygame.font.SysFont("arial", size, bold=True)
        label  = font.render(self.msg, True, self.msg_c)
        rect   = label.get_rect(center=(WIDTH//2, HEIGHT//2+40))
        bg     = pygame.Surface((rect.w+20, rect.h+10), pygame.SRCALPHA)
        pygame.draw.rect(bg, (10,5,20,178),
                         (0,0,rect.w+20,rect.h+10), border_radius=10)
        pygame.draw.rect(bg, (*self.msg_c, 85),
                         (0,0,rect.w+20,rect.h+10), 2, border_radius=10)
        sc.blit(bg, (rect.x-10, rect.y-5))
        sc.blit(label, rect)
        draw_waste(sc, WASTE_ITEMS[self.current][0], LAUNCH_POS[0], LAUNCH_POS[1])

    def _draw_win(self, sc):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 5, 20, 184))
        sc.blit(overlay, (0, 0))
        t1 = self.font_lg.render("WELL DONE! You won!", True, YELLOW)
        t2 = self.font_md.render(
            f"Score: {self.score}  |  Best: {self.best}",
            True, (255, 204, 136))
            
        sc.blit(t1, t1.get_rect(center=(WIDTH//2, HEIGHT//2-60)))
        sc.blit(t2, t2.get_rect(center=(WIDTH//2, HEIGHT//2-10)))
        
        # Replay button
        self.btn_replay = pygame.Rect(WIDTH//2 - 220, HEIGHT//2 + 40, 200, 50)
        pygame.draw.rect(sc, (50, 180, 80), self.btn_replay, border_radius=8)
        pygame.draw.rect(sc, (30, 120, 50), self.btn_replay, 3, border_radius=8)
        t_replay = self.font_sm.render("> REPLAY <", True, WHITE)
        sc.blit(t_replay, t_replay.get_rect(center=self.btn_replay.center))

        # World map button
        self.btn_map = pygame.Rect(WIDTH//2 + 20, HEIGHT//2 + 40, 200, 50)
        pygame.draw.rect(sc, (40, 112, 248), self.btn_map, border_radius=8)
        pygame.draw.rect(sc, (24, 72, 176), self.btn_map, 3, border_radius=8)
        t_map = self.font_sm.render("> WORLD MAP <", True, WHITE)
        sc.blit(t_map, t_map.get_rect(center=self.btn_map.center))

    def _draw_lose(self, sc):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((40, 10, 10, 184))
        sc.blit(overlay, (0, 0))
        t1 = self.font_lg.render("GAME OVER", True, RED)
        t2 = self.font_md.render("You reached a negative score!", True, (255, 150, 150))
        t3 = self.font_sm.render("Click or [R] to try again", True, (255, 200, 200))
        sc.blit(t1, t1.get_rect(center=(WIDTH//2, HEIGHT//2-50)))
        sc.blit(t2, t2.get_rect(center=(WIDTH//2, HEIGHT//2+10)))
        sc.blit(t3, t3.get_rect(center=(WIDTH//2, HEIGHT//2+55)))

    def _draw_hud(self, sc):
        banner = pygame.Surface((WIDTH, 38), pygame.SRCALPHA)
        banner.fill((10, 5, 20, 166))
        sc.blit(banner, (0, 0))
        pygame.draw.line(sc, (255,140,50), (0,38), (WIDTH,38), 1)
        ts = self.font_sm.render(
            f"Score: {self.score}/{GOAL}   ★ Best: {self.best}",
            True, (255, 204, 102))
        sc.blit(ts, (15, 8))
        if self.state == "aim":
            hint = self.font_sm.render("Click to launch!", True, (255, 200, 100))
            sc.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT-10)))


# ═══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    Game().run()