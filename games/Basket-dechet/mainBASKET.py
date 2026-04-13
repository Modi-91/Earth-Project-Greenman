"""
mainbasket.py — Jeu éducatif Éco-Basket
Lance les déchets dans la bonne poubelle avec un arc style NBA 2K !
Usage : pip install pygame && python mainbasket.py
"""

import pygame
import sys
import math
import random

from settings import *
from physics import Trajectoire
from bins import Poubelle, dessiner_dechet, dessiner_environnement


# ═══════════════════════════════════════════════════════════════
#  PARTICULE — petit effet visuel d'explosion au contact
# ═══════════════════════════════════════════════════════════════
class Particule:
    """Mini cercle coloré qui jaillit quand l'objet atterrit."""

    def __init__(self, x, y, couleur):
        angle = random.uniform(0, 2 * math.pi)
        vitesse = random.uniform(1.5, 5)
        self.x, self.y = x, y
        self.vx = math.cos(angle) * vitesse
        self.vy = math.sin(angle) * vitesse - 2
        self.vie = random.randint(25, 50)
        self.couleur = couleur
        self.rayon = random.randint(3, 7)

    def maj(self):
        """Avancer d'une frame (gravité simplifiée)."""
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.12
        self.vie -= 1

    def dessiner(self, surface):
        """Afficher avec transparence décroissante."""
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
#  JEU — classe principale qui gère toute la partie
# ═══════════════════════════════════════════════════════════════
class Jeu:
    """
    Machine à états du jeu :
        attente  → le joueur vise avec la souris
        vol      → l'objet suit sa trajectoire parabolique
        resultat → on affiche +1 ou −1 pendant quelques frames
        victoire → le joueur a atteint l'objectif
    """

    # ── Initialisation ─────────────────────────────────────
    def __init__(self):
        pygame.init()
        self.ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
        pygame.display.set_caption(TITRE)
        self.horloge = pygame.time.Clock()

        # Polices d'affichage
        self.font_gd = pygame.font.SysFont("arial", 42, bold=True)
        self.font_md = pygame.font.SysFont("arial", 26, bold=True)
        self.font_pt = pygame.font.SysFont("arial", 18)

        # Création des 4 poubelles
        self.poubelles = [Poubelle(nom, couleur, cx)
                          for nom, couleur, cx in BINS]

        # Score et meilleur score
        self.score = 0
        self.best = 0

        # Moteur de lancer
        self.traj = Trajectoire()
        self.vol_pos = (POS_DEPART[0], POS_DEPART[1], 1.0)

        # Effets visuels
        self.particules = []

        # État du jeu
        self.etat = "attente"
        self.timer = 0
        self.msg = ""
        self.msg_c = BLANC

        # Fond pré-rendu une seule fois (optimisation)
        self.fond = pygame.Surface((LARGEUR, HAUTEUR))
        dessiner_environnement(self.fond)

        # Pile de déchets mélangée (cycle sans répétition)
        self.pioche = list(range(len(DECHETS)))
        random.shuffle(self.pioche)
        self.idx_pioche = 0
        self.dechet = self.pioche[0]

    # ── Navigation dans la pile de déchets ─────────────────
    def prochain_dechet(self):
        """Passer au déchet suivant (re-mélanger si cycle terminé)."""
        self.idx_pioche = (self.idx_pioche + 1) % len(self.pioche)
        if self.idx_pioche == 0:
            random.shuffle(self.pioche)
        self.dechet = self.pioche[self.idx_pioche]

    def reinitialiser(self):
        """Remettre la partie à zéro (garder le meilleur score)."""
        self.best = max(self.best, self.score)
        self.score = 0
        self.etat = "attente"
        random.shuffle(self.pioche)
        self.idx_pioche = 0
        self.dechet = self.pioche[0]

    # ═══════════════════════════════════════════════════════
    #  BOUCLE PRINCIPALE — 60 FPS
    # ═══════════════════════════════════════════════════════
    def boucle(self):
        """Boucle infinie : événements → logique → rendu."""
        while True:
            self.gerer_evenements()
            self.mettre_a_jour()
            self.dessiner()
            pygame.display.flip()
            self.horloge.tick(FPS)

    # ═══════════════════════════════════════════════════════
    #  1. ÉVÉNEMENTS — clavier et souris
    # ═══════════════════════════════════════════════════════
    def gerer_evenements(self):
        """Lire tous les événements Pygame de cette frame."""
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    self.reinitialiser()
                elif ev.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self._gerer_clic(ev.pos)

    def _gerer_clic(self, position):
        """Traiter un clic gauche selon l'état courant."""
        if self.etat == "attente":
            mx = max(80, min(LARGEUR - 80, position[0]))
            cible_y = POUBELLE_Y + POUBELLE_H // 2
            self.traj.lancer(POS_DEPART[0], POS_DEPART[1], mx, cible_y)
            self.etat = "vol"

        elif self.etat == "victoire":
            self.reinitialiser()

    # ═══════════════════════════════════════════════════════
    #  2. LOGIQUE — physique, score, transitions d'état
    # ═══════════════════════════════════════════════════════
    def mettre_a_jour(self):
        """Mettre à jour la logique du jeu (appelé chaque frame)."""
        # Animer les particules
        for p in self.particules:
            p.maj()
        self.particules = [p for p in self.particules if p.vie > 0]

        # Logique selon l'état
        if self.etat == "vol":
            self._maj_vol()
        elif self.etat == "resultat":
            self._maj_resultat()

    def _maj_vol(self):
        """Faire avancer l'objet sur sa trajectoire."""
        self.vol_pos = self.traj.maj()
        if self.traj.terminee:
            self._verifier_tri(self.vol_pos[0], self.vol_pos[1])
            self.etat = "resultat"
            self.timer = 70

    def _maj_resultat(self):
        """Décompter le timer puis passer à la suite."""
        self.timer -= 1
        if self.timer <= 0:
            if self.score >= OBJECTIF:
                self.best = max(self.best, self.score)
                self.etat = "victoire"
            else:
                self.prochain_dechet()
                self.etat = "attente"

    def _verifier_tri(self, fx, fy):
        """L'objet est-il tombé dans la bonne poubelle ?"""
        _nom, categorie = DECHETS[self.dechet]

        # Chercher quelle poubelle a été touchée
        touche = -1
        for i, pb in enumerate(self.poubelles):
            if pb.contient(fx, fy):
                touche = i
                break

        # Bonne poubelle → +1, sinon → −1
        if touche == categorie:
            self.score += 1
            self.msg = "Bravo ! +1"
            self.msg_c = (30, 200, 60)
            couleur_part = (100, 255, 100)
            self.poubelles[touche].flash = 120
        else:
            self.score = max(0, self.score - 1)
            self.msg = ("Mauvaise poubelle ! −1" if touche >= 0
                        else "Raté ! −1")
            self.msg_c = ROUGE
            couleur_part = (255, 80, 80)

        for _ in range(20):
            self.particules.append(Particule(fx, fy, couleur_part))

    # ═══════════════════════════════════════════════════════
    #  3. RENDU — dessiner chaque frame
    # ═══════════════════════════════════════════════════════
    def dessiner(self):
        """Dessiner le décor, les poubelles, l'objet et l'interface."""
        ecran = self.ecran
        ecran.blit(self.fond, (0, 0))

        for pb in self.poubelles:
            pb.dessiner(ecran)

        # Contenu spécifique à chaque état
        if self.etat == "attente":
            self._dessiner_visee(ecran)
        elif self.etat == "vol":
            self._dessiner_vol(ecran)
        elif self.etat == "resultat":
            self._dessiner_resultat(ecran)
        elif self.etat == "victoire":
            self._dessiner_victoire(ecran)

        for p in self.particules:
            p.dessiner(ecran)

        self._dessiner_interface(ecran)

    def _dessiner_visee(self, ecran):
        """Afficher l'arc de visée et l'objet au point de départ."""
        mx, _ = pygame.mouse.get_pos()
        cx_cible = max(80, min(LARGEUR - 80, mx))
        cy_cible = POUBELLE_Y + POUBELLE_H // 2

        # Arc en pointillés
        pts = Trajectoire.apercu(POS_DEPART[0], POS_DEPART[1],
                                 cx_cible, cy_cible)
        for i, (px, py) in enumerate(pts):
            alpha = max(40, 200 - i * 8)
            rayon = max(2, 5 - i // 5)
            s = pygame.Surface((rayon * 2, rayon * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 255, alpha),
                               (rayon, rayon), rayon)
            ecran.blit(s, (px - rayon, py - rayon))

        # Réticule sur la cible
        pygame.draw.circle(ecran, BLANC, (cx_cible, cy_cible), 14, 2)

        # Objet au point de départ
        dessiner_dechet(ecran, DECHETS[self.dechet][0],
                        POS_DEPART[0], POS_DEPART[1])

    def _dessiner_vol(self, ecran):
        """Afficher l'objet en vol avec son ombre au sol."""
        ox, oy, echelle = self.vol_pos
        nom = DECHETS[self.dechet][0]

        # Ombre au sol
        ombre_y = (POS_DEPART[1]
                   + (POUBELLE_Y + POUBELLE_H - POS_DEPART[1]) * self.traj.t)
        ow = int(20 * echelle)
        s_ombre = pygame.Surface((ow * 2, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(s_ombre, (0, 0, 0, 60), (0, 0, ow * 2, 8))
        ecran.blit(s_ombre, (int(ox) - ow, int(ombre_y)))

        # Objet en vol (réduit par la profondeur)
        dessiner_dechet(ecran, nom, ox, oy, echelle)

    def _dessiner_resultat(self, ecran):
        """Afficher le message animé (+1 / −1)."""
        taille = 28 + int(6 * math.sin(self.timer * 0.2))
        font = pygame.font.SysFont("arial", taille, bold=True)
        texte = font.render(self.msg, True, self.msg_c)
        rect = texte.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 40))

        fond = pygame.Surface((rect.w + 20, rect.h + 10), pygame.SRCALPHA)
        pygame.draw.rect(fond, (0, 0, 0, 100),
                         (0, 0, rect.w + 20, rect.h + 10), border_radius=10)
        ecran.blit(fond, (rect.x - 10, rect.y - 5))
        ecran.blit(texte, rect)

        dessiner_dechet(ecran, DECHETS[self.dechet][0],
                        POS_DEPART[0], POS_DEPART[1])

    def _dessiner_victoire(self, ecran):
        """Afficher l'écran de victoire."""
        voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 120))
        ecran.blit(voile, (0, 0))

        t1 = self.font_gd.render("BRAVO ! Tu as gagné !", True, JAUNE)
        t2 = self.font_md.render(
            f"Score : {self.score}  |  Meilleur : {self.best}", True, BLANC)
        t3 = self.font_pt.render("Clique ou [R] pour rejouer", True, GRIS)
        ecran.blit(t1, t1.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 50)))
        ecran.blit(t2, t2.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 10)))
        ecran.blit(t3, t3.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 55)))

    def _dessiner_interface(self, ecran):
        """Bandeau du haut (score) + info déchet en bas."""
        # Bandeau score
        bandeau = pygame.Surface((LARGEUR, 38), pygame.SRCALPHA)
        bandeau.fill((0, 0, 0, 100))
        ecran.blit(bandeau, (0, 0))
        texte_score = self.font_pt.render(
            f"Score : {self.score}/{OBJECTIF}   ★ Meilleur : {self.best}",
            True, BLANC)
        ecran.blit(texte_score, (15, 8))

        # Nom et catégorie du déchet en bas
        if self.etat != "victoire":
            nom, cat = DECHETS[self.dechet]
            label = self.font_md.render(nom, True, BLANC)
            indice = self.font_pt.render(f"→ {BINS[cat][0]}", True, JAUNE)
            largeur = max(label.get_width(), indice.get_width()) + 20
            fond = pygame.Surface((largeur, 58), pygame.SRCALPHA)
            pygame.draw.rect(fond, (0, 0, 0, 110),
                             (0, 0, largeur, 58), border_radius=10)
            ecran.blit(fond, (LARGEUR // 2 - largeur // 2, HAUTEUR - 73))
            ecran.blit(label,
                       label.get_rect(center=(LARGEUR // 2, HAUTEUR - 56)))
            ecran.blit(indice,
                       indice.get_rect(center=(LARGEUR // 2, HAUTEUR - 35)))

        # Instruction
        if self.etat == "attente":
            txt = self.font_pt.render("Clique pour lancer !", True, BLANC)
            ecran.blit(txt,
                       txt.get_rect(center=(LARGEUR // 2, HAUTEUR - 10)))


# ═══════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    jeu = Jeu()
    jeu.boucle()