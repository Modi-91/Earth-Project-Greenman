"""
mainbasket.py — Jeu éducatif Éco-Basket
Lance les déchets dans la bonne poubelle avec un arc style NBA 2K !
Usage : pip install pygame && python mainbasket.py
"""
import pygame, sys, math, random
from settings import *
from physics import Trajectoire
from bins import Poubelle, dessiner_dechet, dessiner_environnement

# ── Particule (effet visuel) ───────────────────────────────
class Particule:
    def __init__(self, x, y, couleur):
        a, v = random.uniform(0, 6.28), random.uniform(1.5, 5)
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(a)*v, math.sin(a)*v - 2
        self.vie = random.randint(25, 50)
        self.couleur, self.r = couleur, random.randint(3, 7)
    def maj(self):
        self.x += self.vx; self.y += self.vy; self.vy += 0.12; self.vie -= 1
    def dessiner(self, surf):
        if self.vie > 0:
            a = int(255 * self.vie / 50)
            s = pygame.Surface((self.r*2, self.r*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.couleur, a), (self.r, self.r), self.r)
            surf.blit(s, (int(self.x)-self.r, int(self.y)-self.r))

# ── Classe principale ─────────────────────────────────────
class Jeu:
    def __init__(self):
        pygame.init()
        self.ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
        pygame.display.set_caption(TITRE)
        self.horloge = pygame.time.Clock()
        self.font_gd = pygame.font.SysFont("arial", 42, bold=True)
        self.font_md = pygame.font.SysFont("arial", 26, bold=True)
        self.font_pt = pygame.font.SysFont("arial", 18)
        self.poubelles = [Poubelle(n, c, cx) for n, c, cx in BINS]
        self.score, self.best = 0, 0
        self.traj = Trajectoire()
        self.particules = []
        self.etat, self.timer = "attente", 0  # attente|vol|resultat|victoire
        self.msg, self.msg_c = "", BLANC
        self.vol_pos = (POS_DEPART[0], POS_DEPART[1], 1.0)  # (x, y, échelle) en vol
        # fond pré-rendu (optimisation)
        self.fond = pygame.Surface((LARGEUR, HAUTEUR))
        dessiner_environnement(self.fond)
        # pile de déchets mélangée
        self.pioche = list(range(len(DECHETS)))
        random.shuffle(self.pioche)
        self.idx_p, self.dechet = 0, self.pioche[0]

    def prochain(self):
        self.idx_p = (self.idx_p + 1) % len(self.pioche)
        if self.idx_p == 0: random.shuffle(self.pioche)
        self.dechet = self.pioche[self.idx_p]

    def reset(self):
        self.best = max(self.best, self.score); self.score = 0
        self.etat = "attente"
        random.shuffle(self.pioche)
        self.idx_p, self.dechet = 0, self.pioche[0]

    # ── Boucle ─────────────────────────────────────────────
    def boucle(self):
        while True:
            self.evenements()
            self.maj()
            self.dessiner()
            pygame.display.flip()
            self.horloge.tick(FPS)

    def evenements(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r: self.reset()
                if ev.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if self.etat == "attente":
                    mx = max(80, min(LARGEUR-80, ev.pos[0]))
                    self.traj.lancer(POS_DEPART[0], POS_DEPART[1],
                                     mx, POUBELLE_Y + POUBELLE_H//2)
                    self.etat = "vol"
                elif self.etat == "victoire":
                    self.reset()

    def maj(self):
        for p in self.particules: p.maj()
        self.particules = [p for p in self.particules if p.vie > 0]
        if self.etat == "vol":
            self.vol_pos = self.traj.maj()
            if self.traj.terminee:
                self.verifier(self.vol_pos[0], self.vol_pos[1])
                self.etat, self.timer = "resultat", 70
        elif self.etat == "resultat":
            self.timer -= 1
            if self.timer <= 0:
                if self.score >= OBJECTIF:
                    self.best = max(self.best, self.score)
                    self.etat = "victoire"
                else:
                    self.prochain(); self.etat = "attente"

    def verifier(self, fx, fy):
        nom, cat = DECHETS[self.dechet]
        touche = -1
        for i, pb in enumerate(self.poubelles):
            if pb.contient(fx, fy): touche = i; break
        if touche == cat:
            self.score += 1; self.msg = "Bravo ! +1"
            self.msg_c, cp = (30,200,60), (100,255,100)
            self.poubelles[touche].flash = 120
        else:
            self.score = max(0, self.score - 1)
            self.msg = "Mauvaise poubelle ! −1" if touche >= 0 else "Raté ! −1"
            self.msg_c, cp = ROUGE, (255,80,80)
        for _ in range(20): self.particules.append(Particule(fx, fy, cp))

    # ── Rendu ──────────────────────────────────────────────
    def dessiner(self):
        s = self.ecran
        s.blit(self.fond, (0, 0))
        for pb in self.poubelles: pb.dessiner(s)
        mx, _ = pygame.mouse.get_pos()
        nom_d = DECHETS[self.dechet][0]

        if self.etat == "attente":
            # arc de visée
            cx_c = max(80, min(LARGEUR-80, mx))
            cy_c = POUBELLE_Y + POUBELLE_H//2
            pts = Trajectoire.apercu(POS_DEPART[0], POS_DEPART[1], cx_c, cy_c)
            for i, (px, py) in enumerate(pts):
                a, rr = max(40, 200-i*8), max(2, 5-i//5)
                s2 = pygame.Surface((rr*2, rr*2), pygame.SRCALPHA)
                pygame.draw.circle(s2, (255,255,255,a), (rr, rr), rr)
                s.blit(s2, (px-rr, py-rr))
            pygame.draw.circle(s, BLANC, (cx_c, cy_c), 14, 2)
            dessiner_dechet(s, nom_d, POS_DEPART[0], POS_DEPART[1])

        elif self.etat == "vol":
            ox, oy, ech = self.vol_pos
            # ombre
            oy_s = POS_DEPART[1]+(POUBELLE_Y+POUBELLE_H-POS_DEPART[1])*self.traj.t
            ow = int(20*ech)
            so = pygame.Surface((ow*2, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(so, (0,0,0,60), (0,0,ow*2,8))
            s.blit(so, (int(ox)-ow, int(oy_s)))
            dessiner_dechet(s, nom_d, ox, oy, ech)

        elif self.etat == "resultat":
            t = 28 + int(6*math.sin(self.timer*0.2))
            f = pygame.font.SysFont("arial", t, bold=True)
            txt = f.render(self.msg, True, self.msg_c)
            r = txt.get_rect(center=(LARGEUR//2, HAUTEUR//2+40))
            bg = pygame.Surface((r.w+20, r.h+10), pygame.SRCALPHA)
            pygame.draw.rect(bg,(0,0,0,100),(0,0,r.w+20,r.h+10),border_radius=10)
            s.blit(bg, (r.x-10, r.y-5)); s.blit(txt, r)
            dessiner_dechet(s, nom_d, POS_DEPART[0], POS_DEPART[1])

        elif self.etat == "victoire":
            v = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
            v.fill((0,0,0,120)); s.blit(v, (0,0))
            t1 = self.font_gd.render("BRAVO ! Tu as gagné !", True, JAUNE)
            t2 = self.font_md.render(
                f"Score : {self.score}  |  Meilleur : {self.best}", True, BLANC)
            t3 = self.font_pt.render("Clique ou [R] pour rejouer", True, GRIS)
            s.blit(t1, t1.get_rect(center=(LARGEUR//2, HAUTEUR//2-50)))
            s.blit(t2, t2.get_rect(center=(LARGEUR//2, HAUTEUR//2+10)))
            s.blit(t3, t3.get_rect(center=(LARGEUR//2, HAUTEUR//2+55)))

        for p in self.particules: p.dessiner(s)
        self.dessiner_ui(s)

    def dessiner_ui(self, s):
        b = pygame.Surface((LARGEUR, 38), pygame.SRCALPHA); b.fill((0,0,0,100))
        s.blit(b, (0, 0))
        sc = self.font_pt.render(
            f"Score : {self.score}/{OBJECTIF}   ★ Meilleur : {self.best}", True, BLANC)
        s.blit(sc, (15, 8))
        if self.etat != "victoire":
            nom, cat = DECHETS[self.dechet]
            lab = self.font_md.render(nom, True, BLANC)
            hin = self.font_pt.render(f"→ {BINS[cat][0]}", True, JAUNE)
            lw = max(lab.get_width(), hin.get_width()) + 20
            bg = pygame.Surface((lw, 58), pygame.SRCALPHA)
            pygame.draw.rect(bg,(0,0,0,110),(0,0,lw,58),border_radius=10)
            s.blit(bg, (LARGEUR//2-lw//2, HAUTEUR-73))
            s.blit(lab, lab.get_rect(center=(LARGEUR//2, HAUTEUR-56)))
            s.blit(hin, hin.get_rect(center=(LARGEUR//2, HAUTEUR-35)))
        if self.etat == "attente":
            txt = self.font_pt.render("Clique pour lancer !", True, BLANC)
            s.blit(txt, txt.get_rect(center=(LARGEUR//2, HAUTEUR-10)))

if __name__ == "__main__":
    Jeu().boucle()