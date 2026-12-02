"""Logique des yeux et des expressions de Desk Bud."""
import math
import random
import time

LARGEUR = 128
HAUTEUR = 64

EXPRESSIONS = {
    "neutre":     (34, 36, 0,  0,  0,  0, 0),
    "joyeuse":    (34, 30, 0, 13, 22,  4, 0),
    "amoureuse":  (36, 34, 0,  0, 16,  3, 0),
    "clin_doeil": (34, 34, 0,  8, 20,  4, 0),
    "en_colere":  (34, 32, 0,  0, 16, -3, 0),
    "fatiguee":   (34, 34, 13, 0,  0,  0, 0),
    "surprise":   (36, 42, 0,  0, 10,  0, 3),
    "triste":     (34, 36, 5,  0, 14, -3, 0),
    "curieuse":   (34, 34, 0,  0,  0,  0, 0),
    "endormie":   (34, 36, 29, 0,  0,  0, 0),
}
ORDRE_EXPRESSIONS = tuple(EXPRESSIONS.keys())

_expression = "neutre"
_cible = list(EXPRESSIONS[_expression])
_valeurs = [float(v) for v in _cible]
_prochaine_humeur = time.ticks_add(time.ticks_ms(), 20000)
_prochaine_blink = time.ticks_add(time.ticks_ms(), 3000)
_blink = 1.0
_blink_seq = None
_blink_index = 0
_blink_temps = 0
_regard_x = 0.0
_regard_y = 0.0
_cible_x = 0.0
_cible_y = 0.0
_mouvement_debut = 0
_mouvement_duree = 1
_signature = None
_image = None


def definir_expression(nom):
    global _expression, _cible, _prochaine_humeur
    if nom not in EXPRESSIONS:
        return False
    _expression = nom
    _cible = list(EXPRESSIONS[nom])
    if nom == "amoureuse":
        _prochaine_humeur = time.ticks_add(time.ticks_ms(), 5000)
    elif nom in ("clin_doeil", "en_colere"):
        _prochaine_humeur = time.ticks_add(time.ticks_ms(), 3500)
    return True


def expression_suivante():
    i = ORDRE_EXPRESSIONS.index(_expression)
    definir_expression(ORDRE_EXPRESSIONS[(i + 1) % len(ORDRE_EXPRESSIONS)])


def _arrondir(valeur):
    return int(valeur + 0.5) if valeur >= 0 else -int(-valeur + 0.5)


def _rectangle(d, x, y, largeur, hauteur, couleur):
    x, y = int(x), int(y)
    largeur, hauteur = int(largeur), int(hauteur)
    if x < 0:
        largeur += x
        x = 0
    if y < 0:
        hauteur += y
        y = 0
    largeur = min(largeur, LARGEUR - x)
    hauteur = min(hauteur, HAUTEUR - y)
    if largeur > 0 and hauteur > 0:
        d.fill_rect(x, y, largeur, hauteur, couleur)


def _disque(d, cx, cy, rayon, couleur):
    for dy in range(-rayon, rayon + 1):
        dx = int(math.sqrt(max(0, rayon * rayon - dy * dy)))
        _rectangle(d, cx - dx, cy + dy, 2 * dx + 1, 1, couleur)


def _coeur(d, cx, cy, largeur, hauteur):
    demi_l = largeur // 2
    demi_h = hauteur // 2
    if demi_l <= 0 or demi_h <= 0:
        return
    for py in range(-demi_h, demi_h + 1):
        ny = -py / demi_h
        for px in range(-demi_l, demi_l + 1):
            nx = (px / demi_l) * 1.15
            ny_dec = ny + 0.15
            a = nx * nx + ny_dec * ny_dec - 1.0
            if (a * a * a - (nx * nx) * (ny_dec * ny_dec * ny_dec)) <= 0:
                _rectangle(d, cx + px, cy + py, 1, 1, 1)


def _oeil(d, centre_x, centre_y, largeur, hauteur, paupiere, cote="gauche"):
    if _expression == "amoureuse":
        _coeur(d, centre_x, centre_y, largeur, hauteur)
        return

    if _expression == "clin_doeil" and cote == "droite":
        demi = largeur // 2
        for dx in range(-demi, demi + 1):
            y = centre_y - _arrondir(4 * (1 - (dx * dx) / (demi * demi)))
            _rectangle(d, centre_x + dx, y, 1, 3, 1)
        return

    x = int(centre_x - largeur / 2)
    y = int(centre_y - hauteur / 2)
    rayon = min(8, largeur // 4, hauteur // 4)
    _rectangle(d, x + rayon, y, largeur - 2 * rayon, hauteur, 1)
    _rectangle(d, x, y + rayon, largeur, hauteur - 2 * rayon, 1)
    for ox, oy in ((rayon, rayon), (largeur - rayon - 1, rayon),
                   (rayon, hauteur - rayon - 1),
                   (largeur - rayon - 1, hauteur - rayon - 1)):
        _disque(d, x + ox, y + oy, rayon, 1)

    if paupiere > 0:
        _rectangle(d, x, y, largeur, min(hauteur, int(paupiere)), 0)

    if _expression == "en_colere":
        for i in range(largeur):
            ratio = (i / largeur) if cote == "gauche" else (1.0 - i / largeur)
            h_masque = _arrondir(ratio * (hauteur * 0.48))
            if h_masque > 0:
                _rectangle(d, x + i, y, 1, h_masque, 0)


def _bouche(d, cx, cy, largeur, courbure, ouverture):
    if ouverture >= 1:
        _disque(d, cx, cy, ouverture, 1)
    elif largeur >= 3:
        demi = largeur // 2
        for dx in range(-demi, demi + 1):
            y = cy + _arrondir(courbure * (1 - (dx * dx) / (demi * demi)))
            _rectangle(d, cx + dx, y, 1, 2, 1)


def _animer_regard(t):
    global _regard_x, _regard_y, _cible_x, _cible_y
    global _mouvement_debut, _mouvement_duree
    ecoule = time.ticks_diff(t, _mouvement_debut)

    if _mouvement_duree == 0:
        if ecoule >= 0:
            _cible_x = random.uniform(-1, 1)
            _cible_y = random.uniform(-0.5, 0.5)
            _mouvement_debut = t
            _mouvement_duree = random.randint(180, 450)
        return

    if ecoule >= _mouvement_duree:
        _regard_x, _regard_y = _cible_x, _cible_y
        _mouvement_debut = time.ticks_add(t, random.randint(1500, 5000))
        _mouvement_duree = 0
    else:
        p = max(0.0, ecoule / _mouvement_duree)
        p = (1 - math.cos(math.pi * p)) / 2
        _regard_x += (_cible_x - _regard_x) * p
        _regard_y += (_cible_y - _regard_y) * p


def _animer_clignement(t):
    global _blink, _blink_seq, _blink_index, _blink_temps, _prochaine_blink
    if _blink_seq is not None:
        if time.ticks_diff(t, _blink_temps) >= 18:
            _blink_temps = t
            _blink_index += 1
            if _blink_index >= len(_blink_seq):
                _blink_seq = None
                _blink = 1.0
                _prochaine_blink = time.ticks_add(t, random.randint(3000, 8000))
            else:
                _blink = _blink_seq[_blink_index]
    elif time.ticks_diff(t, _prochaine_blink) >= 0:
        _blink_seq = (0.7, 0.35, 0.08, 0.08, 0.4, 0.75, 1.0)
        _blink_index = 0
        _blink_temps = t
        _blink = _blink_seq[0]


def _preparer(t):
    global _signature, _image
    largeur, hauteur, haut, bas, bouche_l, courbe, ouverture = _valeurs

    if _expression == "amoureuse":
        phase = (t % 800) / 800.0
        pulsation = math.sin(phase * math.pi * 2) ** 4
        largeur += pulsation * 6
        hauteur += pulsation * 6

    largeur = _arrondir(largeur)
    bouche_l = _arrondir(bouche_l)
    ouverture = _arrondir(ouverture)
    dx = _arrondir(_regard_x * 7)
    dy = _arrondir(_regard_y * 3)
    if _expression == "endormie":
        dy += _arrondir(math.sin(t / 700) * 1.5)
    haut = haut * _blink
    hauteur_oeil = max(2, _arrondir(hauteur * _blink))
    centres_y = 29 + dy
    gauche = 64 - 30 + dx
    droite = 64 + 30 + dx
    sig = (largeur, hauteur_oeil, _arrondir(haut), _arrondir(bas * _blink),
           _expression, dx, dy, _arrondir(courbe), bouche_l, ouverture)
    if sig == _signature:
        return False
    _signature = sig
    _image = (gauche, droite, centres_y, largeur, hauteur_oeil, haut,
              bas, bouche_l, courbe, ouverture, dx, dy)
    return True


def dessiner(d):
    if _image is None:
        return
    (gauche, droite, centres_y, largeur, hauteur_oeil, haut,
     bas, bouche_l, courbe, ouverture, dx, dy) = _image
    d.fill(0)
    _oeil(d, gauche, centres_y, largeur, hauteur_oeil, haut, "gauche")
    _oeil(d, droite, centres_y, largeur, hauteur_oeil, haut, "droite")
    if bas > 0 and _expression != "clin_doeil":
        _disque(d, gauche, centres_y + hauteur_oeil // 2 + 13, 23, 0)
        _disque(d, droite, centres_y + hauteur_oeil // 2 + 13, 23, 0)
    elif bas > 0 and _expression == "clin_doeil":
        _disque(d, gauche, centres_y + hauteur_oeil // 2 + 13, 23, 0)
    _bouche(d, 64 + dx // 2, 57 + dy // 2, bouche_l, courbe, ouverture)


def mettre_a_jour(t=None):
    global _prochaine_humeur
    if t is None:
        t = time.ticks_ms()
    for i in range(len(_valeurs)):
        _valeurs[i] += (_cible[i] - _valeurs[i]) * 0.2
    _animer_regard(t)
    _animer_clignement(t)
    if _expression == "neutre" and time.ticks_diff(t, _prochaine_humeur) >= 0:
        nom = "joyeuse" if random.random() < 0.6 else "curieuse"
        definir_expression(nom)
        _prochaine_humeur = time.ticks_add(t, random.randint(1800, 3500))
    elif _expression != "neutre" and time.ticks_diff(t, _prochaine_humeur) >= 0:
        definir_expression("neutre")
        _prochaine_humeur = time.ticks_add(t, random.randint(15000, 45000))
    return _preparer(t)
