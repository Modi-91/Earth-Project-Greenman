import pygame
import random
import sys

# ================================================================
# SETTINGS — constantes du jeu
# ================================================================

LARGEUR, HAUTEUR = 800, 600
FPS   = 60
TITRE = "Eco-Basket — Trie tes dechets !"

BLANC  = (255, 255, 255)
NOIR   = (0,   0,   0)
ROUGE  = (220, 60,  50)
VERT   = (40,  160, 60)
JAUNE  = (240, 200, 20)
MARRON = (160, 100, 50)
GRIS   = (100, 100, 100)
BLEU   = (135, 200, 245)

POUBELLES = [
    ("Recyclable",     JAUNE,  150),
    ("Organique",      MARRON, 350),
    ("Verre",          VERT,   550),
    ("Non-recyclable", GRIS,   750),
]
POUB_W = 80
POUB_H = 100
POUB_Y = 150

DECHETS = [
    ("Bouteille plastique", 0),
    ("Canette alu",         0),
    ("Journal",             0),
    ("Trognon de pomme",    1),
    ("Peau de banane",      1),
    ("Bouteille en verre",  2),
    ("Bocal en verre",      2),
    ("Ampoule grillée",     3),
    ("Sac plastique",       3),
]

OBJECTIF = 7
DEPART_X = LARGEUR // 2
DEPART_Y = 520

# ================================================================
# PHYSICS — classe Balle
# ================================================================

class Balle:

    def __init__(self):
        self.x      = DEPART_X
        self.y      = DEPART_Y
        self.vx     = 0
        self.vy     = 0
        self.en_vol = False

    def lancer(self, cible_x, cible_y):
        dx = cible_x - DEPART_X
        dy = cible_y - DEPART_Y
        duree   = 30
        self.x  = DEPART_X
        self.y  = DEPART_Y
        self.vx = dx / duree
        self.vy = dy / duree - 5
        self.en_vol = True

    def mise_a_jour(self):
        if self.en_vol:
            self.x  += self.vx
            self.vy += 0.5
            self.y  += self.vy

    def reset(self):
        self.x      = DEPART_X
        self.y      = DEPART_Y
        self.vx     = 0
        self.vy     = 0
        self.en_vol = False

# ================================================================
# BINS — fonctions de dessin
# ================================================================

def dessiner_fond(ecran):
    ecran.fill(BLEU)
    pygame.draw.rect(ecran, (180, 140, 80), (0, HAUTEUR - 80, LARGEUR, 80))
    pygame.draw.line(ecran, (140, 100, 50), (0, HAUTEUR - 80), (LARGEUR, HAUTEUR - 80), 3)


def dessiner_poubelles(ecran, font_petit):
    for nom, couleur, cx in POUBELLES:
        x = cx - POUB_W // 2
        y = POUB_Y
        pygame.draw.rect(ecran, couleur, (x, y, POUB_W, POUB_H), border_radius=8)
        pygame.draw.rect(ecran, NOIR,    (x, y, POUB_W, POUB_H), 2, border_radius=8)
        pygame.draw.rect(ecran, couleur, (x - 5, y - 12, POUB_W + 10, 14), border_radius=4)
        pygame.draw.rect(ecran, NOIR,    (x - 5, y - 12, POUB_W + 10, 14), 2, border_radius=4)
        txt = font_petit.render(nom, True, BLANC)
        r   = txt.get_rect(center=(cx, y + POUB_H + 16))
        pygame.draw.rect(ecran, couleur, r.inflate(10, 6), border_radius=5)
        ecran.blit(txt, r)


def dessiner_balle(ecran, font_petit, balle, dechet_index):
    nom, cat       = DECHETS[dechet_index]
    couleur_dechet = POUBELLES[cat][1]
    pygame.draw.circle(ecran, couleur_dechet, (int(balle.x), int(balle.y)), 18)
    pygame.draw.circle(ecran, NOIR,           (int(balle.x), int(balle.y)), 18, 2)
    initiale = font_petit.render(nom[0], True, BLANC)
    ecran.blit(initiale, initiale.get_rect(center=(int(balle.x), int(balle.y))))


def dessiner_ui(ecran, font_petit, font_moyen, font_grand,
                score, meilleur, dechet_index,
                message, message_couleur, message_timer,
                en_vol, partie_finie):

    pygame.draw.rect(ecran, NOIR, (0, 0, LARGEUR, 40))
    sc = font_petit.render(f"Score : {score}/{OBJECTIF}    Meilleur : {meilleur}", True, BLANC)
    ecran.blit(sc, (10, 10))

    nom, cat  = DECHETS[dechet_index]
    fond_bas  = pygame.Surface((400, 50), pygame.SRCALPHA)
    fond_bas.fill((0, 0, 0, 140))
    ecran.blit(fond_bas, (LARGEUR // 2 - 200, HAUTEUR - 60))
    nom_txt = font_moyen.render(nom, True, BLANC)
    ecran.blit(nom_txt, nom_txt.get_rect(center=(LARGEUR // 2, HAUTEUR - 44)))
    indice = font_petit.render(f"-> va dans : {POUBELLES[cat][0]}", True, JAUNE)
    ecran.blit(indice, indice.get_rect(center=(LARGEUR // 2, HAUTEUR - 22)))

    if message_timer > 0:
        msg = font_grand.render(message, True, message_couleur)
        ecran.blit(msg, msg.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))

    if not en_vol and not partie_finie:
        aide = font_petit.render("Clique sur une poubelle pour lancer !", True, BLANC)
        ecran.blit(aide, aide.get_rect(center=(LARGEUR // 2, HAUTEUR - 75)))


def dessiner_victoire(ecran, font_grand, font_moyen, font_petit, score, meilleur):
    fond = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
    fond.fill((0, 0, 0, 160))
    ecran.blit(fond, (0, 0))
    t1 = font_grand.render("BRAVO ! Tu as gagne !", True, JAUNE)
    t2 = font_moyen.render(f"Score : {score}  |  Meilleur : {meilleur}", True, BLANC)
    t3 = font_petit.render("Clique ou [R] pour rejouer", True, GRIS)
    ecran.blit(t1, t1.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 50)))
    ecran.blit(t2, t2.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 10)))
    ecran.blit(t3, t3.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 + 55)))

# ================================================================
# MAIN — boucle principale
# ================================================================

pygame.init()
ecran   = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption(TITRE)
horloge = pygame.time.Clock()

font_grand = pygame.font.SysFont("arial", 40, bold=True)
font_moyen = pygame.font.SysFont("arial", 24, bold=True)
font_petit = pygame.font.SysFont("arial", 18)

score           = 0
meilleur        = 0
message         = ""
message_couleur = BLANC
message_timer   = 0
partie_finie    = False
dechet_index    = random.randint(0, len(DECHETS) - 1)

balle = Balle()


def verifier_collision():
    global score, message, message_couleur, message_timer
    global dechet_index, partie_finie, meilleur

    nom, bonne_poub = DECHETS[dechet_index]
    touchee = -1

    for i, (pnom, pcouleur, cx) in enumerate(POUBELLES):
        px = cx - POUB_W // 2
        py = POUB_Y
        if px - 10 <= balle.x <= px + POUB_W + 10 and py - 10 <= balle.y <= py + POUB_H + 10:
            touchee = i
            break

    if touchee == bonne_poub:
        score += 1
        message = "Bravo ! +1"
        message_couleur = (50, 220, 80)
    elif touchee >= 0:
        score = max(0, score - 1)
        message = "Mauvaise poubelle ! -1"
        message_couleur = ROUGE
    else:
        score = max(0, score - 1)
        message = "Rate ! -1"
        message_couleur = ROUGE

    message_timer = 60
    balle.reset()

    if score >= OBJECTIF:
        meilleur = max(meilleur, score)
        partie_finie = True
    else:
        dechet_index = random.randint(0, len(DECHETS) - 1)


def reset():
    global score, partie_finie, dechet_index, message_timer
    score         = 0
    partie_finie  = False
    message_timer = 0
    dechet_index  = random.randint(0, len(DECHETS) - 1)
    balle.reset()


while True:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset()
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if partie_finie:
                reset()
            elif not balle.en_vol:
                mx, my = event.pos
                for nom, couleur, cx in POUBELLES:
                    px = cx - POUB_W // 2
                    py = POUB_Y
                    if px <= mx <= px + POUB_W and py - 20 <= my <= py + POUB_H + 30:
                        balle.lancer(cx, py + POUB_H // 2)
                        break

    balle.mise_a_jour()

    if balle.en_vol:
        if balle.y <= POUB_Y + POUB_H + 20:
            verifier_collision()
        elif balle.y > HAUTEUR or balle.x < 0 or balle.x > LARGEUR:
            verifier_collision()

    if message_timer > 0:
        message_timer -= 1

    dessiner_fond(ecran)
    dessiner_poubelles(ecran, font_petit)
    dessiner_balle(ecran, font_petit, balle, dechet_index)
    dessiner_ui(ecran, font_petit, font_moyen, font_grand,
                score, meilleur, dechet_index,
                message, message_couleur, message_timer,
                balle.en_vol, partie_finie)

    if partie_finie:
        dessiner_victoire(ecran, font_grand, font_moyen, font_petit, score, meilleur)

    pygame.display.flip()
    horloge.tick(FPS)