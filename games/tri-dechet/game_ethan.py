# =============================================================================
# JEU : TRI DES DECHETS
# =============================================================================
# Concept : Des déchets tombent du haut de l'écran.
#           Le joueur déplace une poubelle (gauche/droite) pour les attraper.
#           La vitesse augmente au fil du temps.
#           Score +1 si attrapé, -1 si raté.
# Contrôles : Flèche gauche / droite   OU   A / D
# =============================================================================

import pygame   # Bibliothèque pour créer le jeu (fenêtre, images, sons)
import random   # Pour choisir aléatoirement quel déchet tombe et où
import sys      # Pour quitter proprement le programme

# -----------------------------------------------------------------------------
# INITIALISATION DE PYGAME
# -----------------------------------------------------------------------------
pygame.init()  # Démarre tous les modules de pygame (affichage, événements…)

# --- Dimensions de la fenêtre ---
LARGEUR  = 600  # Largeur en pixels
HAUTEUR  = 800  # Hauteur en pixels

# --- Création de la fenêtre ---
ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("♻ Jeu de tri des déchets")  # Titre de la fenêtre

# --- Horloge pour limiter la vitesse du jeu ---
horloge = pygame.time.Clock()
FPS = 60  # Images par seconde (60 = animation fluide)

# =============================================================================
# COULEURS  (format RGB : Rouge, Vert, Bleu — valeurs entre 0 et 255)
# =============================================================================
BLANC      = (255, 255, 255)
NOIR       = (0,   0,   0)
GRIS_FOND  = (30,  30,  50)   # Fond sombre bleuté
GRIS_CLAIR = (180, 180, 200)
VERT       = (80,  200, 120)  # Couleur du score positif
ROUGE      = (220, 80,  80)   # Couleur du score négatif
JAUNE      = (255, 220, 50)   # Titre / mise en valeur
BLEU_CIEL  = (100, 180, 255)

# =============================================================================
# DONNÉES DES DÉCHETS
# =============================================================================
# Chaque déchet est défini par :
#   "nom"    : ce qu'on affiche
#   "emoji"  : le caractère affiché sur l'objet tombant
#   "couleur": couleur du bloc
DECHETS = [
    {"nom": "Pomme",    "emoji": "🍎", "couleur": (220, 60,  60 )},
    {"nom": "Plastique","emoji": "🍶", "couleur": (80,  160, 220)},
    {"nom": "Journal",  "emoji": "📰", "couleur": (200, 180, 100)},
    {"nom": "Pile",     "emoji": "🔋", "couleur": (100, 200, 80 )},
    {"nom": "Chewing",  "emoji": "🍬", "couleur": (220, 100, 200)},
]

# Objets NON recyclables : à éviter ! (-3 points si attrapés)
# Taux d'apparition : 15% des nouveaux objets spawned
NON_RECYCLABLES = [
    {"nom": "Déchet nucléaire", "emoji": "☢️",  "couleur": (180, 50,  50 )},
    {"nom": "Seringue",         "emoji": "💉",  "couleur": (160, 40,  40 )},
    {"nom": "Crâne",            "emoji": "💀",  "couleur": (140, 30,  30 )},
]
TAUX_NON_RECYCLABLE = 0.15  # 15% de chance d'apparition

# =============================================================================
# CLASSE : Dechet  (représente un objet recyclable qui tombe)
# =============================================================================
class Dechet:
    """
    Un déchet est un bloc carré qui tombe verticalement.
    Il a une position (x, y), une taille et une vitesse de chute.
    """

    TAILLE = 55  # Taille du carré en pixels (largeur = hauteur)

    def __init__(self, vitesse):
        """
        Crée un nouveau déchet recyclable à une position horizontale aléatoire,
        tout en haut de l'écran.

        Paramètre :
            vitesse (float) : à quelle vitesse l'objet tombe (pixels/frame)
        """
        # Choisit aléatoirement un type de déchet dans la liste
        self.info = random.choice(DECHETS)
        self.toxique = False  # Déchet recyclable : pas de pénalité

        # Position horizontale aléatoire, en restant dans la fenêtre
        self.x = random.randint(0, LARGEUR - self.TAILLE)
        self.y = -self.TAILLE  # On part de juste au-dessus de l'écran

        self.vitesse = vitesse  # Vitesse de chute (augmente au fil du temps)

        # Police pour afficher l'emoji sur le déchet
        self.police_emoji = pygame.font.SysFont("Segoe UI Emoji", 36)

    def mettre_a_jour(self):
        """
        Fait tomber le déchet : on ajoute la vitesse à y
        (y augmente vers le bas en pygame).
        """
        self.y += self.vitesse

    def est_sorti(self):
        """
        Retourne True si le déchet a dépassé le bas de l'écran
        (il n'a pas été rattrapé).
        """
        return self.y > HAUTEUR

    def get_rect(self):
        """
        Retourne le rectangle de collision du déchet (utilisé pour
        détecter si la poubelle le touche).
        pygame.Rect(x, y, largeur, hauteur)
        """
        return pygame.Rect(self.x, self.y, self.TAILLE, self.TAILLE)

    def dessiner(self, surface):
        """
        Dessine le déchet sur la surface (l'écran) :
          1. Un carré de la couleur du déchet
          2. Un contour blanc
          3. L'emoji centré dedans
        """
        rect = self.get_rect()

        # --- Fond coloré avec coins légèrement arrondis ---
        pygame.draw.rect(surface, self.info["couleur"], rect, border_radius=10)
        # --- Contour blanc ---
        pygame.draw.rect(surface, BLANC, rect, 2, border_radius=10)

        # --- Emoji au centre du carré ---
        texte = self.police_emoji.render(self.info["emoji"], True, BLANC)
        # Centrer le texte dans le rectangle
        tx = rect.centerx - texte.get_width()  // 2
        ty = rect.centery - texte.get_height() // 2
        surface.blit(texte, (tx, ty))  # "blit" = coller une image sur une surface


# =============================================================================
# CLASSE : DechetToxique  (objet NON recyclable — à éviter !)
# =============================================================================
class DechetToxique(Dechet):
    """
    Objet non recyclable qui tombe rarement (15% de chance).
    Si le joueur l'attrape, il perd 3 points.
    Visuellement distinct : contour rouge clignotant + fond sombre.
    """

    def __init__(self, vitesse):
        super().__init__(vitesse)
        self.info = random.choice(NON_RECYCLABLES)  # Remplace par un objet toxique
        self.toxique = True  # Marqueur pour la logique de collision
        self._pulse = 0      # Compteur pour l'animation du contour

    def dessiner(self, surface):
        """
        Dessine l'objet toxique avec un contour rouge pulsant
        pour le distinguer clairement des déchets normaux.
        """
        rect = self.get_rect()
        self._pulse = (self._pulse + 5) % 360

        # Fond très sombre, teinte rouge
        pygame.draw.rect(surface, self.info["couleur"], rect, border_radius=10)

        # Contour rouge épais / pulsant (épaisseur 3 ou 5 selon le cycle)
        epaisseur = 5 if (self._pulse // 30) % 2 == 0 else 3
        pygame.draw.rect(surface, ROUGE, rect, epaisseur, border_radius=10)

        # Emoji centré
        texte = self.police_emoji.render(self.info["emoji"], True, BLANC)
        tx = rect.centerx - texte.get_width()  // 2
        ty = rect.centery - texte.get_height() // 2
        surface.blit(texte, (tx, ty))

        # Étiquette "⚠" en haut du bloc pour alerter le joueur
        police_warn = pygame.font.SysFont("Segoe UI Emoji", 16, bold=True)
        warn = police_warn.render("⚠ NON RECYCLABLE", True, JAUNE)
        surface.blit(warn, (rect.x, rect.y - 18))


# =============================================================================
# CLASSE : Poubelle  (le personnage contrôlé par le joueur)
# =============================================================================
class Poubelle:
    """
    La poubelle est le "personnage" du joueur.
    Elle se déplace horizontalement en bas de l'écran.
    """

    LARGEUR  = 90   # Largeur de la poubelle
    HAUTEUR  = 70   # Hauteur de la poubelle
    VITESSE  = 7    # Pixels parcourus par image quand on appuie sur une touche

    def __init__(self):
        """
        Place la poubelle au centre en bas de l'écran.
        """
        self.x = LARGEUR  // 2 - self.LARGEUR // 2  # Centré horizontalement
        self.y = HAUTEUR  - self.HAUTEUR - 20        # 20px du bas de l'écran
        self.police = pygame.font.SysFont("Segoe UI Emoji", 52)

    def deplacer(self, direction):
        """
        Déplace la poubelle à gauche ou à droite.

        Paramètre :
            direction (int) : -1 pour gauche, +1 pour droite
        """
        self.x += direction * self.VITESSE

        # Empêche la poubelle de sortir de la fenêtre (on bloque aux bords)
        self.x = max(0, min(self.x, LARGEUR - self.LARGEUR))

    def get_rect(self):
        """
        Retourne le rectangle de collision de la poubelle.
        """
        return pygame.Rect(self.x, self.y, self.LARGEUR, self.HAUTEUR)

    def dessiner(self, surface):
        """
        Dessine la poubelle : un rectangle gris avec le symbole ♻ dessus.
        """
        rect = self.get_rect()

        # Corps de la poubelle (vert sombre)
        pygame.draw.rect(surface, (50, 130, 80), rect, border_radius=8)
        pygame.draw.rect(surface, BLANC, rect, 2, border_radius=8)

        # Couvercle (bande en haut)
        couvercle = pygame.Rect(self.x - 5, self.y, self.LARGEUR + 10, 14)
        pygame.draw.rect(surface, (70, 170, 100), couvercle, border_radius=5)
        pygame.draw.rect(surface, BLANC, couvercle, 2, border_radius=5)

        # Symbole recyclage centré
        texte = self.police.render("♻", True, BLANC)
        tx = rect.centerx - texte.get_width()  // 2
        ty = rect.centery - texte.get_height() // 2 + 5
        surface.blit(texte, (tx, ty))


# =============================================================================
# CLASSE : Particule  (petit effet visuel quand on attrape un déchet)
# =============================================================================
class Particule:
    """
    Petits points colorés qui apparaissent quand on attrape un déchet.
    Ils remontent et disparaissent progressivement (effet "explosion").
    """

    def __init__(self, x, y, couleur):
        self.x = x
        self.y = y
        self.couleur = couleur
        # Vitesse aléatoire dans toutes les directions
        self.vx = random.uniform(-3, 3)   # Vitesse horizontale
        self.vy = random.uniform(-5, -1)  # Vitesse verticale (vers le haut)
        self.duree = random.randint(20, 40)  # Durée de vie en frames
        self.rayon = random.randint(3, 7)

    def mettre_a_jour(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2       # Gravité légère sur les particules
        self.duree -= 1

    def est_morte(self):
        return self.duree <= 0

    def dessiner(self, surface):
        # Transparence progressive : la particule s'efface en vieillissant
        alpha = int(255 * (self.duree / 40))
        alpha = max(0, min(255, alpha))
        couleur = (*self.couleur, alpha)

        # Surface temporaire pour gérer la transparence
        surf = pygame.Surface((self.rayon * 2, self.rayon * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, couleur, (self.rayon, self.rayon), self.rayon)
        surface.blit(surf, (int(self.x) - self.rayon, int(self.y) - self.rayon))


# =============================================================================
# FONCTIONS UTILITAIRES
# =============================================================================

def dessiner_fond(surface):
    """
    Dessine le fond dégradé du jeu (du haut vers le bas).
    """
    # Dégradé vertical simple : on dessine des lignes horizontales
    for i in range(HAUTEUR):
        ratio = i / HAUTEUR  # 0.0 en haut, 1.0 en bas
        r = int(20  + ratio * 10)
        g = int(20  + ratio * 10)
        b = int(45  + ratio * 20)
        pygame.draw.line(surface, (r, g, b), (0, i), (LARGEUR, i))


def dessiner_hud(surface, score, meilleur_score, niveau, temps_restant, police, police_petite):
    """
    HUD = Heads-Up Display : les informations affichées en permanence à l'écran.
    Affiche le score, le meilleur score, le temps et le niveau actuel.
    """
    # --- Score ---
    couleur_score = VERT if score >= 0 else ROUGE
    txt_score = police.render(f"Score : {score}/10", True, couleur_score)
    surface.blit(txt_score, (15, 15))

    # --- Meilleur score ---
    txt_best = police_petite.render(f"Meilleur : {meilleur_score}", True, GRIS_CLAIR)
    surface.blit(txt_best, (15, 60))

    # --- Niveau (vitesse) ---
    txt_niv = police_petite.render(f"Niveau {niveau}", True, JAUNE)
    surface.blit(txt_niv, (LARGEUR - txt_niv.get_width() - 15, 15))

    # --- Temps restant ---
    secondes = max(0, temps_restant // FPS)
    couleur_temps = VERT if secondes > 10 else ROUGE
    txt_temps = police.render(f"{secondes}s", True, couleur_temps)
    surface.blit(txt_temps, (LARGEUR // 2 - txt_temps.get_width() // 2, 15))

    # --- Ligne de séparation ---
    pygame.draw.line(surface, (60, 60, 90), (0, 80), (LARGEUR, 80), 2)


def ecran_accueil(surface, police_titre, police, police_petite):
    """
    Affiche l'écran de démarrage du jeu et attend que le joueur appuie sur Espace.
    Retourne True si le joueur veut jouer, False s'il ferme la fenêtre.
    """
    en_attente = True
    clignotement = 0  # Compteur pour faire clignoter le texte "Appuie sur Espace"

    while en_attente:
        # --- Gestion des événements ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False  # Le joueur a fermé la fenêtre
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True  # Le joueur veut commencer

        # --- Dessin de l'écran d'accueil ---
        dessiner_fond(surface)

        # Titre principal
        titre = police_titre.render("TRI DES DECHETS", True, JAUNE)
        surface.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 130))

        # Sous-titre
        sous = police.render("Attrape les dechets avec ta poubelle !", True, BLANC)
        surface.blit(sous, (LARGEUR // 2 - sous.get_width() // 2, 220))

        # Instructions
        instructions = [
            "< > ou Q / D  :  deplacer la poubelle",
            "Score +1 si attrape  |  -1 si rate",
            "Objectif : Atteindre 10 points en 30 secondes !",
            "⚠ Evite les objets NON RECYCLABLES : -3 points !",
            "Le jeu s'arrete tout de suite si ton score passe sous 0 !",
        ]
        for i, ligne in enumerate(instructions):
            txt = police_petite.render(ligne, True, GRIS_CLAIR)
            surface.blit(txt, (LARGEUR // 2 - txt.get_width() // 2, 310 + i * 35))

        # Liste des déchets (petit aperçu texte)
        noms = "  |  ".join(d["nom"] for d in DECHETS)
        txt_noms = police_petite.render(noms, True, GRIS_CLAIR)
        surface.blit(txt_noms, (LARGEUR // 2 - txt_noms.get_width() // 2, 430))

        # Texte clignotant
        clignotement += 1
        if (clignotement // 30) % 2 == 0:  # Alterne toutes les 30 frames
            txt_espace = police.render(">> Appuie sur ESPACE pour jouer <<", True, VERT)
            surface.blit(txt_espace, (LARGEUR // 2 - txt_espace.get_width() // 2, 520))

        pygame.display.flip()  # Met à jour l'affichage
        horloge.tick(FPS)

    return False


def ecran_game_over(surface, score, meilleur_score, police_titre, police, police_petite):
    """
    Affiche l'écran de fin de partie.
    Retourne True si le joueur veut rejouer, False pour quitter.
    """
    en_attente = True
    victoire = (score >= 10)

    btn_replay = pygame.Rect(LARGEUR // 2 - 120, 420, 240, 50)
    btn_map = pygame.Rect(LARGEUR // 2 - 120, 490, 240, 50)

    while en_attente:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_r:
                    return True   # Rejouer
                if event.key == pygame.K_ESCAPE:
                    return False  # Quitter
                if event.key == pygame.K_m and victoire:
                    pygame.quit()
                    sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_replay.collidepoint(event.pos):
                    return True
                if victoire and btn_map.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

        dessiner_fond(surface)

        if victoire:
            titre = police_titre.render("VICTOIRE !", True, VERT)
            msg = police_petite.render("Objectif atteint (10 pts minimum) !", True, BLANC)
        else:
            titre = police_titre.render("GAME OVER", True, ROUGE)
            msg = police_petite.render("Objectif : 10 pts. Tu n'y es pas !", True, BLANC)

        surface.blit(titre, (LARGEUR // 2 - titre.get_width() // 2, 130))
        surface.blit(msg, (LARGEUR // 2 - msg.get_width() // 2, 200))

        # --- Score final ---
        txt_score = police.render(f"Ton score : {score}", True, BLANC)
        surface.blit(txt_score, (LARGEUR // 2 - txt_score.get_width() // 2, 260))

        # --- Meilleur score ---
        couleur_best = JAUNE if score >= meilleur_score else GRIS_CLAIR
        txt_best = police.render(f"Meilleur score : {meilleur_score}", True, couleur_best)
        surface.blit(txt_best, (LARGEUR // 2 - txt_best.get_width() // 2, 310))

        if score >= meilleur_score and score > 0:
            txt_record = police_petite.render("*** Nouveau record ! ***", True, JAUNE)
            surface.blit(txt_record, (LARGEUR // 2 - txt_record.get_width() // 2, 360))

        # --- Boutons ---
        pygame.draw.rect(surface, VERT, btn_replay, border_radius=8)
        pygame.draw.rect(surface, BLANC, btn_replay, 2, border_radius=8)
        txt_rep = police_petite.render("> REJOUER <", True, NOIR)
        surface.blit(txt_rep, txt_rep.get_rect(center=btn_replay.center))

        if victoire:
            pygame.draw.rect(surface, BLEU_CIEL, btn_map, border_radius=8)
            pygame.draw.rect(surface, BLANC, btn_map, 2, border_radius=8)
            txt_map = police_petite.render("> WORLD MAP <", True, NOIR)
            surface.blit(txt_map, txt_map.get_rect(center=btn_map.center))
        else:
            txt_indice = police_petite.render("(Atteins 10 pts pour quitter ce niveau)", True, GRIS_CLAIR)
            surface.blit(txt_indice, txt_indice.get_rect(center=(LARGEUR//2, 515)))

        pygame.display.flip()
        horloge.tick(FPS)

    return False


# =============================================================================
# BOUCLE PRINCIPALE DU JEU
# =============================================================================

def jouer(meilleur_score, police_titre, police, police_petite):
    """
    Lance une partie complète.
    Retourne le score final de la partie.
    """

    # --- Création des objets de jeu ---
    poubelle  = Poubelle()
    dechets   = []    # Liste des déchets actuellement en train de tomber
    particules = []   # Liste des particules d'effet visuel

    # --- Variables de jeu ---
    score        = 0
    vitesse_base = 3.0    # Vitesse initiale de chute des déchets
    niveau       = 1      # Niveau affiché (augmente avec le score)
    temps_restant = 30 * FPS # 30 secondes de jeu

    # Délai entre l'apparition de chaque déchet (en frames)
    delai_apparition     = 90   # Un déchet toutes les 90 frames (= 1,5s à 60fps)
    compteur_apparition  = 0    # Compteur qui s'incrémente à chaque frame

    # Textes flottants ("+1" ou "-1" qui apparaissent brièvement)
    textes_flottants = []  # Liste de {texte, x, y, couleur, duree}

    en_jeu = True

    # =========================================================================
    # BOUCLE DE JEU (tourne 60 fois par seconde)
    # =========================================================================
    while en_jeu:

        # --- 1. GESTION DES ÉVÉNEMENTS (clavier, fermeture fenêtre…) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # --- 2. LECTURE DES TOUCHES MAINTENUES ENFONCÉES ---
        touches = pygame.key.get_pressed()
        if touches[pygame.K_LEFT]  or touches[pygame.K_q]:
            poubelle.deplacer(-1)   # Aller à gauche
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            poubelle.deplacer(+1)   # Aller à droite

        # --- 3. LOGIQUE DU JEU ---

        # Calcul du niveau en fonction du score (tous les 10 points = +1 niveau)
        niveau       = 1 + max(0, score) // 10
        vitesse      = vitesse_base + (niveau - 1) * 0.8  # Vitesse augmente avec le niveau
        delai_actuel = max(40, delai_apparition - (niveau - 1) * 8)  # Délai diminue aussi

        # Faire apparaître un nouveau déchet toutes les X frames
        # 15% de chance que ce soit un objet NON recyclable (pénalité -3)
        compteur_apparition += 1
        if compteur_apparition >= delai_actuel:
            if random.random() < TAUX_NON_RECYCLABLE:
                dechets.append(DechetToxique(vitesse))  # Objet à éviter !
            else:
                dechets.append(Dechet(vitesse))         # Déchet recyclable normal
            compteur_apparition = 0                     # Remet le compteur à zéro

        # Mettre à jour chaque déchet
        rect_poubelle = poubelle.get_rect()  # On récupère le rectangle de la poubelle une seule fois

        for dechet in dechets[:]:  # On itère sur une copie pour pouvoir supprimer en cours de route
            dechet.mettre_a_jour()

            # Vérification de collision : le déchet touche-t-il la poubelle ?
            if dechet.get_rect().colliderect(rect_poubelle):
                if dechet.toxique:
                    # Objet non recyclable attrapé : -3 points !
                    score -= 3
                    for _ in range(20):
                        particules.append(Particule(dechet.x + Dechet.TAILLE // 2,
                                                    dechet.y + Dechet.TAILLE // 2,
                                                    ROUGE))
                    textes_flottants.append({"texte": "-3 ☢", "x": dechet.x, "y": dechet.y,
                                             "couleur": ROUGE, "duree": 60})
                else:
                    # Déchet recyclable attrapé : +1 point
                    score += 1
                    for _ in range(15):
                        particules.append(Particule(dechet.x + Dechet.TAILLE // 2,
                                                    dechet.y + Dechet.TAILLE // 2,
                                                    dechet.info["couleur"]))
                    textes_flottants.append({"texte": "+1", "x": dechet.x, "y": dechet.y,
                                             "couleur": VERT, "duree": 45})
                dechets.remove(dechet)  # Supprimer le déchet (attrapé)

            # Le déchet a-t-il raté (sorti par le bas) ?
            elif dechet.est_sorti():
                if not dechet.toxique:
                    # Seuls les déchets recyclables ratés font perdre 1 point
                    score -= 1
                    textes_flottants.append({"texte": "-1", "x": dechet.x, "y": HAUTEUR - 80,
                                             "couleur": ROUGE, "duree": 45})
                # Un objet toxique qui sort par le bas = rien (le joueur l'a évité !)
                dechets.remove(dechet)

        # Mettre à jour les particules
        for p in particules[:]:
            p.mettre_a_jour()
            if p.est_morte():
                particules.remove(p)

        # Mettre à jour les textes flottants
        for t in textes_flottants[:]:
            t["y"] -= 1       # Le texte remonte
            t["duree"] -= 1
            if t["duree"] <= 0:
                textes_flottants.remove(t)

        temps_restant -= 1
        if temps_restant <= 0:
            en_jeu = False

        # Condition de game over : score inférieur à 0 (objet toxique attrapé)
        if score < 0:
            en_jeu = False

        # --- 4. DESSIN ---
        dessiner_fond(ecran)

        # Dessiner les déchets
        for dechet in dechets:
            dechet.dessiner(ecran)

        # Dessiner les particules
        for p in particules:
            p.dessiner(ecran)

        # Dessiner la poubelle
        poubelle.dessiner(ecran)

        # Dessiner les textes flottants (+1 / -1)
        for t in textes_flottants:
            alpha = min(255, t["duree"] * 6)
            surf_txt = police.render(t["texte"], True, t["couleur"])
            ecran.blit(surf_txt, (t["x"], t["y"]))

        # Dessiner le HUD (score, niveau…)
        dessiner_hud(ecran, score, meilleur_score, niveau, temps_restant, police, police_petite)

        # Mettre à jour l'écran
        pygame.display.flip()

        # Limiter à 60 frames par seconde
        horloge.tick(FPS)

    return score  # Retourne le score final


# =============================================================================
# POINT D'ENTRÉE DU PROGRAMME
# =============================================================================

def main():
    """
    Fonction principale : gère les écrans d'accueil, de jeu et de game over.
    """
    # --- Chargement des polices ---
    police_titre  = pygame.font.SysFont("Arial", 52, bold=True)
    police        = pygame.font.SysFont("Arial", 28, bold=True)
    police_petite = pygame.font.SysFont("Arial", 20)

    meilleur_score = 0  # Mémorise le meilleur score de la session

    # --- Boucle principale du programme (accueil → jeu → game over → recommencer) ---
    continuer = True
    while continuer:

        # 1. Écran d'accueil
        if not ecran_accueil(ecran, police_titre, police, police_petite):
            break  # Le joueur a fermé la fenêtre

        # 2. Lancer la partie
        score = jouer(meilleur_score, police_titre, police, police_petite)

        # Mettre à jour le meilleur score
        if score > meilleur_score:
            meilleur_score = score

        # 3. Écran de game over
        if not ecran_game_over(ecran, score, meilleur_score, police_titre, police, police_petite):
            break  # Le joueur veut quitter

    # --- Fermeture propre de pygame ---
    pygame.quit()
    sys.exit()


# Ce bloc s'exécute uniquement si on lance directement ce fichier
# (pas si on l'importe dans un autre fichier Python)
if __name__ == "__main__":
    main()