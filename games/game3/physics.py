
# --- Fenêtre ---
LARGEUR, HAUTEUR = 1024, 700
FPS = 60
TITRE = "Éco-Basket — Trie tes déchets !"

# --- Palette de couleurs ---
BLANC      = (255, 255, 255)
NOIR       = (30,  30,  30)
ROUGE      = (220, 60,  50)
BLEU_CIEL  = (135, 200, 245)
BLEU       = (70,  130, 200)
JAUNE      = (255, 215, 0)
JAUNE_BIN  = (240, 200, 20)
MARRON     = (160, 100, 50)
MARRON_F   = (100, 60,  30)
VERT_BIN   = (40,  160, 60)
NOIR_BIN   = (60,  60,  65)
GRIS       = (180, 180, 180)
GRIS_F     = (110, 110, 110)
ORANGE     = (255, 160, 40)
HERBE      = (80,  160, 50)
SOL        = (195, 180, 140)
BEIGE      = (230, 215, 180)
VERT_ARBRE = (50,  130, 50)
BOIS       = (140, 90,  40)

# --- Paramètres de jeu ---
OBJECTIF     = 10
POS_DEPART   = (LARGEUR // 2, 575)
VITESSE_ANIM = 0.017          # vitesse de parcours de l'arc (0→1)
POUBELLE_Y   = 155            # hauteur de la rangée de poubelles
POUBELLE_W   = 88
POUBELLE_H   = 105

# --- Catégories de poubelles : (nom, couleur, centre_x) ---
BINS = [
    ("Recyclable",     JAUNE_BIN, 135),
    ("Organique",      MARRON,    345),
    ("Verre",          VERT_BIN,  555),
    ("Non-recyclable", NOIR_BIN,  765),
]

# --- 10 déchets du quotidien : (nom affiché, index catégorie 0-3) ---
DECHETS = [
    ("Bouteille plastique", 0), ("Canette alu",        0),
    ("Journal",             0), ("Carton de lait",     0),
    ("Trognon de pomme",    1), ("Peau de banane",     1),
    ("Bouteille en verre",  2), ("Bocal en verre",     2),
    ("Ampoule grillée",     3), ("Sac plastique",      3),
]


class Trajectoire:
    def apercu(x0, y0, cx, cy, nb_pts=30):
        pts = []
        for i in range(nb_pts):
            t = i / (nb_pts - 1)
            x = x0 + (cx - x0) * t
            y = y0 + (cy - y0) * t - 4 * 200 * t * (1 - t)  # arc parabolique
            pts.append((int(x), int(y)))
        return pts

    def lancer(self, x0, y0, cible_x, cible_y):
        self.x0, self.y0 = x0, y0
        self.cible_x, self.cible_y = cible_x, cible_y
        self.t = 0.0
        self.terminee = False