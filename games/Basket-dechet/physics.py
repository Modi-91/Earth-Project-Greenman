"""physics.py — Trajectoire parabolique style NBA 2K"""
from settings import VITESSE_ANIM


class Trajectoire:

    def __init__(self):
        self.x0      = 0
        self.y0      = 0
        self.cible_x = 0
        self.cible_y = 0
        self.t       = 0.0
        self.terminee = False
        self.pos     = (0, 0, 1.0)

    def lancer(self, x0, y0, cible_x, cible_y):
        self.x0      = x0
        self.y0      = y0
        self.cible_x = cible_x
        self.cible_y = cible_y
        self.t       = 0.0
        self.terminee = False

    def maj(self):
        self.t = min(1.0, self.t + VITESSE_ANIM)
        t = self.t
        x = self.x0 + (self.cible_x - self.x0) * t
        y = self.y0 + (self.cible_y - self.y0) * t - 4 * 200 * t * (1 - t)
        echelle = 1.0 - 0.4 * t
        self.pos = (x, y, echelle)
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