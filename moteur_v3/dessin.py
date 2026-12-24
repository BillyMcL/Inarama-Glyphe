# -*- coding: utf-8 -*-
"""Le nouveau moteur de dessin : un glyphe au format « glyphe-essai-2 », en ÉCRITURE DÉCLARÉE (RT-09).

    python -B moteur_v3/dessin.py donnees_v3/exemples/blessure.json [sortie.svg]

Même technique de sortie que l'ancien moteur : un SVG en chaîne, avec ses styles, pour s'ouvrir sans outil.
Le moteur ne triche pas : quand une place ne se trouve pas, il le dit dans ses constats. Tout ce qu'il peint est aussi
enregistré (tracés, textes, papiers, dans l'ordre de peinture) : le contrôle du dessin (controle_dessin.py) mesure ce
dessin-là, et non le code.
Les tracés de base viennent de l'ancien moteur (traces.py) ; le reste est nouveau. Chaque règle tenue est citée en
commentaire ; l'état de chacune est dans Claude outputs/00_en_cours/refonte_moteur/regles_moteur.md.
"""
import json
import itertools
import math
import os
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables as T                       # noqa: E402
import traces as TR                      # noqa: E402
import alde_v3 as AL                     # noqa: E402
import geometrie as G                    # noqa: E402
import controle_dessin as CD             # noqa: E402
import bases as B                        # noqa: E402
from glyphe import nom_critere, est_complexe, est_medaillon, est_petite_pile, liste, exception_valide   # noqa: E402

ALW = 34                 # chasse d'une syllabe d'Alde (gen_glyphs.ALW)
H_HAUT, H_BAS = G.hauteur_ecriture()      # le signe le plus haut et le plus bas de l'écriture, marques comprises (RG-13)
H_ECR = H_BAS - H_HAUT                    # 89 unités de l'alphabet
MILIEU = (H_HAUT + H_BAS) / 2             # le milieu de l'écriture, au-dessus de la ligne de base
MARGE = 2.2              # entre un texte et le trait qui le borde : la demi-épaisseur du trait (0,7) et 1,5 de blanc (à 0,7, un signe semblait toucher)
EP_S, EP_T = 0.7, 0.45   # demi-épaisseurs des traits (.ink-s 1,4 ; .ink-t 0,9)
TROU = 1.6               # blanc laissé de chaque côté d'un texte dans un trait interrompu (RT-03 bis)

AK_ANNEAU = 0.2          # taille de l'Alde dans un anneau (gen_glyphs.AK)
AK_SAT = CD.SEUIL_AK     # dans un satellite (0,13 dans gen_glyphs : trop petit à l'œil sur la planche entière)
AK_ANGLE = CD.SEUIL_AK   # sur un arc d'angle : relevée au seuil de lisibilité (0,085 était illisible, captures 02, 13)
AK_TRAIT = CD.SEUIL_AK   # sur un trait d'orbite ou un côté de polygone
AK_LIEN = CD.SEUIL_AK    # dans un lien


def bande_de(ak):
    """Une bande prend la hauteur du signe le plus haut, marques comprises, et un blanc de chaque côté (RG-13)."""
    return H_ECR * ak + 2 * MARGE


BAND_A = bande_de(AK_ANNEAU)
BAND_S = bande_de(AK_SAT)
LARGEUR_LIEN = bande_de(AK_LIEN)
PART_BANDEAU = 0.82      # RA-09 : au-delà, un angle complet agrandi atteint presque le centre et couvre les formes qu'il qualifie
PART_BANDEAU_3 = 0.7     # le même, quand il qualifie trois formes ou plus
L_POINTE = 8.0           # RG-24 : la pointe d'un polygone se lit si ses deux côtés se voient sur 8 unités depuis le sommet
GAP_SOUS = 16            # couronne d'une pile secondaire (médaillon, petite pile, satellite complexe) : taille de référence
R0_MEDAILLON = 20        # Noyau réduit d'un médaillon (RS-09)
R_SYMBOLE = 10           # rayon d'un symbole (gen_glyphs)
CARDINAUX = (90, 270, 0, 180)   # nord, sud, est, ouest (RG-12)
DIAGONALES = (45, 135, 225, 315)
PROFONDEUR_ARC = 0.42    # un arc d'angle ne descend pas plus loin que 0,42 rayon dans sa forme (RA-05) : ses formes restent visibles
PROFONDEUR_ARC_SAT = 0.60    # RA-05 (22 décembre, 20 h 11) : dans un satellite, un arc peut occuper jusqu'à 60 % du rayon
SEUIL_AUTOUR = 2.5       # RA-06 : au-delà, l'annotation d'un satellite passe des angles au tour de son cercle (critère de Claude Code)
BLANC_ARCS = 2.0         # RG-13 : le blanc entre les mots de deux arcs d'angle voisins
RAYON_PETIT_SAT = 40.0   # RA-05 : un satellite est « petit » sous ce rayon intérieur : son mot s'y répète deux fois au plus, pas quatre
                         # (critère de Claude Code : les petits satellites font 13 à 28, les grands 76 et plus)

ORDRE = {c: i for i, c in enumerate(T.CRITERES)}      # l'ordre canonique de la charte G-13 (RS-01)


def adv(ak):
    return ALW * ak * 1.18


def ecart(a, b):
    return abs((a - b + 180) % 360 - 180)


def angle_de(dx, dy):
    """angle « math » (90 = nord) d'un vecteur SVG"""
    return math.degrees(math.atan2(-dy, dx)) % 360


# ======================================================================== l'écriture en Alde
def unites(mots):
    """Les syllabes d'une annotation, mot après mot (None = blanc entre deux mots)."""
    out = []
    for k, m in enumerate(mots):
        if k:
            out.append(None)
        out += AL.syllabes(m)
    return out


def largeur(u, ak):
    return AL.ligne(tuple(u))[0] * ak if u else 0.0


def _syll(s):
    return AL.dessin_syllabe(*s)


def _etendue(u):
    """(largeur, places, premier signe, dernier signe, débord à gauche, débord à droite), avant l'échelle."""
    w, p = AL.ligne(tuple(u))
    idx = [i for i, s in enumerate(u) if s is not None]
    return w, p, p[idx[0]], p[idx[-1]], G.boite_syllabe(*u[idx[0]])[0], G.boite_syllabe(*u[idx[-1]])[2]


def secteur_texte(cx, cy, rb, centre, u, ak):
    """La zone d'une annotation écrite le long d'un cercle (ligne de base rb, centrée sur l'angle « centre », le haut des
    lettres vers l'extérieur), mesurée sur les vrais signes."""
    w, _, p0, p1, x0, x1 = _etendue(u)
    r0, r1 = rb - H_BAS * ak, rb - H_HAUT * ak
    rr = max(r0, 1.0)
    return {"forme": "secteur", "cx": cx, "cy": cy, "r0": r0, "r1": r1,
            "a0": centre - math.degrees((p1 - w / 2) * ak / rb) - math.degrees(x1 * ak / rr),
            "a1": centre - math.degrees((p0 - w / 2) * ak / rb) - math.degrees(x0 * ak / rr)}


def ecrire_cercle(cx, cy, rb, centre, u, ak, **meta):
    """Une annotation le long d'un cercle : (svg, objet texte du dessin)."""
    w, places = AL.ligne(tuple(u))
    out, boites = [], []
    for s, p in zip(u, places):
        if s is None:
            continue
        phi = -centre + math.degrees((p - w / 2) * ak / rb)
        x, y = cx + rb * math.cos(math.radians(phi)), cy + rb * math.sin(math.radians(phi))
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({phi + 90:.2f}) scale({ak})" class="alde">{_syll(s)}</g>')
        boites.append(G.boite_monde(*G.boite_syllabe(*s), x, y, phi + 90, ak))
    it = {"t": "texte", "hull": secteur_texte(cx, cy, rb, centre, u, ak), "boites": boites, "ak": ak, "centre": centre % 360}
    it.update(meta)
    return "".join(out), it


def zone_ligne(x1, y1, x2, y2, u, ak, debut=None, dy=None):
    """(zone, t_lo, t_hi, s0) d'une annotation écrite sur un segment, centrée sur le trait (dy) ; t le long du segment."""
    dy = -MILIEU if dy is None else dy
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy, ux
    w, _, p0, p1, bx0, bx1 = _etendue(u)
    s0 = (L - w * ak) / 2 if debut is None else debut
    t_lo = s0 + (p0 + bx0) * ak
    t_hi = s0 + (p1 + bx1) * ak
    v_lo, v_hi = (dy + H_HAUT) * ak, (dy + H_BAS) * ak
    pts = [(x1 + ux * t + nx * v, y1 + uy * t + ny * v) for t, v in ((t_lo, v_lo), (t_hi, v_lo), (t_hi, v_hi), (t_lo, v_hi))]
    return {"forme": "poly", "pts": pts}, t_lo, t_hi, s0


def ecrire_ligne(x1, y1, x2, y2, u, ak, debut=None, dy=None, **meta):
    """Une annotation le long d'un segment, écrite de (x1, y1) vers (x2, y2) (RL-03), centrée sur lui (RT-03 bis)."""
    dy = -MILIEU if dy is None else dy
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    alpha = math.degrees(math.atan2(uy, ux))
    zone, t_lo, t_hi, s0 = zone_ligne(x1, y1, x2, y2, u, ak, debut, dy)
    out, boites = [], []
    for s, p in zip(u, AL.ligne(tuple(u))[1]):
        if s is None:
            continue
        x, y = x1 + ux * (s0 + p * ak), y1 + uy * (s0 + p * ak)
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({alpha:.2f}) scale({ak}) translate(0,{dy:.2f})" class="alde">{_syll(s)}</g>')
        boites.append(G.boite_monde(*G.boite_syllabe(*s), x, y, alpha, ak, dy))
    it = {"t": "texte", "hull": zone, "boites": boites, "ak": ak, "centre": None}
    it.update(meta)
    return "".join(out), it, (t_lo, t_hi)


# ======================================================================== tracés interrompus (RT-03 bis)
def fusion_trous(trous):
    out = []
    for a, b in trous:
        a0 = a % 360
        b0 = a0 + (b - a)
        if b0 > 360:
            out += [(a0, 360.0), (0.0, b0 - 360)]
        else:
            out.append((a0, b0))
    out.sort()
    res = []
    for a, b in out:
        if res and a <= res[-1][1]:
            res[-1] = (res[-1][0], max(res[-1][1], b))
        else:
            res.append((a, b))
    return res


def svg_arc(cx, cy, r, a1, a2, cls="ink-s"):
    """Arc de cercle de a1 à a2 (angles « math », a2 > a1)."""
    x1, y1 = G.pt_math(cx, cy, r, a1)
    x2, y2 = G.pt_math(cx, cy, r, a2)
    grand = 1 if (a2 - a1) > 180 else 0
    return f'<path d="M{x1:.2f},{y1:.2f} A{r:.2f},{r:.2f} 0 {grand} 0 {x2:.2f},{y2:.2f}" class="{cls}"/>'


def svg_cercle_troue(cx, cy, r, trous):
    if not trous:
        return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" class="ink-s"/>'
    tr = fusion_trous(trous)
    vis, s = [], 0.0
    for a, b in tr:
        if a > s:
            vis.append((s, a))
        s = max(s, b)
    if s < 360:
        vis.append((s, 360.0))
    if len(vis) > 1 and vis[0][0] == 0.0 and vis[-1][1] == 360.0:
        vis = [(vis[-1][0], vis[0][1] + 360)] + vis[1:-1]
    return "".join(svg_arc(cx, cy, r, a, b) for a, b in vis if b - a > 0.05)


def pieces_segment(x1, y1, x2, y2, trous):
    """Les morceaux visibles d'un segment interrompu (trous en longueur depuis (x1, y1))."""
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    tr = sorted((max(0.0, a), min(L, b)) for a, b in trous if b > 0 and a < L)
    res, s = [], 0.0
    for a, b in tr:
        if a > s:
            res.append((s, a))
        s = max(s, b)
    if s < L:
        res.append((s, L))
    return [(x1 + ux * a, y1 + uy * a, x1 + ux * b, y1 + uy * b) for a, b in res if b - a > 0.3]


# ======================================================================== une valeur, ses formes et ses annotations
@dataclass
class Valeur:
    formes: list              # formes tracées, dans l'ordre
    spec: list                # spécifications de tracé (traces.form)
    sorte: str
    complets: list            # mots d'angle complet (un par paire d'emplacements)
    arcs: list                # (indice de forme, mot) : un arc dans chaque angle de cette forme
    dessinable: bool = True
    note: str = ""
    exception: bool = False
    i_exception: int = -1     # l'indice de la forme qui fait exception (son arc « ajout » ou « fois », RA-17)


def lire_valeur(v, pol, angles):
    v = v if isinstance(v, dict) else {}
    s = v.get("sorte")
    formes, arcs, complets, dessinable, note = [], [], [], True, ""
    exception = False
    i_exc = -1
    if s == "degre":
        formes = [v.get("forme")]
    elif s == "nombre":
        formes = list(v.get("formes") or [])
        exc = exception_valide(v)
        if v.get("operation") == "produit" and not (exc and T.norm(exc["mot"]) == "FOIS"):
            complets.append("fois")                               # RA-11, NB-04 : le moteur pose « fois » de lui-même
        if exc:
            i = formes.index(exc["forme"])
            arcs.append((i, "ajout" if T.norm(exc["mot"]) == "AJOUT" else "fois"))   # RA-17
            exception = True
            i_exc = i
    elif s == "barrieres":
        formes = list(v["formes"]) if isinstance(v.get("formes"), list) else []
        if v.get("formes") == "vide":
            s = "vide"                                 # RT-04, RC-05 : une Cible vide s'écrit comme tout cercle vide, sans trait
    elif s == "silhouette":
        formes = [] if v.get("forme") == "plein" else [v.get("forme")]
    elif s == "bornes":
        bas, haut = valeur_formes(v.get("plancher")), valeur_formes(v.get("plafond"))
        formes = bas + haut
        arcs += [(i, "plancher") for i in range(len(bas))] + [(len(bas) + i, "plafond") for i in range(len(haut))]   # RA-19
    elif s == "attente":
        if isinstance(v.get("ancienne"), dict):
            val = lire_valeur(v["ancienne"], pol, angles)
            if val.sorte != "vide":                    # RT-01, RT-04 : vide aujourd'hui, elle se dessine vide (un trait seul dirait le plein)
                val.sorte = "attente"
            return val
        dessinable, note = False, "valeur en attente sans valeur d'aujourd'hui : aucune forme tracée (RC-30)"
    elif s == "au_lancement":
        dessinable, note = False, "valeur fixée au lancement : aucun signe choisi, rien n'est tracé (RF-09, C9)"
    formes = [f for f in formes if isinstance(f, int) and f in T.FORMES_PREMIERES]
    for a in liste(angles):
        if not isinstance(a, dict):
            continue
        if a.get("porte") == "cercle" or len(formes) != 1:
            complets.append(a.get("mot"))
        else:
            arcs.append((0, a.get("mot")))
    return Valeur(formes, TR.spec_de(formes, pol), s or "", complets, arcs, dessinable, note, exception, i_exc)


def valeur_formes(b):
    if not isinstance(b, dict):
        return []
    if b.get("sorte") == "degre":
        return [b.get("forme")]
    if b.get("sorte") == "nombre":
        return list(b.get("formes") or [])
    return []


def sommets(spec_item, r):
    """Les angles (90 = nord) des sommets d'une forme, et l'ouverture de l'angle intérieur à chacun."""
    kind, arg, rot = spec_item
    if kind == "line":
        return [(rot, 90, "trait"), (rot + 180, 90, "trait")]
    if kind == "cross":
        return [(rot + 90 * k, 90, "trait") for k in range(4)]
    if kind == "poly":
        return [(rot + 360 * k / arg, 180 * (arg - 2) / arg, "poly") for k in range(arg)]
    return []


def geo_arc(genre, ouverture, w):
    """Les secteurs d'un arc d'angle (décalages depuis la direction intérieure) et son rayon, pour un mot de largeur w.
    Polygone : un arc dans l'angle ; trait et croix : deux angles par bout, entre le trait et le cercle (RA-03, RA-04)."""
    if genre == "poly":
        demi = ouverture / 2 * 0.86
        secteurs, ouv = [(-demi, demi)], 2 * demi
    else:
        secteurs, ouv = [(8, 72), (-72, -8)], 64
    rho = max(7.0, w / math.radians(ouv) * 1.12, adv(AK_ANGLE) / math.radians(PAS_MAX) - H_BAS * AK_ANGLE + H_BAS * AK_ANGLE)
    return secteurs, rho


def rb_arc(rho, ak):
    """Ligne de base du mot d'un arc : le bas des signes au-dessus de l'arc, sans le toucher (capture 16)."""
    return rho + EP_T + 0.8 + H_BAS * ak


def profondeur_arc(rho, ak):
    return rb_arc(rho, ak) - H_HAUT * ak + 0.6


PAS_MAX = 24.0           # une syllabe ne tourne pas de plus de 24° autour de son centre : au-delà, le mot s'enroule et ne se lit plus
TOUR_MAX = 270.0         # une annotation ne fait pas plus des trois quarts du tour


def texte_tient(u, ak, rb):
    """Le mot se lit-il écrit en cercle sur la ligne de base rb ? (courbure et longueur, mesurées au pied des lettres)"""
    r_pied = rb - H_BAS * ak
    if r_pied <= 1:
        return False
    return math.degrees(adv(ak) / r_pied) <= PAS_MAX and math.degrees(largeur(u, ak) / r_pied) <= TOUR_MAX


def rho_complet(w):
    """Le rayon de l'arc intérieur d'un bandeau d'angle complet (RA-06) pour un mot de largeur w : le pied des lettres est
    assez loin du sommet pour que le mot ne s'enroule pas (24° par syllabe au plus) et tienne dans la bande."""
    pied = max(6.0, adv(AK_ANGLE) / math.radians(PAS_MAX), w / math.radians(140))
    return pied - MARGE


BANDE_ANGLE = bande_de(AK_ANGLE)      # épaisseur d'un bandeau d'angle complet : la bande d'une écriture de 0,15


def geo_bandeau(cx, cy, r, e, mot, sats=()):
    """RA-06 (décision du 22 décembre) : l'angle complet s'écrit en bandeau, une petite bande fermée posée sur le cercle au
    sommet P (angle e), le mot entre ses deux arcs ; la bande est fermée par le cercle à ses deux bouts ; les formes
    s'arrêtent à son bord extérieur. RA-09 : il ne grandit que s'il partage sa place (un satellite posé au même endroit).
    Rend un dict : sommet, rayons des deux arcs, ligne de base du mot, demi-ouverture de la bande, zone occupée."""
    ak = AK_ANGLE
    w = largeur(unites([mot]), ak)
    rho1 = rho_complet(w)
    px, py = G.pt_math(cx, cy, r, e)
    # RA-09 réécrite (22 décembre) : il ne grandit que si l'élément qui partage sa place recouvre sa bande à sa taille d'origine
    # (ou la rend illisible) ; un satellite ou un symbole posé au même endroit sans toucher sa bande ne le fait pas grandir
    rho1_0 = rho1
    demi0 = math.degrees(math.acos(min(1.0, (rho1_0 + BANDE_ANGLE) / (2 * r)))) if r > 0 else 0.0
    grandi = False
    for sx, sy, sr in sats:
        d = math.hypot(sx - px, sy - py)
        if d > sr + rho1_0 + BANDE_ANGLE + 1:
            continue
        couvre = False
        for k_r in range(7):
            rho_ = rho1_0 - EP_T + (BANDE_ANGLE + 2 * EP_T) * k_r / 6
            for k_a in range(31):
                x_, y_ = G.pt_math(px, py, rho_, e + 180 - demi0 + 2 * demi0 * k_a / 30)
                if math.hypot(x_ - cx, y_ - cy) <= r + 0.5 and math.hypot(x_ - sx, y_ - sy) < sr + 0.3:
                    couvre = True
                    break
            if couvre:
                break
        if couvre:                                       # il recouvre la bande : elle grandit et passe hors de lui
            rho1 = max(rho1, d + sr + 1.5)
            grandi = True
    rho2 = rho1 + BANDE_ANGLE
    rb = rho1 + MARGE + H_BAS * ak
    cosd = min(1.0, rho2 / (2 * r)) if r > 0 else 1.0
    demi = math.degrees(math.acos(cosd))                 # la bande va d'un point du cercle à l'autre
    zone = {"forme": "secteur", "cx": px, "cy": py, "r0": 0.0, "r1": rho2 + EP_T + 0.5, "a0": e + 180 - demi - 2, "a1": e + 180 + demi + 2}
    # le mot tient-il dans la bande, sans toucher le cercle à ses bouts ?
    pied = rb - H_BAS * ak
    w_deg = math.degrees(w / max(pied, 1.0))
    demi_haut = math.degrees(math.acos(min(1.0, (rho2 - MARGE) / (2 * r)))) if r > 0 else 0.0
    tient = w_deg / 2 + 4.0 <= demi_haut
    return {"e": e, "p": (px, py), "rho1": rho1, "rho2": rho2, "rb": rb, "demi": demi, "zone": zone, "tient": tient, "mot": mot, "r": r,
            "grandi": grandi}


# ======================================================================== obstacles
def obstacle_points(it, pas=1.2):
    """Un objet du dessin (ou une forme de structure) en points (x, y, rayon) pour le placement des annotations."""
    return G.echantillons(it, pas)


def zone_touche(zone, obst, marge):
    """La zone touche-t-elle un obstacle (points avec rayon) à la marge près ?"""
    x0, y0, x1, y1 = G.boite_zone(zone)
    for x, y, rad in obst:
        if x + rad + marge < x0 or x - rad - marge > x1 or y + rad + marge < y0 or y - rad - marge > y1:
            continue
        if G.dist_zone(zone, x, y) < rad + marge:
            return True
    return False


# ======================================================================== le moteur
@dataclass
class Disque:
    """Tout ce qui occupe une place ronde : satellite, cercle d'orbite, pile secondaire, sous-glyphe."""
    id: object
    x: float
    y: float
    r: float
    quoi: str
    dans: tuple = ()          # ids des objets qui le portent ou le contiennent
    piece: float = 0.0        # une étiquette : jusqu'où va la pièce de papier sous son mot (RT-03 bis)


@dataclass
class Disposition:
    """Ce qui se pose autour d'un cercle, sur une base (RG-21 à RG-23)."""
    base: int
    occupants: dict           # emplacement → genres des éléments qui y sont (satellite, symbole, trait, lien, angle complet, annotation)
    bandeaux: list            # les angles complets en bandeau (geo_bandeau), deux par mot
    copies: list              # les angles des copies de l'annotation
    couche: int               # la couche de la base qui porte les copies (0, 1) ; -1 sans copie
    arcs: list                # les arcs de forme et leur raison de céder la place
    manque_complets: int
    raison: str
    hors_base: list           # éléments fixes qui ne tombent sur aucun emplacement (signalés)
    rb: float = 0.0
    elements: list = None     # « angle genre » de chaque emplacement occupé, pour la planche


def sous_groupes(grp, couche):
    """Les groupes de copies qu'on peut tirer des emplacements libres grp d'une couche, du plus grand au plus petit, tous
    symétriques par rapport à l'axe vertical (RG-23) : le groupe entier, les polygones réguliers qu'il contient, la paire
    nord-sud, la paire est-ouest, une copie seule sur l'axe (nord, puis sud)."""
    out = []
    if grp:
        out.append(list(grp))
    n = len(couche)
    for k in range(n - 1, 1, -1):
        if n % k:
            continue
        pas = n // k
        for off in range(pas):
            s = [couche[(off + j * pas) % n] for j in range(k)]
            if all(B.sur(a, grp) for a in s) and len(B.symetrique(s)) == len(s):
                out.append(s)
    for s in ([90.0, 270.0], [0.0, 180.0], [90.0], [270.0]):
        if all(B.sur(a, grp) for a in s):
            out.append(s)
    vus, res = set(), []
    for s in sorted(out, key=lambda s: -len(s)):
        cle = tuple(sorted(round(a, 2) for a in s))
        if cle not in vus:
            vus.add(cle)
            res.append(s)
    return res


def choisir_copies(b, occ, libre, sans_chevauchement, etendues=(), w=0.0, blanc=3.0, un_par_espace=False, plafond=None):
    """RG-27 (Baptiste, 22 décembre) : les copies d'une annotation se centrent dans les espaces libres entre les éléments déjà
    posés, une par espace, et chaque copie a son miroir ; RG-21 : sur les emplacements de la base b (la base se choisit en
    comptant les copies avec les éléments : deux copies et un satellite font une base 3, également répartie).
    - rien autour du cercle : la première couche de la base (les quatre points cardinaux pour la base 4), ou le plus grand
      groupe symétrique qui en tient ;
    - sinon, chaque espace libre (entre les bords de deux éléments voisins, etendues : (angle, demi-largeur en degrés)) reçoit
      une copie centrée ; un très grand espace (un élément seul) en reçoit deux, réparties également avec lui ; un espace
      plus petit qu'un demi-quart de tour (45° entre les deux éléments) n'en reçoit pas ; la copie prend l'emplacement libre
      le plus proche du centre de son espace (w : la largeur du texte en degrés, blanc : le blanc minimal entre deux copies).
    Rend (copies, couche, écart) ; la couche est celle de la majorité des copies (0 ou 1), -1 sans copie ; l'écart est le plus
    grand écart (en degrés) entre une copie et le centre de son espace."""
    E = B.emplacements(b)
    L1 = B.couches(b)[0]
    # un emplacement compte comme pris si lui ou son miroir l'est : les copies restent symétriques même quand un élément ne
    # l'est pas (le trait qui arrive à un cercle d'orbite par l'est, par exemple)
    occ = {e: occ[e] or occ[B.accrocher(B.miroir(e), b)[0]] for e in E}
    pris = sorted(e for e in E if occ[e])
    if not pris:
        # RG-27 : « une copie qui pourrait avoir un miroir et ne l'a pas est une faute » : rien autour du cercle, il en faut deux
        choisir_copies.voulues = 2
        for ic, L in enumerate(B.couches(b)):
            for sg in sous_groupes(B.symetrique(L), L):
                if plafond and len(sg) > plafond:
                    continue                        # RA-05 : dans un petit satellite, le mot se répète deux fois, pas quatre
                if all(libre(e) for e in sg) and sans_chevauchement(sg):
                    return sg, ic, 0.0
        return [], -1, 0.0
    # les éléments et leur étendue, rendus symétriques
    elems = {}
    for a, h in list(etendues) + [(e, 1.0) for e in pris]:
        for x in (B.norm(a), B.miroir(a)):
            k_ = round(x, 2)
            elems[k_] = max(elems.get(k_, 0.0), h)
    A = sorted(elems)
    espaces = []
    for i in range(len(A)):
        a0, a1 = A[i], A[(i + 1) % len(A)]
        G_ = (a1 - a0) % 360 or 360.0
        g0, g1 = elems[a0], elems[a1]
        libre_ = G_ - g0 - g1
        if libre_ > 0.5:
            espaces.append((a0, G_, a0 + g0, libre_))
    grands = [x for x in espaces if x[1] >= 45 - 1e-6]
    if not grands and espaces:
        gmax = max(x[1] for x in espaces)
        grands = [x for x in espaces if x[1] >= gmax - 1e-6]
    voulues, ecarts = [], {}
    choisir_copies.voulues = 0
    choisir_copies.toutes = 0
    for a0, G_, debut, libre_ in grands:
        k = 1 if un_par_espace else max(1, int(round(G_ / 120.0)) - 1)
        choisir_copies.toutes += k
        if k >= 2:              # un très grand espace (un élément seul) : ses deux copies font la base 3 avec lui (RG-27)
            choisir_copies.voulues += k
        while k > 1 and k * w + (k + 1) * blanc > libre_:
            k -= 1
        vide = max(0.0, (libre_ - k * w) / (k + 1))
        for j in range(1, k + 1):
            if k >= 2:
                # un élément seul et k copies : également réparties avec lui (deux copies et un satellite font une base 3)
                cible = B.norm(a0 + G_ * j / (k + 1))
            else:
                cible = B.norm(debut + vide * j + w * (j - 0.5)) if k * w <= libre_ else B.norm(debut + libre_ / 2)
            # elle reste dans sa part de l'espace, autour de sa place idéale (un quart de tour au plus, ou la moitié de sa part)
            portee = max(15.0, min(45.0, G_ / (2 * (k + 1))))
            dans = [e for e in E if not occ[e] and 0.5 < (e - a0) % 360 < G_ - 0.5 and ecart(e, cible) <= portee]
            # la plus proche du centre de son espace ; à égalité, sur la première couche, puis la plus loin de l'axe vertical
            for e in sorted(dans, key=lambda x: (round(ecart(x, cible), 3), not B.sur(x, L1), -round(abs(math.cos(math.radians(x))), 6))):
                if B.sur(e, voulues):
                    break                                   # déjà prise pour un autre centre
                me = B.accrocher(B.miroir(e), b)[0]
                if libre(e) and libre(me):                  # elle se lit, et son miroir aussi : on les prend ensemble
                    voulues.append(e)
                    ecarts[round(e, 2)] = ecart(e, cible)
                    if not B.sur(me, voulues):
                        voulues.append(me)
                        ecarts[round(me, 2)] = ecart(e, cible)
                    break
    copies = B.symetrique(voulues)
    copies = [e for e in copies if libre(e) and libre(B.miroir(e))]
    copies = B.symetrique(copies)
    # deux copies trop proches : on retire la plus éloignée du nord avec son miroir
    while copies and not sans_chevauchement(copies):
        retire = None
        for i in range(len(copies)):
            for j in range(i + 1, len(copies)):
                if not sans_chevauchement([copies[i], copies[j]]):
                    retire = copies[j] if ecart(copies[j], 90) >= ecart(copies[i], 90) else copies[i]
                    break
            if retire is not None:
                break
        copies = [e for e in copies if not (B.sur(e, [retire]) or B.sur(e, [B.miroir(retire)]))]
    if not copies:
        # dernier recours : une copie seule sur l'axe vertical, au nord puis au sud (RG-12 : le texte long ne se répète pas)
        for e in (90.0, 270.0):
            if B.sur(e, E) and not occ[B.accrocher(e, b)[0]] and libre(B.accrocher(e, b)[0]):
                return [B.accrocher(e, b)[0]], (0 if B.sur(e, L1) else 1), 0.0
        return [], -1, 0.0
    if plafond and len(copies) > plafond:
        # RA-05 : dans un petit satellite, deux copies, pas quatre : une paire en miroir, du côté du nord si elle est en diagonale
        paires = [sorted({round(e, 2), round(B.norm(B.miroir(e)), 2)}) for e in copies]
        axe = [e for e in copies if ecart(e, B.miroir(e)) < 0.5]                  # nord et sud : chacune est son propre miroir
        doubles = [[e for e in copies if B.sur(e, p)] for p in paires if len(p) == 2]
        if len(axe) == 2:
            copies = axe
        elif doubles:
            copies = min(doubles, key=lambda p: (not B.sur(p[0], (0.0, 180.0)), ecart(p[0], 90)))
    sur_l1 = sum(1 for e in copies if B.sur(e, L1))
    return copies, (0 if sur_l1 * 2 >= len(copies) else 1), max([ecarts.get(round(e, 2), 0.0) for e in copies] + [0.0])


ECARTS = [0.0, 12.0, 24.0, 48.0, 96.0]                       # RG-29 : de combien un polygone d'orbite s'écarte pour en laisser passer un autre
ECARTS_LOIN = [0.0, 24.0, 48.0, 72.0, 96.0] + [48.0 * e_ for e_ in range(3, 26)]


class Moteur:
    def __init__(self, g, extra=None, traits_connus=None, angles_connus=None):
        self.g = g
        self.angles_connus = dict(angles_connus or {})   # id → angles des satellites peints au tour d'avant (RG-11 bis : l'arrivée d'un trait les déplace)
        self.angles_vus = {}
        self.extra = dict(extra or {})     # id → rayon ajouté (un tour précédent n'a pas trouvé de place)
        self.traits_connus = dict(traits_connus or {})   # id → (angle, demi-largeur, genre) des traits et liens vus au tour d'avant (RG-22)
        self.traits_vus = {}               # le même relevé, fait à ce tour-ci, à la peinture
        self.dispositions = []             # (id, place, disposition, traits) : la base de chaque cercle, pour la planche
        self.bandeaux_etiquette = []       # RG-25 : (id, pourquoi) des étiquettes passées en bandeau
        self.bandeaux_voulus = set()       # étiquettes de satellites qui feraient trop grandir l'anneau suivant
        self.demandes = set()              # ids des cercles qui doivent grandir
        self.etiquettes = set()            # parmi eux, les étiquettes (RG-25 : en dernier recours, elles passent en bandeau)
        self.places_orbites = {}           # pile → les angles de ses orbites (le tour suivant oublie les traits d'une place quittée)
        self.poses_vues = {}               # (« poses », id, angle) → angles réels de ses satellites, quand ils gênaient une autre orbite
        self.sg_besoin = {}                # (« sg », id) → distance qu'il faut au sous-glyphe (ses orbites passaient sur la pile)
        self._cache_eval = {}
        self._cache_copies = {}
        self._cache_motif = {}
        self.constats = []            # (règle, message)
        self.ancres = {}              # id → dict(x, y, r, genre, pile, niveau, porteur)
        self.disques = []             # pour les chevauchements
        self.couches = []             # morceaux de SVG, dans l'ordre de peinture
        self.geo = []                 # ce qui est peint, dans l'ordre (contrôle du dessin)
        self.n = 0
        self.structures = []          # traits d'orbite et liens, connus avant la peinture : obstacles des annotations
        self.raccords = {}            # id d'un satellite → bouts de liens qui le touchent (rejoints après son liseré)
        self.boite = [0, 0, 0, 0]
        self.mots_ecrits = []
        self.autour = {}                            # RA-06 : les annotations d'angle passées autour de leur cercle

    def dire(self, regle, message):
        if (regle, message) not in self.constats:
            self.constats.append((regle, message))

    def emit(self, svg, *items):
        self.couches.append(svg)
        for it in items:
            if it:
                self.n += 1
                it["ordre"] = self.n
                self.geo.append(it)

    def etendre(self, x, y, r=0):
        b = self.boite
        b[0], b[1], b[2], b[3] = min(b[0], x - r), min(b[1], y - r), max(b[2], x + r), max(b[3], y + r)

    def obstacles_structures(self, sauf=()):
        out = []
        for s in self.structures:
            if s.get("cle") in sauf:
                continue
            out += s["_pts"]
        return out

    def ajouter_structure(self, s):
        pts = obstacle_points(s if s.get("t") else dict(s, t="papier" if s["forme"] == "poly" else "trait"), 0.7)
        s["_pts"] = [(x, y, max(r, EP_S)) for x, y, r in pts]          # le bord d'un lien est un trait
        self.structures.append(s)

    # -------------------------------------------------------------- point d'entrée
    def dessiner(self):
        g = self.g
        v = T.verbe((g.get("noyau") or {}).get("verbe", ""))
        pile = Pile(self, g.get("etages"), v, TR.R0, "glyphe", principal=True, sous_glyphes=liste(g.get("sous_glyphes")))
        self.pile = pile
        self.cercles = {}
        pile.recenser(self.cercles)
        self.liens_glyphe = [l for l in liste(g.get("liens")) if isinstance(l, dict)]
        for sg in liste(g.get("sous_glyphes")):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                self.liens_glyphe += [l for l in liste(sg["glyphe"].get("liens")) if isinstance(l, dict)]
        # les paires liées (RG-07) et la place des mots d'un lien « égaux » (RL-07)
        for l in self.liens_glyphe:
            a, b = self.cercles.get(l.get("de")), self.cercles.get(l.get("vers"))
            if isinstance(a, Cercle) and isinstance(b, Cercle) and a.porteur is not None and a.porteur is b.porteur:
                a.porteur.paires_liees.append((a.id, b.id))
                if l.get("egaux") is True:
                    w = 2 * largeur(unites([l.get("mot", "")]), AK_LIEN) + 6 + 2 * DEBUT_EGAUX
                    a.porteur.liens_egaux.append((a.id, b.id, w, 0.0))
                # RL-04 (23 décembre) : un bras d'un 1 ou d'un 2 du cercle porteur, dans l'axe de ce lien (les deux satellites sont à
                # l'ouest et à l'est, RG-07), serait caché tout du long : il passe au-dessus, et le mot garde sa place à côté de lui.
                # Une croix que le lien ne fait que couper (en diagonale) se lit encore : rien ne change (l'utilisateur, 23 décembre)
                bras = angles_bras(a.porteur.val.spec)
                dans_l_axe = any(min(ecart(x, 0), ecart(x, 180)) < 3 for x in bras)
                coupe = [x for x in bras if min(ecart(x, 0), ecart(x, 180)) >= 3]
                l["_large"] = dans_l_axe and l.get("egaux") is not True
                if l.get("egaux") is not True:
                    a.porteur.mots_caches.append(largeur(unites([l.get("mot", "")]), AK_LIEN) + 2 * MARGE_MOT)
                if l["_large"]:
                    w, moitie = largeur(unites([l.get("mot", "")]), AK_LIEN) + 2 * MARGE_MOT, 0.0
                    if coupe:                      # la forme partage le lien en deux : une copie du mot de chaque côté (RG-27)
                        t_ = min(abs(math.tan(math.radians(x))) for x in coupe)
                        demi = LARGEUR_LIEN / max(t_, 0.2) + EP_S + MARGE
                        w, moitie = 2 * (w + demi), w + demi
                    a.porteur.liens_egaux.append((a.id, b.id, w, moitie))
        pile.mesurer()
        pile.placer(0.0, 0.0)
        self.preparer_liens(pile)
        pile.peindre()
        self.verifier_chevauchements()
        self.homographes()
        for ind in liste(g.get("indications")):
            if isinstance(ind, dict):
                self.dire("format 2.10", f"indication « {ind.get('id')} » : {ind.get('place')} — écrite, mais le moteur ne s'en est pas servi : les places ont été trouvées par les règles")
        x0, y0, x1, y1 = self.boite
        m = 12
        corps = "".join(self.couches)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - m:.1f} {y0 - m:.1f} {x1 - x0 + 2 * m:.1f} {y1 - y0 + 2 * m:.1f}" '
                f'role="img"><style>{TR.CSS}</style><rect x="{x0 - m:.1f}" y="{y0 - m:.1f}" width="{x1 - x0 + 2 * m:.1f}" '
                f'height="{y1 - y0 + 2 * m:.1f}" class="paper-f"/>{corps}</svg>')

    # -------------------------------------------------------------- les liens (8.1)
    def bord(self, a, vers):
        """Le point où un lien touche l'objet a (son cercle visible), en direction du point vers (RL-04)."""
        if a.get("genre") in ("anneau", "ancrage"):
            ang = angle_de(vers[0] - a["cx"], vers[1] - a["cy"])
            px, py = TR.pt(a["r"], ang)
            return a["cx"] + px, a["cy"] + py
        x, y = a["x"], a["y"]
        d = math.hypot(vers[0] - x, vers[1] - y) or 1
        return x + (vers[0] - x) / d * a["r"], y + (vers[1] - y) / d * a["r"]

    def preparer_liens(self, pile):
        """Les liens se calculent après le placement et avant la peinture : les annotations et les arcs les évitent.
        RL-04 : deux cercles liés sont au même étage, celui du bout le plus intérieur ; le lien est à cet étage, peint
        après le cercle et avant ses satellites (un satellite est posé sur son cercle, donc sur le lien)."""
        self.liens_prets = []
        for k, l in enumerate(self.liens_glyphe):
            a, b = self.ancres.get(l.get("de")), self.ancres.get(l.get("vers"))
            if not a or not b:
                self.dire("RL-04", f"lien {l.get('de')} → {l.get('vers')} : un bout n'est pas dessiné, le lien ne l'est pas non plus")
                continue
            self.preparer_bande(a, b, l.get("mot", ""), l.get("egaux") is True, f"lien{k}", l.get("de"), l.get("vers"), large=l.get("_large", False))
            if (l.get("mot") in ("choix", "hasard")) and b.get("genre") == "ancrage" and a.get("orbite_obj") is not None:
                a["orbite_obj"].sans_trait = True              # RS-04 : le lien remplace le trait simple
        for p in pile.toutes_les_piles():
            for sg, sp in p.sous_glyphes:
                if isinstance(sg.get("lien"), dict):
                    a, b = self.ancres.get(sg["lien"].get("de")), self.ancres.get(sg.get("id"))
                    if not a or not b:
                        self.dire("RS-12", f"sous-glyphe « {sg.get('id')} » : son lien n'a pas de point de départ dessiné")
                        continue
                    self.preparer_bande(a, b, sg["lien"].get("mot", ""), False, f"sg-{sg.get('id')}", sg["lien"].get("de"), sg.get("id"))
        # les traits d'orbite et les côtés des polygones, connus eux aussi avant la peinture
        for p in pile.toutes_les_piles():
            for o in p.orbites:
                p.preparer_traits(o)

    def preparer_bande(self, a, b, mot, egaux, cle, de, vers, large=False, prop=None, attacher=True):
        """large (RL-04, 23 décembre) : un 1 ou un 2 passe au-dessus du lien, dans son axe, sur toute sa longueur : la bande prend
        deux fois sa largeur, et le mot s'écrit de part et d'autre de la forme (RG-27 : une copie par espace ; critère de Claude).
        attacher=False : un trait d'orbite qui prend le tracé d'un lien ; il est rendu à son orbite, qui le peint à son étage."""
        demi_l = LARGEUR_LIEN * (1.0 if large else 0.5)
        cb = (b["x"], b["y"]) if b.get("genre") not in ("anneau", "ancrage") else (b["cx"], b["cy"])
        ca = (a["x"], a["y"]) if a.get("genre") not in ("anneau", "ancrage") else (a["cx"], a["cy"])
        if a.get("genre") in ("anneau", "ancrage") and b.get("genre") in ("anneau", "ancrage"):
            self.dire("RL-06", f"lien {de} → {vers} : entre deux anneaux, il n'a pas de direction ; il n'est pas dessiné")
            return
        p = self.bord(a, cb)
        q = self.bord(b, ca if a.get("genre") not in ("anneau", "ancrage") else p)
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nx, ny = -(q[1] - p[1]) / L * demi_l, (q[0] - p[0]) / L * demi_l
        pp_, qq_ = p, q
        if large:                      # ses coins entrent sous les deux satellites, peints après lui
            ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            fp, fq = [o_["r"] - math.sqrt(max(0.0, o_["r"] ** 2 - demi_l ** 2)) + 1.0 for o_ in (a, b)]
            pp_, qq_ = (p[0] - ux * fp, p[1] - uy * fp), (q[0] + ux * fq, q[1] + uy * fq)
        pts = [(pp_[0] + nx, pp_[1] + ny), (qq_[0] + nx, qq_[1] + ny), (qq_[0] - nx, qq_[1] - ny), (pp_[0] - nx, pp_[1] - ny)]
        prop = set(prop or ()) | {de, vers}
        for pl in self.pile.toutes_les_piles():
            if pl.id in (de, vers):
                prop |= proprietaires(pl)
        # RG-28 : la partie du lien qui se voit hors des piles qu'il traverse (il part d'un anneau, il passe sur les anneaux
        # extérieurs) : son mot s'y écrit
        info = {"bouts_visibles": ((a, p, 1), (b, q, -1)), "cle": cle, "forme": "poly", "pts": pts, "p": p, "q": q, "mot": mot, "egaux": egaux, "de": de, "vers": vers, "proprietaires": prop, "large": large, "demi": demi_l,
                "n": (nx, ny),
                "bout_de": (a.get("cx", a["x"]) if a.get("genre") in ("anneau", "ancrage") else a["x"],
                            a.get("cy", a["y"]) if a.get("genre") in ("anneau", "ancrage") else a["y"], a["r"], f"« {de} »"),
                "bout_vers": (b.get("cx", b["x"]) if b.get("genre") in ("anneau", "ancrage") else b["x"],
                              b.get("cy", b["y"]) if b.get("genre") in ("anneau", "ancrage") else b["y"], b["r"], f"« {vers} »")}
        self.ajouter_structure(info)
        if not attacher:
            return info
        self.mots_ecrits.append(mot)
        for bout, pt_ in ((a, p), (b, q)):
            if bout.get("genre") == "satellite" and not large:
                self.raccords.setdefault(bout.get("id_obj"), []).append((pt_, (nx, ny), (b if bout is a else a)))
        # l'étage du lien : celui du bout le plus intérieur (RL-04)
        if a.get("porteur_obj") is not None and a.get("porteur_obj") is b.get("porteur_obj"):
            info["porteur"] = a["porteur_obj"].id
            a["porteur_obj"].liens_internes.append(info)          # deux satellites d'un même cercle (RL-05)
            return
        cands = []
        for bout in (a, b):
            if bout.get("pile") is not None:
                cands.append((bout["pile"].profondeur, bout.get("niveau", 0), bout))
        cands.sort(key=lambda t: (t[0], t[1]))
        bout = cands[0][2]
        bout["pile"].au_niveau(bout.get("niveau", 0), ("lien", info))

    def tracer_dessus(self, info):
        """RL-04 (23 décembre) : un 1 ou un 2 qu'un lien ou un trait d'orbite en bande rendrait illisible (il suit un de ses bras et le
        recouvre) passe au-dessus de la bande, et la bande passe sous tout le tracé du cercle qui le porte. Une forme que la bande ne
        fait que couper se lit encore : elle reste dessous (l'utilisateur, 23 décembre). Rend les morceaux à repeindre, pris dans
        ce qui se voyait juste avant : [(genre, géométrie, l'objet d'origine)]. En tête, la paroi double du cercle qui porte la forme
        (genre « paroi ») : là où deux tracés se croisent, seul celui du dessus se voit, donc les deux traits de la bande s'arrêtent
        à ses deux cercles (l'utilisateur, 23 décembre)."""
        (px_, py_), (qx_, qy_) = info["p"], info["q"]
        L_axe = math.hypot(qx_ - px_, qy_ - py_) or 1
        pts = info["pts"]
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        papiers = [it for it in self.geo if it["t"] == "papier" and it.get("quoi") not in ("lien", "trait d'orbite")]

        def morceaux(it):
            """les parties du tracé it qui sont sous la bande et que rien d'autre ne cache, en paramètre 0..1"""
            if it["forme"] == "seg":
                L_ = math.hypot(it["x2"] - it["x1"], it["y2"] - it["y1"])
                n = max(2, int(L_ / 0.4))

                def point(t):
                    return it["x1"] + (it["x2"] - it["x1"]) * t, it["y1"] + (it["y2"] - it["y1"]) * t
            else:
                n = max(90, int(2 * math.pi * it["r"] / 0.4))

                def point(t):
                    return G.pt_math(it["cx"], it["cy"], it["r"], 360 * t)
            run, runs = None, []
            for j in range(n + 1):
                x, y = point(j / n)
                ok = (x0 <= x <= x1 and y0 <= y <= y1 and G.dans_poly(x, y, pts)
                      and not (it["forme"] == "cercle" and G.dans_trous(360 * j / n, it.get("trous") or ()))
                      and not any(p_["ordre"] > it["ordre"] and G.couvre(p_, x, y) for p_ in papiers))
                if ok:
                    run = [j / n, j / n] if run is None else [run[0], j / n]
                elif run is not None:
                    runs.append(run)
                    run = None
            if run is not None:
                runs.append(run)
            return [r for r in runs if r[1] > r[0]]
        concernes = {}
        for it in self.geo:
            if it["t"] == "trait" and it.get("quoi") == "forme" and it.get("simple"):
                L_ = math.hypot(it["x2"] - it["x1"], it["y2"] - it["y1"]) or 1
                if abs((it["x2"] - it["x1"]) * (qy_ - py_) - (it["y2"] - it["y1"]) * (qx_ - px_)) > 0.05 * L_ * L_axe:
                    continue                          # il coupe la bande, il ne la suit pas
                if sum(b_ - a_ for a_, b_ in morceaux(it)) * L_ >= 3.0:
                    concernes[(it["id"], tuple(round(v, 1) for v in it["cercle"][:2]))] = True
        out = []
        if concernes:
            out += self.parois_dessus(info, concernes)
            for it in list(self.geo):
                if it["t"] != "trait" or it["forme"] not in ("seg", "cercle"):
                    continue
                centre = it["cercle"][:2] if it.get("cercle") else (it.get("cx", 1e9), it.get("cy", 1e9))
                if it.get("quoi") in ("forme", "bande", "trait de l'étiquette") and (it["id"], tuple(round(v, 1) for v in centre)) in concernes:
                    out += [(it["forme"], r_, it) for r_ in morceaux(it)]
        return out

    def parois_dessus(self, info, concernes):
        """Les bouts de paroi (entre les deux cercles d'un anneau annoté) qui passent au-dessus de la bande info : [(genre, contour, id)]."""
        (px_, py_), (qx_, qy_), pts = info["p"], info["q"], info["pts"]
        L = math.hypot(qx_ - px_, qy_ - py_) or 1
        ux, uy = (qx_ - px_) / L, (qy_ - py_) / L
        h = info.get("demi", LARGEUR_LIEN / 2) + EP_S + 0.2          # toute l'épaisseur des deux traits de la bande
        rayons = {}
        for it in self.geo:
            if it["t"] == "trait" and it.get("quoi") == "bande" and it["forme"] == "cercle":
                cle = (it["id"], tuple(round(v, 1) for v in (it["cx"], it["cy"])))
                if cle in concernes:
                    rayons.setdefault((it["id"], it["cx"], it["cy"]), set()).add(it["r"])
        out = []
        for (i, cx, cy), rs in rayons.items():
            r0, r1 = min(rs), max(rs)
            d0 = -(cx - px_) * uy + (cy - py_) * ux                  # de l'axe de la bande au centre du cercle
            t0 = (cx - px_) * ux + (cy - py_) * uy
            if r1 - r0 < 1.0 or abs(d0) + h >= r0:
                continue
            for sens in (1, -1):
                def pt(e, r):
                    s = t0 + sens * math.sqrt(r * r - (e - d0) ** 2)
                    return px_ + ux * s - uy * e, py_ + uy * s + ux * e
                if not G.dans_poly(*pt(0.0, (r0 + r1) / 2), pts):
                    continue
                es = [-h + 2 * h * j / 12 for j in range(13)]
                out.append(("paroi", [pt(e, r1 - EP_S) for e in es] + [pt(e, r0 + EP_S) for e in reversed(es)], i))     # sans entamer ses deux cercles
        return out

    def peindre_dessus(self, morceaux):
        """Repeint par-dessus une bande les morceaux que donne tracer_dessus ; rend leurs points, pour que le mot les évite."""
        out = []
        for _, contour, i in [x for x in morceaux if x[0] == "paroi"]:
            self.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in contour),
                      {"t": "papier", "forme": "poly", "pts": contour, "quoi": "paroi", "id": i})
            n = len(contour) // 2                                    # le mot de la bande ne se pose pas dans la paroi
            for j in range(n):
                (xa, ya), (xb, yb) = contour[j], contour[2 * n - 1 - j]
                k = max(1, int(math.hypot(xb - xa, yb - ya) / 0.8))
                out += [(xa + (xb - xa) * m_ / k, ya + (yb - ya) * m_ / k) for m_ in range(k + 1)]
        for forme, (a_, b_), it in [x for x in morceaux if x[0] != "paroi"]:
            commun = {"t": "trait", "ep": EP_S, "quoi": it["quoi"], "id": it["id"], "dessus": True, "groupe": it.get("groupe"),
                      "simple": it.get("simple", False), **({"cercle": it["cercle"]} if it.get("cercle") else {})}
            if forme == "seg":
                dx, dy = it["x2"] - it["x1"], it["y2"] - it["y1"]
                xa, ya, xb, yb = it["x1"] + dx * a_, it["y1"] + dy * a_, it["x1"] + dx * b_, it["y1"] + dy * b_
                nouv = dict(commun, forme="seg", x1=xa, y1=ya, x2=xb, y2=yb)
                self.emit(f'<line x1="{xa:.2f}" y1="{ya:.2f}" x2="{xb:.2f}" y2="{yb:.2f}" class="ink-s"/>', nouv)
            else:
                nouv = dict(commun, forme="cercle", cx=it["cx"], cy=it["cy"], r=it["r"], trous=[(360 * b_, 360 * a_ + 360)])
                self.emit(svg_arc(it["cx"], it["cy"], it["r"], 360 * a_, 360 * b_), nouv)
            out += [(x, y) for x, y, _ in G.echantillons(nouv, 0.8)]
        return out

    def peindre_lien(self, info, quoi="lien"):
        """Un lien : une bande double fermée, son mot écrit de celui qui porte vers celui qui reçoit (RL-01 à RL-03, RL-07).
        quoi : « trait d'orbite » quand c'est un trait d'orbite qui prend le tracé d'un lien (RL-04, 23 décembre) ; son mot, le nom
        de l'étage, se lit alors de gauche à droite et de haut en bas, comme sur un trait simple."""
        p, q, pts, mot = info["p"], info["q"], info["pts"], info["mot"]
        grp = "lien:" + info["cle"]
        quoi_mot = "mot de lien" if quoi == "lien" else f"nom d'étage ({quoi})"
        morceaux = self.tracer_dessus(info)
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        self.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts),
                  {"t": "papier", "forme": "poly", "pts": pts, "quoi": quoi, "id": info["cle"]})
        self.emit("", {"t": "lien", "forme": "poly", "pts": pts, "p": p, "q": q, "de": info["de"], "vers": info["vers"], "mot": mot,
                       "bout_de": info["bout_de"], "bout_vers": info["bout_vers"], "porteur": info.get("porteur")})
        for i in range(4):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
            self.emit(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="ink-s"/>',
                      {"t": "trait", "forme": "seg", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "ep": EP_S, "quoi": quoi, "id": info["cle"], "groupe": grp})
        barres = self.peindre_dessus(morceaux)
        u = unites([mot])
        ak = AK_LIEN
        if (2 * largeur(u, ak) + 2 + 2 * DEBUT_EGAUX if info["egaux"] else largeur(u, ak) + 6) > L:
            self.dire("RL-01", f"lien « {mot} » : la bande est trop courte pour son mot ({L:.0f} unités)")
        if info["egaux"]:      # le mot deux fois, de chaque bout vers le milieu (RL-07)
            for (x1, y1), (x2, y2) in ((p, q), (q, p)):
                svg, it, _ = ecrire_ligne(x1, y1, x2, y2, u, ak, debut=DEBUT_EGAUX, groupe=grp, quoi=quoi_mot, id=info["cle"], mots=mot)
                self.emit(svg, it)
        else:
            v0, v1 = 0.0, L
            for bout, pt_, sens in info.get("bouts_visibles", ()):
                P = bout.get("pile")
                if bout.get("genre") in ("anneau", "ancrage") and P is not None and hasattr(P, "bord_trait"):
                    dedans = max(0.0, P.bord_trait(angle_de(pt_[0] - bout["cx"], pt_[1] - bout["cy"])) - bout["r"])
                    if sens == 1:
                        v0 = max(v0, dedans)
                    else:
                        v1 = min(v1, L - dedans)
                x = bout.get("orbite_obj") if bout.get("genre") == "orbite" else None
                if isinstance(x, Pile):
                    couvre = max(0.0, x.bord_trait(angle_de(pt_[0] - x.ox, pt_[1] - x.oy)) - bout["r"])
                    if sens == 1:
                        v0 = max(v0, couvre)
                    else:
                        v1 = min(v1, L - couvre)
                elif isinstance(x, Cercle):
                    # RL-04 : un satellite du cercle d'orbite est posé sur le lien qui arrive ; le mot se centre sur ce qui se voit
                    vers = -1 if sens == 1 else 1
                    ux_, uy_ = vers * (p[0] - q[0]) / L, vers * (p[1] - q[1]) / L        # du bout vers le reste du lien
                    couvre = 0.0
                    for a_s, r_s in zip(x.angles_sat, x.rayons_sat):
                        sx, sy = G.pt_math(x.cx, x.cy, x.r_formes + x.trace(), a_s)
                        le_long, perp = (sx - pt_[0]) * ux_ + (sy - pt_[1]) * uy_, abs(-(sx - pt_[0]) * uy_ + (sy - pt_[1]) * ux_)
                        if perp < r_s:
                            couvre = max(couvre, le_long + math.sqrt(r_s * r_s - perp * perp))
                    if sens == 1:
                        v0 = max(v0, couvre)
                    else:
                        v1 = min(v1, L - couvre)
            info["visible"] = (v0, v1)
            w = largeur(u, ak)
            # RG-27 : un trait d'orbite ou un côté qui passe sous le lien coupe sa partie visible ; le mot se centre dans la plus
            # longue partie que rien ne coupe, s'il y tient
            ux_, uy_ = (q[0] - p[0]) / L, (q[1] - p[1]) / L
            coupes = []
            for s in self.structures:
                if s.get("p") is not None or s.get("forme") != "seg":
                    continue
                ex, ey = s["x2"] - s["x1"], s["y2"] - s["y1"]
                den = ux_ * ey - uy_ * ex
                if abs(den) < 1e-9:
                    continue
                t_ = ((s["x1"] - p[0]) * ey - (s["y1"] - p[1]) * ex) / den
                s_ = ((s["x1"] - p[0]) * uy_ - (s["y1"] - p[1]) * ux_) / den
                if 0 <= s_ <= 1 and v0 < t_ < v1:
                    demi = (LARGEUR_LIEN / 2) / max(abs(den) / math.hypot(ex, ey), 0.2) + 3.0
                    coupes.append((t_ - demi, t_ + demi))
            if info.get("cache"):
                coupes.append(info["cache"])
            haut = H_ECR * ak / 2 + 1.0
            info["pose"] = False
            for decal in ((-LARGEUR_LIEN / 2, LARGEUR_LIEN / 2) if info.get("large") else (0.0,)):
                # RL-04 (23 décembre) : le mot ne se pose pas là où la forme qui passe au-dessus le barrerait
                ts = sorted((x - p[0]) * ux_ + (y - p[1]) * uy_ for x, y in barres if abs(-(x - p[0]) * uy_ + (y - p[1]) * ux_ - decal) < haut)
                sous_forme = []
                for t_ in ts:
                    if sous_forme and t_ - sous_forme[-1][1] < 2.0:
                        sous_forme[-1][1] = t_
                    else:
                        sous_forme.append([t_, t_])
                parts, deb_ = [], v0
                for a_c, b_c in sorted(coupes + [(a_ - EP_S - 1.5, b_ + EP_S + 1.5) for a_, b_ in sous_forme]):
                    if a_c > deb_:
                        parts.append((deb_, min(a_c, v1)))
                    deb_ = max(deb_, b_c)
                if deb_ < v1:
                    parts.append((deb_, v1))
                bonnes = [pp for pp in parts if pp[1] - pp[0] >= w + 4]
                if bonnes:
                    long_ = max(pp[1] - pp[0] for pp in bonnes)
                    # RG-27 : une copie par espace, quand la forme qui passe au-dessus partage le lien en espaces égaux
                    ici = [pp for pp in bonnes if pp[1] - pp[0] >= 0.6 * long_] if sous_forme or info.get("large") or info.get("cache") else [max(bonnes, key=lambda pp: pp[1] - pp[0])]
                    info["pose"] = True
                else:
                    ici = [max(parts, key=lambda pp: pp[1] - pp[0])] if parts and (sous_forme or info.get("cache")) else [(v0, v1)]
                    if sous_forme:
                        self.dire("RL-04, RG-27", f"lien « {mot} » : la forme qui passe au-dessus ne laisse pas de place à son mot")
                for v0_, v1_ in ici:
                    debut = (v0_ + v1_ - w) / 2 if v1_ - v0_ >= w + 4 else None       # RG-28 : au milieu de sa partie visible
                    nx_, ny_ = -uy_ * decal, ux_ * decal
                    if quoi == "lien" or q[0] > p[0] + 0.5 or (abs(q[0] - p[0]) <= 0.5 and q[1] > p[1]):
                        bouts, deb_mot = (p[0] + nx_, p[1] + ny_, q[0] + nx_, q[1] + ny_), debut
                    else:
                        bouts, deb_mot = (q[0] + nx_, q[1] + ny_, p[0] + nx_, p[1] + ny_), (None if debut is None else L - debut - w)
                    svg, it, _ = ecrire_ligne(*bouts, u, ak, debut=deb_mot, groupe=grp, quoi=quoi_mot, id=info["cle"], mots=mot)
                    self.emit(svg, it)
        self.etendre(p[0], p[1], info.get("demi", LARGEUR_LIEN / 2) + LARGEUR_LIEN / 2)
        self.etendre(q[0], q[1], info.get("demi", LARGEUR_LIEN / 2) + LARGEUR_LIEN / 2)

    # -------------------------------------------------------------- contrôles de dessin
    def verifier_chevauchements(self):
        d = self.disques
        for i in range(len(d)):
            for j in range(i + 1, len(d)):
                a, b = d[i], d[j]
                if a.id in b.dans or b.id in a.dans:
                    continue                                   # un satellite sur son cercle, un cercle dans sa pile
                if math.hypot(a.x - b.x, a.y - b.y) < a.r + b.r - 1:
                    self.dire("RG-13, RG-01", f"chevauchement : {a.quoi} « {a.id} » et {b.quoi} « {b.id} »")

    def homographes(self):
        for m in self.mots_ecrits:
            n = T.norm(m)
            autres = [x.lower() for x in AL.HOMOGRAPHES.get(n, ()) if {x, n} != {"TOUT", "TOUTES"}]      # ces deux-là ont le même mot, c'est voulu
            if autres:
                self.dire("RG-16 bis", f"« {m} » a le même mot d'Alde que « {', '.join(autres)} »")


# ======================================================================== un cercle (anneau de pile, cercle d'orbite, satellite)
class Cercle:
    """Un cercle simple : sa valeur, son annotation, ses symboles, ses arcs, ses satellites."""

    def __init__(self, m, d, critere, pol, pile, place, porteur=None):
        self.m, self.d, self.critere, self.pol, self.pile, self.place, self.porteur = m, d, critere, pol, pile, place, porteur
        self.id = d.get("id")
        base = tuple(pile.ascendants) + ((pile.id,) if pile.id is not None else ())
        self.ascendants = (tuple(porteur.ascendants) + (porteur.id,)) if porteur is not None else base
        self.val = lire_valeur(d.get("valeur"), pol, d.get("angles"))
        if not self.val.dessinable:
            m.dire("RC-30, RF-09", f"« {self.id} » : {self.val.note}")
        manieres = [s.get("maniere") for s in liste(d.get("symboles")) if isinstance(s, dict) and s.get("maniere")]
        mots = [critere] + [w for w in liste(d.get("mots")) if isinstance(w, str)] + manieres
        if d.get("mesure"):
            mots.append(d["mesure"])
        if d.get("unite"):
            mots.append(d["unite"])
        m.mots_ecrits += mots[1:]
        self.mots = mots
        self.vide = self.val.sorte == "vide"        # RT-04 : l'annotation seule, sans trait
        self.etiquette = len(mots) == 1 and not self.vide   # RT-03, RP-08 : le seul nom du critère → étiquette sur un trait simple
        self.symboles = []                          # un satellite par symbole primaire (charte SY-07)
        for s in liste(d.get("symboles")):
            if not isinstance(s, dict):
                continue
            if "element" in s:
                for e in T.symboles_primaires(s["element"]) or []:
                    self.symboles.append(e)
            elif "face" in s:
                self.symboles.append("ténébreux" if T.norm(s["face"]) == "TENEBREUX" else "lumineux")
        self.satellites = []
        for s in liste(d.get("satellites")):
            if not isinstance(s, dict):
                continue
            if est_complexe(s):
                sp = Pile(m, s.get("anneaux"), pile.verbe, None, f"satellite « {s.get('id')} »", id_=s.get("id"), complexe=True, parent=pile)
                sp.en_satellite = True
                self.satellites.append(sp)
            else:
                crit = nom_critere(s.get("critere")) or "?"
                self.satellites.append(Cercle(m, s, crit, pol, pile, "satellite", porteur=self))
        self.liens_internes = []                    # liens entre deux de ses satellites (RL-05)
        self.paires_liees = []
        self.liens_egaux = []
        self.dessous = 0.0
        self.mots_caches = []                       # largeur des mots de ses liens internes : leur place de chaque côté du centre (RL-04)
        self.angles_sat = []                        # angles des satellites et symboles posés
        self.rayons_sat = []
        self.sans_trait = False
        self.en_bandeau = False                     # RG-25 : une étiquette passée en cercle double (ses formes ne lui laissent pas de place)
        self.disp = None                            # la disposition peinte (RG-21 à RG-23) : base, angles complets, copies
        self.tailles = []                           # RG-26 : (rayon, ce qui l'a fixé), dans l'ordre où la taille a grandi
        self.passer_autour(len(mots) - bool(d.get("mesure")) - bool(d.get("unite")))

    def passer_autour(self, place):
        """RA-06 (réponse du 22 décembre, 20 h 57) : une annotation qui vaut pour toutes les formes s'écrit de préférence dans les
        angles ; si elle pose problème, elle passe autour du cercle, comme un mot de l'anneau (à l'indice « place », avant la mesure
        et l'unité). Critère de Claude Code : dans un satellite, ses arcs ou ses bandeaux le rendraient plus de SEUIL_AUTOUR fois
        plus grand que ses formes ne le demandent. L'arc d'une exception et ceux de deux bornes ne qualifient qu'une forme : ils
        restent dans les angles (RA-17, RA-19)."""
        v = self.val
        if self.place != "satellite" or v.exception or not v.formes or not (v.arcs or v.complets):
            return
        if len({i for i, _ in v.arcs}) > 1 or any(mot == "plancher" for _, mot in v.arcs):       # deux bornes, même « en attente »
            return
        besoin = max(self.rayon_formes_lisible("satellite"), self.rayon_etoile())
        voulu = self.rayon_angles()
        if voulu <= SEUIL_AUTOUR * besoin:
            return
        passes = list(dict.fromkeys([mot for _, mot in v.arcs] + v.complets))
        self.mots[place:place] = passes
        self.m.autour[self.id] = passes
        self.m.mots_ecrits += passes
        v.arcs, v.complets = [], []
        self.etiquette = False
        self.m.dire("RA-06", f"« {self.id} » : « {' · '.join(passes)} » passe des angles au tour du cercle ; dans les angles, il ferait un "
                             f"rayon de {voulu:.0f}, quand ses formes en demandent {besoin:.0f}")

    # ---- tailles
    @property
    def ak(self):
        return AK_SAT if self.place == "satellite" else AK_ANNEAU

    def retrait(self):
        """Le blanc entre les formes d'un satellite et son cercle. Le trait du 1 et la croix du 2 vont jusqu'au cercle (RG-15,
        réponses du 22 décembre, 20 h 11 et 20 h 57), et de même un trait ou une croix qui porte des arcs : ses arcs s'appuient sur
        lui ET sur le cercle (RA-01, RA-03, RA-04)."""
        if self.place != "satellite":
            return 0.0
        if len(self.val.spec) == 1 and self.val.spec[0][0] in ("line", "cross"):
            return 0.0
        return 0.0 if any(self.val.spec[i][0] in ("line", "cross") for i, _ in self.val.arcs if i < len(self.val.spec)) else 2.5

    def bande(self):
        """La bande double paroi (RT-02) ; 0 pour l'étiquette et le cercle vide, qui n'en ont pas."""
        if self.etiquette or self.vide:
            return 0.0
        return BAND_S if self.place == "satellite" else BAND_A

    def trace(self):
        """RS-06 (24 décembre) : du cercle intérieur r à la ligne où se pose le CENTRE des satellites, exactement sur le tracé du
        cercle : le milieu de la bande ; le trait de l'étiquette ; pour un cercle vide, qui n'a pas de trait, la ligne du milieu de ses
        mots."""
        return self.decalage() - MILIEU * self.ak if self.vide else self.bande() / 2

    def epaisseur_texte(self):
        """Ce que l'annotation occupe au-delà du cercle intérieur r (pour l'espacement)."""
        if self.etiquette:
            return -H_HAUT * self.ak + MILIEU * self.ak + MARGE      # le texte est centré sur le trait (RT-03 bis)
        return bande_de(self.ak)

    def decalage(self):
        """Du cercle intérieur r à la ligne de base de l'annotation."""
        if self.etiquette:
            return MILIEU * self.ak                     # centré sur le trait, qui s'interrompt (RT-03 bis)
        return MARGE + H_BAS * self.ak                  # le bas des signes au-dessus du trait intérieur

    def nformes(self):
        return len(self.val.formes)

    def rayon_formes_lisible(self, sorte):
        """RS-06 : le rayon où les formes se lisent (et se distinguent quand il y en a plusieurs)."""
        n = self.nformes()
        if not n:
            return 9.0
        dense = 8 if TR.dense(self.val.spec) else 0
        base = (12 + 7 * (n - 1) + dense) if sorte == "satellite" else (16 + 6 * (n - 1) + dense)
        for kind, arg, rot in self.val.spec:
            if kind == "poly" and arg >= 7:
                # entre le milieu d'un côté et le cercle où la forme s'inscrit, au moins 2,5 de blanc (sinon on ne lit qu'un cercle
                # épais) ; 1,5 dans un satellite, qui trace ses formes 2,5 en deçà de son cercle (réponse du 22 décembre, 13 h 15 :
                # « convives-nombre » descend à environ 27 ; à 1,0, un ennéagone ne se lisait plus)
                creux = 1 - math.cos(math.pi / arg)
                base = max(base, (BLANC_SAT if sorte == "satellite" else BLANC_FORME) / creux)
        return base

    def rayon_etoile(self):
        """RG-28 (22 décembre, capture 52) : deux fois le même polygone, le second inversé, font une étoile ; ses pointes se lisent
        si l'on y loge un rond de RAYON_POINTE (critère de Claude Code)."""
        f = finesse_etoile(self.val.spec)
        return RAYON_POINTE.get(max(arg for kind, arg, _ in self.val.spec if kind == "poly"), 1.7) / f if f else 0.0

    def profondeur_angles(self):
        """Jusqu'où les arcs, puis les bandeaux des angles complets, descendent dans le cercle (RA-05, RA-06)."""
        prof, prof_c = 0.0, 0.0
        for i, mot in self.val.arcs:
            if i >= len(self.val.spec):
                continue
            w = largeur(unites([mot]), AK_ANGLE)
            for _, ouverture, genre in sommets(self.val.spec[i], 1):
                _, rho = geo_arc(genre, ouverture, w)
                prof = max(prof, profondeur_arc(rho, AK_ANGLE))
        for mot in self.val.complets:
            prof_c = max(prof_c, rho_complet(largeur(unites([mot]), AK_ANGLE)) + BANDE_ANGLE + EP_T + 0.5)
        return prof, prof_c

    def rayon_angles(self):
        """RA-05 : le cercle grandit pour que ses arcs se lisent sans se toucher au centre ; un arc occupe jusqu'à 60 % du rayon
        dans un satellite."""
        p, pc = self.profondeur_angles()
        # RG-13 (paquet P001, Chauffer le métal) : dans un polygone à beaucoup de côtés, les mots de deux angles voisins, dans le même
        # sens de lecture, ne se touchent pas non plus le long du côté qu'ils partagent
        r_cotes = 0.0
        for i, mot in self.val.arcs:
            if i < len(self.val.spec) and self.val.spec[i][0] == "poly" and self.val.spec[i][1] >= 7:
                u_ = unites([mot])
                (a0_, ouverture, genre), (a1_, _, _) = sommets(self.val.spec[i], 1)[:2]
                _, rho = geo_arc(genre, ouverture, largeur(u_, AK_ANGLE))
                rb_ = rb_arc(rho, AK_ANGLE)
                x_ = rb_
                while x_ < 40 * rb_:                       # RG-28 : le plus petit rayon qui laisse BLANC_ARCS entre les deux mots
                    z0, z1 = (secteur_texte(*G.pt_math(0.0, 0.0, x_, a_), rb_, a_ + 180, u_, AK_ANGLE) for a_ in (a0_, a1_))
                    if min(G.dist_zone(z1, px, py) for px, py in G.points_zone(z0, 1.0)) >= BLANC_ARCS:
                        break
                    x_ += 1.0
                r_cotes = max(r_cotes, x_)
        return max(r_cotes, p / (PROFONDEUR_ARC_SAT if self.place == "satellite" else PROFONDEUR_ARC), pc / PROFONDEUR_ARC)

    def sommets_polygones(self, r, cx=0.0, cy=0.0):
        """Les pointes des formes du cercle (RG-24) : (angle, x, y, (dx1, dy1), (dx2, dy2)) avec la direction de ses deux côtés.
        Les sommets des polygones, et les bouts du trait et de la croix (une seule direction, vers le centre)."""
        out = []
        for kind, arg, rot in self.val.spec:
            if kind in ("line", "cross"):
                for a in ([rot, rot + 180] if kind == "line" else [rot + 90 * j for j in range(4)]):
                    vx, vy = G.pt_math(cx, cy, r, a)
                    L = math.hypot(cx - vx, cy - vy) or 1
                    d = ((cx - vx) / L, (cy - vy) / L)
                    out.append((a % 360, vx, vy, d, d))
                continue
            if kind != "poly":
                continue
            for j in range(arg):
                a = rot + 360 * j / arg
                vx, vy = G.pt_math(cx, cy, r, a)
                dirs = []
                for a2 in (a + 360 / arg, a - 360 / arg):
                    wx, wy = G.pt_math(cx, cy, r, a2)
                    L = math.hypot(wx - vx, wy - vy) or 1
                    dirs.append(((wx - vx) / L, (wy - vy) / L))
                out.append((a % 360, vx, vy, dirs[0], dirs[1]))
        return out

    def cotes_des_pointes(self, r, cx=0.0, cy=0.0):
        """Pour chaque pointe de sommets_polygones (dans le même ordre) : l'autre bout de chacun de ses côtés (les deux sommets
        voisins d'un polygone ; le centre pour un trait ou une croix, dont la branche tient lieu de côté)."""
        out = []
        for kind, arg, rot in self.val.spec:
            if kind in ("line", "cross"):
                out += [[(cx, cy)]] * (2 if kind == "line" else 4)
            elif kind == "poly":
                for j in range(arg):
                    a = rot + 360 * j / arg
                    out.append([G.pt_math(cx, cy, r, a + 360 / arg), G.pt_math(cx, cy, r, a - 360 / arg)])
        return out

    def formes_des_pointes(self):
        """Pour chaque pointe de sommets_polygones (dans le même ordre) : (indice de la forme, nombre de pointes de la forme)."""
        out = []
        for i, (kind, arg, rot) in enumerate(self.val.spec):
            n = 2 if kind == "line" else 4 if kind == "cross" else arg if kind == "poly" else 0
            out += [(i, n)] * n
        return out

    # ---- les annotations de valeur (section 6), formes au rayon r autour de (cx, cy)
    def plan_arcs(self, cx, cy, r, sats, pts_liens=(), zones_bandeaux=(), ex_points=()):
        """Les arcs de forme (RA-01 à RA-04), sans rien peindre : une liste de dicts avec leur « raison » de ne pas être
        tracés (None : tracé). Un arc cède sa place sous un satellite (RG-16), sous un lien (RL-04), sur une autre forme
        (RA-05), sous un bandeau d'angle complet, ou à la forme qui fait exception (RA-18)."""
        ak = AK_ANGLE
        pts_formes = {}
        for i, spec in enumerate(self.val.spec):
            for (x1, y1), (x2, y2) in TR.strokes(r, [spec]):
                x1, y1, x2, y2 = cx + x1, cy + y1, cx + x2, cy + y2
                n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
                pts_formes.setdefault(i, []).extend((x1 + (x2 - x1) * t / n, y1 + (y2 - y1) * t / n) for t in range(n + 1))
        arcs = []
        for i, mot in self.val.arcs:
            if i >= len(self.val.spec):
                continue
            w = largeur(unites([mot]), ak)
            autres = [p for j, v in pts_formes.items() if j != i for p in v]
            for k, (ang, ouverture, genre) in enumerate(sommets(self.val.spec[i], r)):
                vx, vy = G.pt_math(cx, cy, r, ang)
                secteurs, rho = geo_arc(genre, ouverture, w)
                for o1, o2 in secteurs:
                    a1, a2 = ang + 180 + o1, ang + 180 + o2
                    rb = rb_arc(rho, ak)
                    region = {"forme": "secteur", "cx": vx, "cy": vy, "r0": 0.0, "r1": rb - H_HAUT * ak + 0.5, "a0": a1 - 2, "a1": a2 + 2}
                    raison = None
                    portee_ = max(region["r1"], rho) + 4.0      # seuls les points proches du sommet peuvent toucher l'arc
                    proches_ = [(x, y) for x, y in autres if abs(x - vx) < portee_ and abs(y - vy) < portee_]
                    if any(ecart(ang, e) < 12 for e in ex_points):
                        raison = "angle complet"                              # RA-18 : l'exception laisse sa place
                    elif any(G.dist_zone(region, sx, sy) < sr + 1 for sx, sy, sr in sats):
                        raison = "satellite"                                  # RG-16
                    elif any(G.dist_zone(region, x, y) < rad + 1 for x, y, rad in pts_liens):
                        raison = "lien"                                       # RL-04 : l'arc cède sa place au lien
                    elif any(G.dist_zone(region, x, y) < EP_S + 0.6 for x, y in proches_):
                        raison = "forme"                                      # RA-05 : une autre forme le couperait
                    elif any(G.dist_zone(z, x, y) < 0.8 for z in zones_bandeaux for x, y in G.points_zone(region, 2.0)):
                        raison = "angle complet"
                    # RA-01 (22 décembre) : un arc d'angle est fermé, ses deux bouts touchent les traits sur lesquels il s'appuie : les
                    # deux côtés du polygone, ou le trait et le cercle (le mot garde sa place, au milieu de l'ancien arc)
                    if genre == "poly":
                        d1, d2 = ang + 180 - ouverture / 2, ang + 180 + ouverture / 2
                    else:
                        phi = math.degrees(math.acos(min(1.0, rho / (2 * r)))) if r > 0 else 90.0
                        d1, d2 = (ang + 180, ang + 180 + phi) if o1 > 0 else (ang + 180 - phi, ang + 180)
                    if raison is None and i == self.val.i_exception:
                        # RG-28 complétée (réponse du 22 décembre, 13 h 15) : l'arc d'une exception doit être entier et fermé : tout son
                        # tracé, d'un appui à l'autre, sans rien qui le coupe ou le cache
                        for j_ in range(49):
                            x_, y_ = G.pt_math(vx, vy, rho, d1 + (d2 - d1) * j_ / 48)
                            if any(math.hypot(x_ - x, y_ - y) < EP_S + 0.4 for x, y in proches_):
                                raison = "forme"
                            elif any(math.hypot(x_ - sx, y_ - sy) < sr for sx, sy, sr in sats):
                                raison = "satellite"
                            elif any(math.hypot(x_ - x, y_ - y) < rad + 0.5 for x, y, rad in pts_liens):
                                raison = "lien"
                            elif any(G.dist_zone(z, x_, y_) < 0.8 for z in zones_bandeaux):
                                raison = "angle complet"
                            if raison is not None:
                                break
                    dessus = False
                    if raison == "forme" and i == self.val.i_exception and getattr(self, "_exc_dessus", False):
                        raison, dessus = None, True
                        for x_, y_ in G.points_zone(region, 2.0):
                            if any(math.hypot(x_ - sx, y_ - sy) < sr for sx, sy, sr in sats):
                                raison = "satellite"
                            elif any(math.hypot(x_ - x, y_ - y) < rad + 0.5 for x, y, rad in pts_liens):
                                raison = "lien"
                            elif any(G.dist_zone(z, x_, y_) < 0.8 for z in zones_bandeaux):
                                raison = "angle complet"
                    arcs.append({"dessus": dessus, "coupe": sum(1 for x, y in proches_ if math.hypot(x - vx, y - vy) < rb), "ang": ang,
                                 "i": i, "mot": mot, "v": (vx, vy), "a1": a1, "a2": a2, "rho": rho, "rb": rb, "raison": raison, "k": k,
                                 "region": region, "d1": d1, "d2": d2})
        if getattr(self, "_exc_dessus", False):
            # l'arc de l'exception passe sur les autres formes : au sommet qui en cache le moins, et à son miroir (RG-27, RA-05 : deux fois)
            libres = [a for a in arcs if a["dessus"] and a["raison"] is None]
            if libres:
                cout = {}
                for a in libres:
                    cout[a["k"]] = cout.get(a["k"], 0) + a["coupe"]
                angles_ = {a["k"]: a["ang"] for a in libres}
                paires = []
                for k_, a_ in angles_.items():
                    miroir = next((q for q, b_ in angles_.items() if ecart(b_, 180 - a_) < 1), None)
                    if miroir is not None:
                        paires.append((max(cout[k_], cout[miroir]), 0 if miroir != k_ else 1, min(k_, miroir), {k_, miroir}))
                gardes = min(paires, key=lambda p_: p_[:3])[3] if paires else {min(cout, key=lambda k_: (cout[k_], k_))}
                for a in libres:
                    if a["k"] not in gardes:
                        a["raison"] = "forme"
        return arcs

    def peindre_angles(self, cx, cy, r, d):
        """Les arcs dans chaque angle d'une forme (RA-01 à RA-04) et les angles complets en bandeau (RA-06 à RA-09), tels
        que la disposition d (RG-21 à RG-23) les a placés."""
        m = self.m
        ak = AK_ANGLE
        arcs = d.arcs
        for i, mot in self.val.arcs:
            cands = [c for c in arcs if c["i"] == i and c["mot"] == mot]
            garder = [c for c in cands if c["raison"] is None]
            expl = None
            if not garder and cands:
                ordre = {"forme": 0, "angle complet": 1, "lien": 2, "satellite": 3}
                # l'arc gardé est celui que les autres formes coupent le moins (le coin le plus dégagé)
                autres_pts = []
                for j, spec in enumerate(self.val.spec):
                    if j == i:
                        continue
                    for (x1, y1), (x2, y2) in TR.strokes(r, [spec]):
                        n_ = max(1, int(math.hypot(x2 - x1, y2 - y1)))
                        autres_pts += [(cx + x1 + (x2 - x1) * t_ / n_, cy + y1 + (y2 - y1) * t_ / n_) for t_ in range(n_ + 1)]

                def coupe(c):
                    return sum(1 for x, y in autres_pts if G.dist_zone(c["region"], x, y) < EP_S + 0.6)
                tenus = [a for a in arcs if a["raison"] is None and a["i"] != i]

                def gene(c):
                    # son arc fermé ne doit toucher le mot d'aucun arc tracé
                    vx_, vy_ = c["v"]
                    pts_ = [G.pt_math(vx_, vy_, c["rho"], c["d1"] + (c["d2"] - c["d1"]) * j_ / 24) for j_ in range(25)] if "d1" in c else []
                    return sum(1 for a in tenus for x, y in pts_ if G.dist_zone(a["region"], x, y) < EP_T + 0.6)
                def sur_bandeau(c):
                    return any(G.dist_zone(bd["zone"], x, y) < 0.8 for bd in d.bandeaux for x, y in G.points_zone(c["region"], 2.0))
                meilleur = min(cands, key=lambda c: (gene(c) > 0, sur_bandeau(c), coupe(c), ordre.get(c["raison"], 9), c["k"]))
                garder = [meilleur]
                expl = (f"conflit : chaque angle de la forme {self.val.formes[i]} de « {self.id} » est pris "
                        f"({meilleur['raison']}) ; RA-02/RA-03 veulent un arc dans chaque angle, RG-16 et RA-05 qu'il se lise ; "
                        f"un seul arc « {mot} » est gardé pour ne pas perdre le sens")
                if i == self.val.i_exception:
                    expl = (f"RG-28 n'est pas tenue : l'arc « {mot} » de l'exception (forme {self.val.formes[i]} de « {self.id} ») devrait être "
                            f"entier et fermé, et chacun de ses angles est pris ({meilleur['raison']}), quelle que soit la taille du cercle ; "
                            f"un seul arc est gardé, coupé, pour ne pas perdre le sens")
                m.dire("RG-28, RA-17" if i == self.val.i_exception else "RA-05, RG-16", f"« {self.id} » : {expl}")
            u = unites([mot])
            for c in garder:
                grp = f"arc:{self.id}:{i}:{c['k']}:{c['a1']:.0f}"
                vx, vy = c["v"]
                d1, d2 = c.get("d1", c["a1"]), c.get("d2", c["a2"])
                if c.get("dessus") and c["raison"] is None:
                    # RG-28 : l'arc de l'exception est entier et fermé : il passe sur les côtés des autres formes, comme un angle complet
                    # (RA-06) ; le papier couvre l'angle jusqu'à l'arc, puis la place du mot
                    bords_ = [(vx, vy)] + [G.pt_math(vx, vy, c["rho"], d1 + 1.5 + (d2 - d1 - 3.0) * j_ / 24) for j_ in range(25)]
                    z_ = c["region"]
                    p1_, p2_ = c["a1"] - 4, c["a2"] + 4
                    mot_ = [G.pt_math(vx, vy, c["rho"], p1_ + (p2_ - p1_) * j_ / 16) for j_ in range(17)] \
                        + [G.pt_math(vx, vy, z_["r1"] + 2.0, p2_ + (p1_ - p2_) * j_ / 16) for j_ in range(17)]
                    for fond in (bords_, mot_):
                        m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in fond),
                               {"t": "papier", "forme": "poly", "pts": fond, "quoi": "arc d'exception", "id": self.id, "groupe": grp})
                m.emit(svg_arc(vx, vy, c["rho"], d1, d2, "ink-t"),
                       {"t": "trait", "forme": "arc", "cx": vx, "cy": vy, "r": c["rho"], "a0": d1, "a1": d2, "ep": EP_T,
                        "quoi": "arc d'angle", "id": self.id, "groupe": grp})
                svg, it = ecrire_cercle(vx, vy, c["rb"], (c["a1"] + c["a2"]) / 2, u, ak, groupe=grp, quoi="mot d'arc", id=self.id, mots=mot)
                if expl:
                    it["expl"] = {"traverse": expl, "chevauchement": expl, "cache": expl}
                m.emit(svg, it)
        # les angles complets, en bandeau (RA-06, décision du 22 décembre) : papier jusqu'au bord extérieur (les formes s'y
        # arrêtent), puis les deux arcs, fermés par le cercle à leurs bouts, et le mot entre eux
        for bd in d.bandeaux:
            px, py = bd["p"]
            e = bd["e"]
            grp = f"complet:{self.id}:{e:.0f}"
            demi = bd["demi"]
            r2 = bd["rho2"] + EP_T
            ext = [G.pt_math(px, py, r2, e + 180 - demi + 2 * demi * j / 32) for j in range(33)]
            # le retour le long du cercle, du dernier point au premier en passant par le sommet
            a_fin = angle_de(ext[-1][0] - cx, ext[-1][1] - cy)
            a_deb = angle_de(ext[0][0] - cx, ext[0][1] - cy)
            balaye = (a_deb - a_fin) % 360
            if balaye > 180:
                balaye -= 360
            retour = [G.pt_math(cx, cy, bd["r"] + 0.2, a_fin + balaye * j / 12) for j in range(13)]
            fond = ext + retour
            m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in fond),
                   {"t": "papier", "forme": "poly", "pts": fond, "quoi": "bandeau d'angle complet", "id": self.id, "groupe": grp})
            for rho in (bd["rho1"], bd["rho2"]):
                dm = math.degrees(math.acos(min(1.0, rho / (2 * bd["r"]))))
                m.emit(svg_arc(px, py, rho, e + 180 - dm, e + 180 + dm, "ink-t"),
                       {"t": "trait", "forme": "arc", "cx": px, "cy": py, "r": rho, "a0": e + 180 - dm, "a1": e + 180 + dm, "ep": EP_T,
                        "quoi": "angle complet", "id": self.id, "groupe": grp})
            svg, it = ecrire_cercle(px, py, bd["rb"], e + 180, unites([bd["mot"]]), ak, groupe=grp, quoi="mot d'angle complet",
                                    id=self.id, mots=bd["mot"])
            m.emit(svg, it)


# ======================================================================== une pile (le glyphe, un médaillon, une petite pile, un satellite complexe, un sous-glyphe)
class Pile:
    def __init__(self, m, etages, verbe, r0, chemin, id_=None, principal=False, complexe=False, parent=None, sous_glyphes=()):
        self.m, self.verbe, self.r0, self.chemin, self.id = m, verbe, r0, chemin, id_
        self.principal, self.complexe, self.parent = principal, complexe, parent
        self.profondeur = 0 if parent is None else parent.profondeur + 1
        self.ascendants = () if parent is None else tuple(parent.ascendants) + ((parent.id,) if parent.id is not None else ())
        self.pol = "down" if (verbe and verbe[1]) else "up"
        self.anneaux = []          # dicts : cercle (Cercle) ou niveau (orbite sans ancrage)
        self.orbites = []          # dicts : critere, membres (Cercle ou Pile), niveau, charge, ancrage
        self.niveaux = {}          # indice d'anneau → [(genre, données)] : liens et traits d'orbite de cet étage
        self.sous_glyphes = []
        self.arrivee = None
        self.appel_dernier = False
        self.cotes_pris = []        # les côtés des polygones d'orbite déjà posés (repère de la pile)
        etages = [e for e in liste(etages) if isinstance(e, dict)]
        etages.sort(key=lambda e: ORDRE.get(nom_critere(e.get("critere")) or "", 99))      # G-13 ; tri stable : « puis » (RS-01)
        if r0 is None:
            # RE-22 (exception du 22 décembre) : quand l'être appelé ou animé se décrit DANS le cercle « appel » (ou
            # « animation »), ce cercle devient une petite pile dont il est le dernier anneau, le plus extérieur : on décrit la
            # créature, puis on l'appelle. Il sort donc de l'ordre de référence (RS-01) et passe en dernier.
            def est_appel(e):
                cs = [c for c in liste(e.get("cercles")) if isinstance(c, dict)]
                mots = [T.norm(w) for w in liste(cs[0].get("mots")) if isinstance(w, str)] if len(cs) == 1 else []
                return nom_critere(e.get("critere")) == "impact" and bool(mots) and mots[0] in ("APPEL", "ANIMATION")
            appels = [e for e in etages if est_appel(e)]
            if appels and len(etages) > 1:
                etages = [e for e in etages if not est_appel(e)] + appels
                self.appel_dernier = True
        for e in etages:
            crit = nom_critere(e.get("critere")) or "?"
            cercles = [c for c in liste(e.get("cercles")) if isinstance(c, dict)]
            anc = e.get("ancrage") if isinstance(e.get("ancrage"), dict) else None
            if anc is None and len(cercles) == 1 and not (est_medaillon(cercles[0]) or est_petite_pile(cercles[0])):
                self.anneaux.append({"cercle": Cercle(m, cercles[0], crit, self.pol, self, "anneau"), "critere": crit})
                continue
            # une orbite : ses cercles sortent de la pile (RS-03, G-15) ; l'étage garde son niveau (RS-04)
            niveau = len(self.anneaux)
            if anc is not None:
                self.anneaux.append({"cercle": Cercle(m, anc, crit, self.pol, self, "ancrage"), "critere": crit})
            else:
                self.anneaux.append({"cercle": None, "critere": crit, "niveau_seul": True})
            membres = []
            for c in cercles:
                if est_medaillon(c):
                    v = T.verbe((c.get("noyau") or {}).get("verbe", ""))
                    membres.append(Pile(m, c.get("etages"), v, R0_MEDAILLON, f"médaillon « {c.get('id')} »", id_=c.get("id"), parent=self))
                    membres[-1].en_orbite = True
                elif est_petite_pile(c):
                    membres.append(Pile(m, c.get("etages"), verbe, None, f"petite pile « {c.get('id')} »", id_=c.get("id"), complexe=True, parent=self))
                    membres[-1].en_orbite = True
                else:
                    membres.append(Cercle(m, c, crit, self.pol, self, "orbite"))
            charge = any((isinstance(x, Cercle) and (x.satellites or x.symboles or x.nformes() > 1)) or isinstance(x, Pile) for x in membres)
            self.orbites.append({"critere": crit, "membres": membres, "niveau": niveau, "charge": charge, "ancrage": anc is not None})
        for k, sg in enumerate(sous_glyphes):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                gl = sg["glyphe"]
                v = T.verbe((gl.get("noyau") or {}).get("verbe", ""))
                self.sous_glyphes.append((sg, Pile(m, gl.get("etages"), v, TR.R0, f"sous-glyphe « {sg.get('id')} »", id_=sg.get("id"), parent=self)))

    def toutes_les_piles(self):
        out = [self]
        for a in self.anneaux:
            c = a.get("cercle")
            if c is not None:
                out += self._piles_de_cercle(c)
        for o in self.orbites:
            for x in o["membres"]:
                if isinstance(x, Pile):
                    out += x.toutes_les_piles()
                else:
                    out += self._piles_de_cercle(x)
        for sg, p in self.sous_glyphes:
            out += p.toutes_les_piles()
        return out

    def _piles_de_cercle(self, c):
        out = []
        for s in c.satellites:
            if isinstance(s, Pile):
                out += s.toutes_les_piles()
            else:
                out += self._piles_de_cercle(s)
        return out

    def recenser(self, table):
        """Tous les cercles et satellites simples de cette pile (et de ses piles secondaires), par id."""
        def cercle(c):
            table[c.id] = c
            for s in c.satellites:
                if isinstance(s, Pile):
                    s.recenser(table)
                else:
                    cercle(s)
        for a in self.anneaux:
            if a.get("cercle") is not None:
                cercle(a["cercle"])
        for o in self.orbites:
            for x in o["membres"]:
                if isinstance(x, Pile):
                    x.recenser(table)
                else:
                    cercle(x)
        for sg, p in self.sous_glyphes:
            p.recenser(table)

    # -------------------------------------------------------------- mesure
    @staticmethod
    def grandir(c, r, nouveau, raison):
        """RG-26 : la taille ne grandit que pour une raison dite ; on garde chaque raison, dans l'ordre."""
        if nouveau is not None and nouveau > r + 0.01:
            c.tailles.append((round(nouveau, 1), raison))
            return nouveau
        return r

    def mesurer(self):
        """Les rayons des anneaux (de l'intérieur vers l'extérieur), la taille des cercles d'orbite, le rayon total."""
        gap = TR.GAP if self.principal or self.r0 == TR.R0 else GAP_SOUS
        prec = self.r0 if self.r0 else 0.0
        for o in self.orbites:
            for x in o["membres"]:
                if isinstance(x, Pile):
                    x.mesurer()
        for s, p in self.sous_glyphes:
            p.mesurer()
        for k, a in enumerate(self.anneaux):
            c = a["cercle"]
            if c is None:                         # le niveau d'une orbite sans ancrage : aucun trait d'anneau (RS-04) ; ses traits partent
                a["rin"] = a["rout"] = a["rtexte"] = a["rmid"] = prec      # du bord de l'anneau intérieur, sans pendre dans le vide
                a["niveau_seul"] = True
                continue
            for s in c.satellites:
                if isinstance(s, Pile):
                    s.mesurer()
            etait = c.etiquette
            rin = self._rayon_anneau(k, c, prec, gap)
            if etait and not c.etiquette:                  # RG-25 : passée en bandeau ; on refait la mesure avec sa bande
                raison = c.tailles[-1] if c.tailles else None
                rin = self._rayon_anneau(k, c, prec, gap)
                if raison:
                    c.tailles.insert(0, raison)          # d'abord le passage en bandeau, puis ce qui a fixé la taille du bandeau
            bande = c.bande()
            a["rin"] = rin
            a["rout"] = rin + bande
            a["rmid"] = rin + c.trace()
            a["rext_texte"] = rin + c.epaisseur_texte()            # jusqu'où va le texte (étiquette, vide)
            prec = max(a["rout"], a["rext_texte"])
        self.r_pile = max([a["rout"] for a in self.anneaux if a.get("cercle") is not None] + [self.r0 or 10])
        ext = max([a.get("rext_texte", 0) for a in self.anneaux] + [self.r_pile])
        for a in self.anneaux:
            c = a.get("cercle")
            if c:
                for s in c.satellites:
                    ext = max(ext, a["rmid"] + self.rayon_sat(s))
                if c.symboles:
                    ext = max(ext, a["rmid"] + R_SYMBOLE + 2.5)
        self.r_ext = ext
        # taille des cercles d'orbite
        for o in self.orbites:
            o["r"] = [self.rayon_orbite(x) for x in o["membres"]]
            o["r_tout"] = [x.r_total if isinstance(x, Pile) else x.r_tout for x in o["membres"]]
        self.r_total = self.r_ext + (max([max(o["r_tout"]) * 2 + 40 for o in self.orbites] + [0]))
        for sg, p in self.sous_glyphes:
            self.r_total = max(self.r_total, self.r_ext + 40 + 2 * p.r_total)
        return self.r_total

    def _rayon_anneau(self, k, c, prec, gap):
        """Le rayon intérieur de l'anneau k, et ce qui l'a fixé (RG-26)."""
        c.tailles = []
        # le papier de l'anneau intérieur (ou du Noyau) cache le milieu de ses côtés (RG-24 : ce qui se voit d'un côté)
        c._interieur = self.r0 or 0.0
        for a_ in self.anneaux[:k]:
            if a_.get("cercle") is not None and not a_["cercle"].vide:
                c._interieur = a_["rin"] if a_["cercle"].etiquette else a_["rout"]
        g = self.grandir
        bande = c.bande()
        smax = max([self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5 if c.symboles else 0] + [0])
        # RS-06 (24 décembre) : les satellites et symboles des anneaux intérieurs passent par-dessus cet anneau : obstacles pour ses mots et
        # éléments de sa répartition (RG-22), là où ils avancent jusqu'à lui
        mots_bord = {}                         # l'étiquette d'un satellite, écrite en travers de son cercle : de ce cercle au bout du mot
        c._voisins, dessus = [], []            # dessus : (x, y, rayon, id) de ce que chacun cache vraiment
        for k2 in range(k):
            pc = self.anneaux[k2].get("cercle")
            if pc is None:
                continue
            rmk = self.anneaux[k2]["rmid"]
            for s, ang in zip(list(pc.satellites) + list(pc.symboles), self.angles_poses(pc)):
                for n_, (x, y, rr) in enumerate(self.disques_de(s, *G.pt_math(0.0, 0.0, rmk, ang))):
                    if n_ == 0 and not isinstance(s, (str, Pile)) and s.etiquette and s.r_base:
                        mots_bord[(x, y)] = rr - 2.5 - s.r_base
                    dessus.append((x, y, rr, getattr(s, "id", None) or f"symbole {s}"))
                    c._voisins.append((ang if n_ == 0 else angle_de(x, y), x, y, rr + 0.5, "satellite voisin" if n_ == 0 else "obstacle voisin"))
        prof = max(c.profondeur_angles())
        if k == 0 and self.r0 is None:
            # RS-07 : pas de disque au centre, le premier anneau est le centre ; il grandit pour se lire (RS-06)
            rin = g(c, 0.0, 12.0, "taille de référence du cercle central (pile sans Noyau)")
            rin = g(c, rin, c.rayon_formes_lisible("orbite"), "RS-06 : ses formes se lisent (creux d'un polygone, formes distinctes)")
            rin = g(c, rin, c.rayon_etoile(), "RG-28 : les pointes de son étoile se lisent")
            rin = g(c, rin, c.rayon_angles(), "RA-05 : ses arcs et ses bandeaux d'angle complet descendent au plus à 0,42 du rayon")
            if c.satellites:                       # un satellite plus grand que le cercle central le cachait à moitié (rayon indigo)
                rin = g(c, rin, smax, "RS-06 : le cercle grandit avec son satellite, qui sinon couvrirait son centre")
        else:
            if c.vide:                             # RG-01, RG-03 : ni trait ni forme, rien à loger entre lui et le cercle intérieur
                rin = g(c, 0.0, prec + 8.0, "cercle vide : 8 au-dessus du cercle intérieur (ni trait ni forme à loger, RG-01, RG-03)")
            elif not c.val.spec and not c.etiquette:  # une bande sans forme : la couronne n'a rien à montrer (RG-01, RG-03)
                rin = g(c, 0.0, prec + 8.0, "sans forme : 8 au-dessus du cercle intérieur (la couronne n'a aucune pointe à montrer, RG-01, RG-03)")
            else:
                rin = g(c, 0.0, prec + gap, f"couronne de référence : {gap} au-dessus du cercle intérieur")
            # un satellite complexe garde 6 de blanc au-dessus de l'anneau intérieur (à 3, ses deux cercles semblaient se toucher)
            # un trait de la forme qui court sous le satellite jusqu'à l'anneau intérieur se voit sur 8 au moins, ou pas du tout :
            # un bout de 3 unités entre deux papiers semble un accroc (relecture du 22 décembre)
            rad_c = self.radiaux_visibles(c)
            angs_c = self.motif(c)

            def sous(ang_s, r_s, ref):
                return any(ecart(ang_s, t) < math.degrees(math.asin(min(1.0, 0.5 * r_s / max(ref, 1.0)))) for t in rad_c)
            accroc_a = any(sous(a_s, self.rayon_sat(s), prec + self.rayon_sat(s)) for s, a_s in zip(c.satellites, angs_c))
            bas = 0.0
            for s, a_s in zip(list(c.satellites) + list(c.symboles), angs_c):
                blanc = (6 if isinstance(s, Pile) else 3) if not isinstance(s, str) and not sous(a_s, self.rayon_sat(s), prec + self.rayon_sat(s)) \
                    else 3 if isinstance(s, str) else L_POINTE + 3
                for x, y, rr in self.disques_de(s, 0.0, 0.0):      # RG-28 : chacun de ses cercles, là où il est
                    bas = max(bas, self.ecarter(*G.pt_math(0.0, 0.0, 1.0, a_s), x, y, prec + rr + blanc))
            rin = g(c, rin, bas - c.trace(), "RS-02 bis : ses satellites ne passent pas sous l'anneau intérieur"
                    + (" ; le trait de sa forme qui court sous l'un d'eux se voit sur 8 au moins (pas d'accroc)" if accroc_a else ""))
            # RS-06 (24 décembre) : un satellite recouvre les anneaux extérieurs au sien ; on n'écarte plus cet anneau-ci pour ceux des
            # anneaux intérieurs, sauf pour ses formes (RG-24, plus bas) ; ses mots, eux, se déplacent
            rin = g(c, rin, prec + prof + 3, "RA-05 : ses arcs et bandeaux ne passent pas sous l'anneau intérieur")
            prof2 = self.profondeur_plan(c, rin)
            rin = g(c, rin, prec + prof2 + 3, "RA-05, RA-09 : ses arcs et bandeaux, à leur vraie place (un bandeau partagé grandit), ne passent pas sous l'anneau intérieur")
            rin = g(c, rin, c.rayon_angles(), "RA-05 : ses arcs et bandeaux descendent au plus à 0,42 du rayon")
        c.dessous = prec if k > 0 else 0.0                     # le bord de l'anneau intérieur : un lien interne passe dessous (RL-04)
        rin = self.rayon_lisible(c, "anneau", rin)
        # un côté de polygone ne doit pas longer le cercle de l'anneau intérieur (les deux traits se colleraient)
        for kind, arg, rot in c.val.spec:
            if kind == "poly" and k > 0:
                ca = math.cos(math.pi / arg)
                if abs(rin * ca - prec) < 8.0:
                    rin = g(c, rin, (prec + 8.0) / ca, "ses côtés ne longent pas le cercle intérieur (8 au moins entre eux)")
        # deux satellites d'anneaux différents ne se recouvrent jamais (RG-11 bis) : on écarte cet anneau d'autant, et de rien de plus
        for s, a_s in zip(list(c.satellites) + list(c.symboles), self.angles_poses(c)):
            for x, y, rr in self.disques_de(s, 0.0, 0.0):          # relatifs au centre de ce satellite
                for vx, vy, rv, qui in dessus:
                    # le plus petit rayon où (centre + décalage) est à rr + rv + 3 du voisin
                    ux, uy = G.pt_math(0.0, 0.0, 1.0, a_s)
                    wx, wy, lim = vx - x, vy - y, rr + rv + 3
                    le_long, perp = wx * ux + wy * uy, abs(wx * uy - wy * ux)
                    if perp < lim and math.hypot((rin + c.trace()) * ux - wx, (rin + c.trace()) * uy - wy) < lim:
                        rin = g(c, rin, le_long + math.sqrt(lim * lim - perp * perp) - c.trace(),
                                f"RG-11 bis : ses satellites ne passent pas sous « {qui} », d'un anneau intérieur")
        if c.vide and self.m.extra.get(c.id):
            rin = g(c, rin, rin + self.m.extra[c.id], "agrandi au dessin : ses mots ne trouvaient pas de place")
        # les cercles vides juste en dessous (sans papier, ils laissent passer ses formes jusqu'au premier cercle tracé)
        vides = []
        for k2 in range(k - 1, -1, -1):
            pc = self.anneaux[k2].get("cercle")
            if pc is None:
                continue
            if not pc.vide:
                break
            vides.append(self.anneaux[k2])
        if vides and c.val.spec:
            pv = vides[0]
            rin0 = rin
            for _ in range(80):
                ds = [self.disposer_vide(v["cercle"], 0.0, 0.0, v["rin"], c.val.spec, rin, [], []) for v in vides]
                if all(len(d.copies) >= 2 for d in ds):
                    break
                rin += 2.0
            if rin > rin0:
                c.tailles.append((round(rin, 1), f"RG-18 : il s'écarte du cercle vide « {pv['cercle'].id} », sinon ses côtés longeraient ses mots"))
                self.m.dire("RG-18", f"« {c.id} » s'écarte de {rin - rin0:.0f} du cercle vide « {pv['cercle'].id} » : sans cela, ses côtés "
                                     f"longeraient les mots du cercle vide (l'anneau n'est pas agrandi pour loger le vide dans le creux de sa forme)")
        # RG-24 : la lecture des formes passe avant les satellites : la pointe de ses polygones se voit hors des satellites
        # et des symboles des anneaux intérieurs (« le cercle du dessous grandit jusqu'à ce que sa forme se lise »)
        if k > 0 and any(kind in ("poly", "line", "cross") for kind, _, _ in c.val.spec):     # les bouts du trait et de la croix aussi
            disques = [(x, y, rr + 0.5, qui_) for x, y, rr, qui_ in dessus]
            r0 = rin
            qui = None
            for _ in range(400):
                cache = self.forme_illisible(c, rin, disques)
                if cache is None:
                    break
                qui = cache
                rin += 1.0
            if rin > r0:
                c.tailles.append((round(rin, 1), f"RG-24 : sa forme ne se reconnaissait plus sous le satellite « {qui} » d'un anneau "
                                                 f"intérieur (moins de la moitié de ses pointes se voyaient ou se devinaient par leurs côtés)"))
        # l'étiquette d'un satellite d'un anneau intérieur déborde de son cercle, sur une pièce de papier : les formes de cet anneau
        # passent hors d'elle, sinon la pièce les couperait sans bord visible (RT-03 bis, RA-06)
        if k > 0 and c.val.spec:
            etiq = []
            for k2 in range(k):
                pc = self.anneaux[k2].get("cercle")
                if pc is None:
                    continue
                for s, ang in zip(pc.satellites, self.motif(pc)):
                    if isinstance(s, Pile) or not s.etiquette:
                        continue
                    self.rayon_sat(s)
                    x, y = G.pt_math(0.0, 0.0, self.anneaux[k2]["rmid"], ang)
                    etiq.append((x, y, s.r_texte + 2.0, s.id))
            # seule compte la partie visible des formes : au-dessus du papier du premier anneau tracé en dessous
            plancher = 0.0
            for k2 in range(k - 1, -1, -1):
                pa = self.anneaux[k2]
                pc = pa.get("cercle")
                if pc is None or pc.vide:
                    continue
                plancher = pa["rin"] if pc.etiquette else pa["rout"]
                break
            if etiq:
                r0, qui = rin, None
                for _ in range(300):
                    pts_v = []
                    for (ax, ay), (bx, by) in TR.strokes(rin, c.val.spec):
                        n_ = max(1, int(math.hypot(bx - ax, by - ay) / 1.5))
                        pts_v += [(ax + (bx - ax) * t / n_, ay + (by - ay) * t / n_) for t in range(n_ + 1)]
                    pts_v = [(x, y) for x, y in pts_v if math.hypot(x, y) > plancher]
                    pres = [i for x, y, rr, i in etiq for px, py in pts_v if math.hypot(px - x, py - y) < rr]
                    if not pres:
                        break
                    qui = pres[0]
                    rin += 1.0
                else:                              # un trait qui descend droit sur le satellite : grandir n'y change rien (RG-28)
                    rin = r0
                if rin > r0:
                    if rin > r0 + ETIQUETTE_CHERE:       # RG-25, RG-28 : l'anneau grandirait beaucoup pour elle : au tour suivant, le nom passe en bandeau
                        self.m.bandeaux_voulus |= {i for x, y, rr, i in etiq}
                    c.tailles.append((round(rin, 1), f"RT-03 bis : ses formes passent hors de l'étiquette du satellite « {qui} » d'un anneau intérieur"))
        # les derniers agrandissements ont pu ramener un côté au ras de l'anneau intérieur : il y semblerait collé
        for kind, arg, rot in c.val.spec:
            if kind == "poly" and k > 0 and abs(rin * math.cos(math.pi / arg) - prec) < 2.0:
                rin = g(c, rin, (prec + 8.0) / math.cos(math.pi / arg), "ses côtés ne longent pas le cercle intérieur (8 au moins entre eux)")
        # de même pour le tracé d'une étiquette (ses mots débordent, prec passe au-delà d'eux), et pour deux côtés parallèles de deux
        # anneaux, qui se liraient comme une seule ligne
        for _ in range(4):
            bouge = None
            for kind, arg, rot in c.val.spec if k > 0 else ():
                if kind != "poly":
                    continue
                ca = math.cos(math.pi / arg)
                if abs(rin * ca - c._interieur) < 3.0:
                    bouge = ((c._interieur + 8.0) / ca, "ses côtés ne longent pas le cercle intérieur (8 au moins entre eux)")
                for a_ in self.anneaux[:k]:
                    c2 = a_.get("cercle")
                    for kind2, arg2, rot2 in (c2.val.spec if c2 is not None and not c2.vide else ()):
                        if kind2 != "poly" or bouge:
                            continue
                        d2 = a_["rin"] * math.cos(math.pi / arg2)
                        if abs(rin * ca - d2) < 3.0 and any(ecart(rot + 180 / arg + 360 * i_ / arg, rot2 + 180 / arg2 + 360 * j_ / arg2) < 1
                                                            for i_ in range(arg) for j_ in range(arg2)):
                            bouge = ((d2 + 6.0) / ca, f"un de ses côtés ne se confond pas avec un côté de « {c2.id} » (6 au moins entre eux)")
            if not bouge:
                break
            rin = g(c, rin, *bouge)
        # RS-06 : un satellite d'un anneau intérieur recouvre franchement le tracé de cet anneau, ou s'arrête à BLANC_TANGENT de lui :
        # tangents, les deux traits se confondraient (relecture du 24 décembre)
        if not c.vide and dessus:
            rad_ = self.radiaux_visibles(c)        # une branche ou une pointe juste au-dessus du satellite : on en voit 9 au moins, ou rien
            for _ in range(12):
                bouge = 0.0
                for x, y, rr, qui in dessus:
                    loin = math.hypot(x, y) + rr - 2.5                    # le bord du satellite, sans son papier
                    d_ = math.hypot(x, y)
                    miette = any(ecart(angle_de(x, y), a_) < 90 and d_ * math.sin(math.radians(ecart(angle_de(x, y), a_))) < 0.5 * rr for a_ in rad_)
                    for n_, trace in enumerate((rin,) if c.etiquette else (rin, rin + bande)):
                        blanc_ = 9.0 if miette and n_ == 0 else BLANC_TANGENT
                        if loin - 5.0 - max(0.0, mots_bord.get((x, y), 0.0)) < trace < loin + blanc_ - 0.01 and loin + blanc_ - trace > bouge:
                            bouge, nom = loin + blanc_ - trace, qui
                if not bouge:
                    break
                rin = g(c, rin, rin + bouge, f"RS-06 : son tracé ne se confond pas avec le bord du satellite « {nom} » d'un anneau intérieur")
        # de même pour un côté de ses polygones : tangent au bord d'un satellite, il se confondrait avec lui sur une bonne longueur
        if dessus and any(kind == "poly" for kind, _, _ in c.val.spec):
            polys = [s_ for s_ in c.val.spec if s_[0] == "poly"]

            def tangent(ray):
                for (ax, ay), (bx, by) in TR.strokes(ray, polys):
                    l2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1.0
                    for x, y, rr, qui in dessus:
                        u = min(1.0, max(0.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l2))
                        px, py = ax + u * (bx - ax), ay + u * (by - ay)
                        if math.hypot(px, py) > prec and -2.0 < math.hypot(px - x, py - y) - (rr - 2.5) < BLANC_TANGENT - 0.5:
                            return qui
                return None
            nom = tangent(rin)
            if nom:
                for plus in range(1, 21):
                    if tangent(rin + plus) is None and not any(
                            math.hypot(x, y) + rr - 4.5 < tr_ < math.hypot(x, y) + rr - 2.5 + BLANC_TANGENT - 0.01
                            for x, y, rr, _ in dessus for tr_ in ((rin + plus,) if c.etiquette else (rin + plus, rin + plus + bande))):
                        rin = g(c, rin, rin + plus, f"RS-06 : un côté de sa forme ne se confond pas avec le bord du satellite « {nom} » d'un anneau intérieur")
                        break
        return rin

    @staticmethod
    def radiaux_visibles(c):
        """Les traits de c qui courent vers le centre, sauf là où ses angles complets les recouvrent (au nord et au sud, puis à
        l'est et à l'ouest, RA-08) : un bout sous un bandeau ne se voit pas."""
        couverts = ([90.0, 270.0] + ([0.0, 180.0] if len(c.val.complets) >= 2 else [])) if c.val.complets else []
        return [t for t in Pile.radiaux(c) if all(ecart(t, x) > 20 for x in couverts)]

    @staticmethod
    def radiaux(c):
        """Les angles où un trait des formes de c court vers le centre : les bouts du trait et de la croix, les sommets des
        polygones."""
        out = []
        for kind, arg, rot in c.val.spec:
            if kind == "line":
                out += [rot % 360, (rot + 180) % 360]
            elif kind == "cross":
                out += [(rot + 90 * j) % 360 for j in range(4)]
            elif kind == "poly":
                out += [(rot + 360 * j / arg) % 360 for j in range(arg)]
        return out

    @staticmethod
    def forme_illisible(c, r, disques, cx=0.0, cy=0.0):
        """RG-24 précisée (22 décembre) : « un satellite cache toujours plus ou moins un sommet : ce n'est pas une raison de
        grandir tant que la forme du dessous reste lisible ». Critère validé par l'utilisateur (22 décembre, 13 h 15) : une forme
        se reconnaît d'après ses pointes et ses côtés visibles : la moitié de ses pointes au moins se voient ou se devinent
        (arrondi au-dessus : 1 bout sur 2 pour un trait, 2 sur 3 pour un triangle, 2 sur 4, 3 sur 5, 4 sur 7, 5 sur 9). Une pointe
        est cachée quand le sommet est sous un disque, ou ses deux côtés sur L_POINTE depuis lui ; elle se devine, et ne compte
        pas comme perdue, quand ses deux côtés se voient : PART_COTE de leur longueur au moins, hors des disques et hors du
        papier de l'anneau intérieur (pour un trait ou une croix, la branche). Rend l'id du disque qui cache une pointe perdue
        d'une forme qui ne se reconnaît plus, sinon None."""
        pointes = c.sommets_polygones(r, cx, cy)
        if not pointes or not disques:
            return None
        par_forme = {}
        dedans = getattr(c, "_interieur", 0.0)
        # RL-04 : le lien entre deux satellites liés (ouest et est) couvre le milieu d'un trait ou d'une croix qu'il coupe
        lien = LARGEUR_LIEN / 2 + EP_S if c.paires_liees and any(k_ in ("line", "cross") for k_, _, _ in c.val.spec) else 0.0

        def cote_se_voit(vx, vy, wx, wy):
            vus = 0
            for k_ in range(NB_COTE):
                t_ = (k_ + 0.5) / NB_COTE
                x_, y_ = vx + (wx - vx) * t_, vy + (wy - vy) * t_
                if math.hypot(x_ - cx, y_ - cy) >= dedans and abs(y_ - cy) >= lien and not any(math.hypot(x_ - x, y_ - y) < rr for x, y, rr, _q in disques):
                    vus += 1
            return vus >= PART_COTE * NB_COTE
        for (a, vx, vy, d1, d2), (i, n), cotes in zip(pointes, c.formes_des_pointes(), c.cotes_des_pointes(r, cx, cy)):
            qui = None
            for x, y, rr, q in disques:
                if math.hypot(vx - x, vy - y) < rr + 0.5:
                    qui = q
                    break
                cote1 = G.dist_point_segment(x, y, vx, vy, vx + d1[0] * L_POINTE, vy + d1[1] * L_POINTE) < rr
                cote2 = G.dist_point_segment(x, y, vx, vy, vx + d2[0] * L_POINTE, vy + d2[1] * L_POINTE) < rr
                if cote1 and cote2:
                    qui = q
                    break
            f = par_forme.setdefault(i, [n, 0, None])
            if qui is not None and all(cote_se_voit(vx, vy, wx, wy) for wx, wy in cotes):
                qui = None                                  # le sommet est caché, mais ses deux côtés se voient : on le devine
            if qui is not None:
                f[1] += 1
                f[2] = f[2] or qui
        for n, caches, qui in par_forme.values():
            if n - caches < pointes_requises(n):
                return qui
        return None

    @staticmethod
    def pointe_cachee(c, r, disques, cx=0.0, cy=0.0, sauf_angles=()):
        """L'id du premier disque qui cache la pointe d'un polygone de c (au rayon r) : le sommet, ou ses deux côtés sur
        L_POINTE depuis le sommet (RG-24). None si toutes les pointes se voient."""
        for a, vx, vy, d1, d2 in c.sommets_polygones(r, cx, cy):
            if any(ecart(a, s) < 1.0 for s in sauf_angles):
                continue
            for x, y, rr, qui in disques:
                if math.hypot(vx - x, vy - y) < rr + 0.5:
                    return qui
                cote1 = G.dist_point_segment(x, y, vx, vy, vx + d1[0] * L_POINTE, vy + d1[1] * L_POINTE) < rr
                cote2 = G.dist_point_segment(x, y, vx, vy, vx + d2[0] * L_POINTE, vy + d2[1] * L_POINTE) < rr
                if cote1 and cote2:
                    return qui
        return None

    def angles_poses(self, c):
        """Les angles des satellites et symboles de c tels qu'ils ont été posés au tour d'avant ; au premier tour, ceux du motif."""
        v = self.m.angles_connus.get(c.id)
        return v if v and len(v) == len(c.satellites) + len(c.symboles) else self.motif(c)

    def disques_de(self, s, x, y):
        """RS-06, RG-28 : ce qu'un satellite (ou un symbole) posé en (x, y) cache vraiment : son cercle, puis chacun de ses propres
        satellites à sa place ; jamais le grand rond qui les contiendrait tous."""
        if isinstance(s, str):
            return [(x, y, R_SYMBOLE + 2.5)]
        self.rayon_sat(s)
        if isinstance(s, Pile):
            out = [(x, y, s.r_pile + 2.5)]
            for a in s.anneaux:
                q = a.get("cercle")
                if q is not None:
                    for k, ang in zip(list(q.satellites) + list(q.symboles), s.angles_poses(q)):
                        out += s.disques_de(k, *G.pt_math(x, y, a["rmid"], ang))
            return out
        out = [(x, y, max(s.r_out, s.r_texte + (4.0 if s.etiquette else 0.0)) + 2.5)]      # une étiquette : la pièce de papier sous son mot
        for k, ang in zip(list(s.satellites) + list(s.symboles), self.angles_poses(s)):
            out += self.disques_de(k, *G.pt_math(x, y, s.r_base + s.trace(), ang))
        return out

    def rayon_sat(self, s):
        """L'encombrement d'un satellite autour de son centre ; on fixe en passant ses rayons (RS-06 : il prend la taille
        qu'il lui faut pour que sa forme, ses mots et ses arcs se lisent)."""
        if isinstance(s, Pile):
            if not hasattr(s, "r_total"):
                s.mesurer()
            return s.r_total
        if getattr(s, "_foot", None) is not None:
            return s._foot
        r = self.rayon_propre(s)
        j = self.jumeau(s)
        if j is not None:                                    # RG-04, RG-07 : deux satellites liés se font face, à la même taille
            r = self.grandir(s, r, self.rayon_propre(j), f"RG-04, RG-07 : la taille de « {j.id} », qui lui fait face et lui est lié")
        bande = s.bande()
        s.r_base = r
        s.r_out = r + bande
        s.r_texte = r + s.epaisseur_texte()
        kids = max([self.rayon_sat(k) for k in s.satellites] + [R_SYMBOLE + 2.5 if s.symboles else 0] + [0])
        s._foot = max(s.r_out, s.r_texte) + 2.5
        if kids:
            s._foot = max(s._foot, r + s.trace() + kids)
        return s._foot

    def jumeau(self, s):
        """Le satellite lié à s, qui lui fait face à l'est ou à l'ouest (« moins » et « plus »), s'il est de taille semblable :
        moins de 22 % d'écart, le critère de RG-07. Sinon None : chacun garde la sienne."""
        c = s.porteur
        if c is None:
            return None
        for a, b in getattr(c, "paires_liees", []):
            if s.id in (a, b):
                j = next((x for x in c.satellites if isinstance(x, Cercle) and x.id == (b if s.id == a else a)), None)
                if j is None or j.etiquette != s.etiquette:
                    return None
                r1, r2 = sorted((self.rayon_propre(s) + s.bande(), self.rayon_propre(j) + j.bande()))
                return j if r2 < r1 * SEMBLABLE else None
        return None

    def rayon_propre(self, s):
        """Le rayon intérieur dont un satellite simple a besoin pour lui-même (RS-06), et ce qui l'a fixé."""
        if getattr(s, "_r_propre", None) is not None:
            return s._r_propre
        for _ in range(2):                                   # deux fois si l'étiquette passe en bandeau (RG-25)
            etait = s.etiquette
            garde = list(s.tailles) if (not etait and s.en_bandeau) else []
            s.tailles = []
            r = self.grandir(s, 0.0, s.rayon_formes_lisible("satellite") + s.retrait(), "RS-06 : ses formes se lisent (taille de référence d'un satellite)")
            r = self.grandir(s, r, s.rayon_etoile() + s.retrait(), "RG-28 : les pointes de son étoile se lisent")
            r = self.grandir(s, r, s.rayon_angles() + s.retrait(), "RA-05 : ses arcs descendent au plus à 0,60 du rayon d'un satellite (un bandeau, à 0,42)")
            r = self.rayon_lisible(s, "satellite", r)
            s.tailles = [x for x in garde if x[1].startswith("RG-25")] + s.tailles
            if not (etait and not s.etiquette):
                break
        s._r_propre = r
        return r

    def rayon_orbite(self, x):
        if isinstance(x, Pile):
            return x.r_total
        for _ in range(2):
            etait = x.etiquette
            garde = list(x.tailles) if (not etait and x.en_bandeau) else []
            x.tailles = []
            r = self.grandir(x, 0.0, x.rayon_formes_lisible("orbite"), "RS-06 : ses formes se lisent (creux d'un polygone, formes distinctes)")
            r = self.grandir(x, r, x.rayon_etoile(), "RG-28 : les pointes de son étoile se lisent")
            r = self.grandir(x, r, x.rayon_angles(), "RA-05 : ses arcs et bandeaux descendent au plus à 0,42 du rayon")
            r = self.rayon_lisible(x, "orbite", r)
            x.tailles = [t for t in garde if t[1].startswith("RG-25")] + x.tailles
            if not (etait and not x.etiquette):
                break
        bande = x.bande()
        x.r_formes = r
        x.r_bande = bande
        kids = max([self.rayon_sat(s) for s in x.satellites] + [R_SYMBOLE + 2.5 if x.symboles else 0] + [0])
        x.r_tout = max(r + bande, r + x.epaisseur_texte(), r + x.trace() + kids if kids else 0.0)
        return r + bande

    def sommets_a_eviter(self, c):
        """RG-24 : les angles des sommets que les satellites de c ne doivent pas couvrir : ceux de ses polygones et ceux de
        l'anneau suivant de la pile (le cercle du dessous)."""
        out = [a for a, *_ in c.sommets_polygones(1.0)]
        ks = [k for k, a in enumerate(self.anneaux) if a.get("cercle") is c]
        if ks:
            for a in self.anneaux[ks[0] + 1:]:
                if a.get("cercle") is not None:
                    out += [x for x, *_ in a["cercle"].sommets_polygones(1.0)]
                    break
        return out

    def motif(self, c):
        """Les angles où se poseront les satellites et les symboles de ce cercle, dans l'ordre satellites puis symboles
        (même règle que le placement, RG-24 compris ; sans le choix fin qui dépend du vrai tracé)."""
        cle = id(c)
        if cle not in self.m._cache_motif:
            self.m._cache_motif[cle] = angles_satellites(c, [self.rayon_sat(s) for s in c.satellites], None, sommets=self.sommets_a_eviter(c),
                                                         eviter=self.voisins_rg30(c), dehors=self.dehors(c))
        return self.m._cache_motif[cle]

    def dehors(self, c):
        """L'angle où c, s'il est un satellite, est posé sur son porteur (au tour d'avant, tant qu'il n'est pas placé)."""
        if c.porteur is None:
            return None
        if getattr(c, "angle", None) is not None:
            return c.angle
        v = self.m.angles_connus.get(c.porteur.id)
        i = next((i for i, s in enumerate(c.porteur.satellites) if s is c), None)
        return v[i] if v and i is not None and i < len(v) else None

    def voisins_rg30(self, c):
        """RG-30 : les angles des satellites et symboles de l'anneau voisin extérieur (le suivant de la pile), quand il en porte :
        les satellites de c vont de préférence à l'opposé, pour que leurs places se superposent (la pile est plus petite)."""
        ks = [k for k, a in enumerate(self.anneaux) if a.get("cercle") is c]
        if not ks or ks[0] + 1 >= len(self.anneaux):
            return ()
        v = self.anneaux[ks[0] + 1].get("cercle")
        if v is None or not (v.satellites or v.symboles):
            return ()
        return tuple(self.motif(v))

    @staticmethod
    def ecarter(ux, uy, dx, dy, lim):
        """Le plus petit rayon au-delà duquel |rayon · u + d| reste d'au moins lim (0 si c'est toujours vrai)."""
        a, b, c_ = ux * ux + uy * uy, ux * dx + uy * dy, dx * dx + dy * dy - lim * lim
        delta = b * b - a * c_
        return max(0.0, (-b + math.sqrt(delta)) / a) if a > 1e-9 and delta > 0 else 0.0

    def rmid_min(self, c):
        """Le rayon où les satellites de ce cercle tiennent sans se toucher (et, pour un lien « égaux », avec la place de ses deux mots)."""
        angs = self.motif(c)
        rs = [self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
        need = 0.0
        ds = [self.disques_de(s, 0.0, 0.0) for s in list(c.satellites) + list(c.symboles)]
        us = [G.pt_math(0.0, 0.0, 1.0, a) for a in angs]
        for i in range(len(angs)):
            for j in range(i + 1, len(angs)):
                ex, ey = us[i][0] - us[j][0], us[i][1] - us[j][1]
                for x1, y1, r1 in ds[i]:
                    for x2, y2, r2 in ds[j]:
                        need = max(need, self.ecarter(ex, ey, x1 - x2, y1 - y2, r1 + r2 + 4))
        ids = [s.id for s in c.satellites]
        for ia, ib, w, moitie in c.liens_egaux:            # RL-07 : la place des deux mots entre les deux satellites
            if ia in ids and ib in ids:
                i, j = ids.index(ia), ids.index(ib)
                d_ = max(ecart(angs[i], angs[j]), 1)
                need = max(need, (w + rs[i] + rs[j]) / (2 * math.sin(math.radians(d_) / 2)))
                if moitie:                                  # la même place des deux côtés de la forme, quel que soit le plus gros des deux
                    need = max(need, moitie + max(rs[i], rs[j]))
        return need

    # -------------------------------------------------------------- l'évaluation d'un rayon (même disposition que la peinture)
    def sats_mesure(self, c, r, cx=0.0, cy=0.0):
        """Les satellites et symboles de c au rayon r (cercle intérieur), pour la mesure : (angle, x, y, rayon, genre)."""
        angs = self.motif(c)
        genres = ["satellite complexe" if isinstance(s, Pile) else "satellite" for s in c.satellites] + ["symbole"] * len(c.symboles)
        rm = r + c.trace()
        out, plus = [], []
        for a, gg, s in zip(angs, genres, list(c.satellites) + list(c.symboles)):
            ds = self.disques_de(s, *G.pt_math(cx, cy, rm, a))
            out.append((a, ds[0][0], ds[0][1], ds[0][2] + 0.5, gg))
            plus += [(angle_de(x - cx, y - cy), x, y, rr + 0.5, "obstacle voisin") for x, y, rr in ds[1:]]
        out += plus
        # les satellites des anneaux intérieurs qui avancent jusqu'à son annotation comptent aussi (RG-22)
        r_lo, r_hi = self.anneau_texte(c, r, r + c.bande())
        prof = max(c.profondeur_angles()) + 1
        for a, x, y, rr, gg in getattr(c, "_voisins", []):
            dd = math.hypot(x, y)
            if dd + rr >= r_lo - 1 and dd - rr <= r_hi + 1:
                out.append((a, cx + x, cy + y, rr, gg))
            elif dd + rr >= r - prof and dd - rr <= r_hi + 1:       # il n'atteint que ses arcs ou ses bandeaux, à l'intérieur
                out.append((a, cx + x, cy + y, rr, "obstacle voisin"))
        return out

    def structs_connus(self, c, r_lo, r_hi):
        """Les traits et liens qu'un tour précédent a vus traverser c (RG-22), pour la mesure : angles et points."""
        structs, pts = [], []
        # ce qu'une étiquette croise (ses propres formes, le trait de son porteur) n'existe plus quand elle passe en bandeau (RG-25) :
        # l'écriture en bandeau ne connaît que les traits vus en bandeau
        vus = self.m.traits_connus.get((c.id, False), [])
        if c.etiquette:
            vus = sorted(set(vus) | set(self.m.traits_connus.get((c.id, True), [])))
        for a, hw, gg in vus:
            structs.append((a, hw, gg))
            for k in range(int(max(0.0, r_lo - 6)), int(r_hi + 7)):
                x, y = G.pt_math(0.0, 0.0, k, a)
                pts.append((x, y, hw))
        return structs, pts

    def evaluer(self, c, r, sorte):
        """Ce que donne le cercle c au rayon r (cercle intérieur), sans rien peindre, par la même disposition que la
        peinture. Chaque nombre est ce qui manque (0 : rien ne manque), dans l'ordre de NOMS_MANQUES."""
        cle = (id(c), round(r, 2), sorte, c.etiquette, getattr(c, "_sans_copie", False), getattr(c, "_exc_dessus", False))
        if cle in self.m._cache_eval:
            return self.m._cache_eval[cle]
        rf = r - c.retrait() if sorte == "satellite" else r
        band = c.bande()
        sats = self.sats_mesure(c, r)
        r_lo, r_hi = self.anneau_texte(c, r, r + band)
        structs, pts = self.structs_connus(c, r_lo, r_hi)
        d = self.disposer(c, 0.0, 0.0, r, r + band, rf, sats, structs, pts)
        res = self.manques(c, d, rf, sats)
        self.m._cache_eval[cle] = res
        self.m._cache_copies[cle] = (len(d.copies), getattr(d, "toutes", None) or 0)
        return res

    NOMS_MANQUES = ("son annotation trouve une place sur un emplacement de la base, avec les copies que veulent ses espaces libres (RG-27)",
                    "ses angles complets ont une paire d'emplacements",
                    "ses bandeaux d'angle complet tiennent sans se toucher (RA-06)",
                    "chaque forme garde au moins un arc lisible (RA-05)",
                    "l'arc de son exception est entier et fermé (RG-28)",
                    "chacune de ses formes se reconnaît sous ses satellites : la moitié de ses pointes au moins se voient, ou se devinent par leurs côtés (RG-24)",
                    "son trait, qui s'interrompt pour ses mots, reste tracé sur la moitié de son tour (RT-01, RG-28)")

    def manques(self, c, d, rf, sats, cx=0.0, cy=0.0):
        u = unites(c.mots)
        # RG-21, RG-12 : une base plus fine que celle de ses éléments, pour la seule annotation, se lit comme un décalage : on agrandit
        # le cercle plutôt (comparé à un très grand cercle, où la base simple a sa place si elle peut l'avoir)
        texte = 1 if (u and not c.vide and (not d.copies or not getattr(d, "base_simple", True))) else 0
        if u and c.vide and c.place == "satellite" and not d.copies:
            texte = 1                                 # RT-04, RG-28 : un satellite vide n'a que ses mots pour se lire : il grandit pour eux
        # RG-27 : toutes les copies que veulent ses espaces libres (deux copies et un satellite font une base 3) ; comparé à un très
        # grand cercle, où elles tiennent si elles peuvent tenir
        if u and not c.vide and c.place != "satellite" and d.copies and getattr(d, "voulues", None) and not getattr(c, "_sans_copie", False):
            texte += max(0, d.voulues - len(d.copies))          # (seulement le très grand espace d'un élément seul)
        # RG-27 : un élément seul et ses deux copies font une base 3 « également répartie » : à ECART_CENTRE près, sinon le cercle
        # grandit (comparé à un très grand cercle) ; ailleurs, une copie qui ne peut pas être centrée ne fait pas grandir le cercle
        if u and not c.vide and c.place != "satellite" and d.copies and getattr(d, "voulues", None) \
                and getattr(d, "ecart", 0.0) > ECART_CENTRE + 0.01 and not getattr(c, "_sans_copie", False):
            texte += 1
        bd_ko = sum(1 for bd in d.bandeaux if not bd["tient"])
        for i in range(len(d.bandeaux)):
            for j in range(i + 1, len(d.bandeaux)):
                a, b = d.bandeaux[i], d.bandeaux[j]
                if math.hypot(a["p"][0] - b["p"][0], a["p"][1] - b["p"][1]) < a["rho2"] + b["rho2"] + 2:
                    bd_ko += 1
        perdues = 0
        for i in {a["i"] for a in d.arcs}:
            if i == c.val.i_exception:
                continue                  # compté à part, plus bas : il doit être entier et fermé
            raisons_ = [a["raison"] for a in d.arcs if a["i"] == i]
            # RS-06 (24 décembre) : un satellite d'un anneau intérieur ne cache pas un mot : l'arc garde au moins une place
            if None not in raisons_ and ("satellite" not in raisons_ or any(gg in ("satellite voisin", "obstacle voisin") for *_x, gg in sats)):
                perdues += 1
        # RG-16 : « si on en retire un, on ne perd pas le sens » : un arc coupé par une autre forme ou par un bandeau n'est pas
        # tracé, et ne fait pas grandir le cercle tant que chaque forme garde au moins un arc (le nombre « perdues »)
        # RG-28 complétée (réponse du 22 décembre, 13 h 15) : l'arc d'une exception doit être entier et fermé : le cercle grandit pour lui
        exc = [a for a in d.arcs if a["i"] == c.val.i_exception]
        exc_coupe = 1 if exc and all(a["raison"] is not None for a in exc) else 0
        # RG-24 précisée : un satellite cache toujours plus ou moins un sommet ; on ne compte que la forme qui ne se reconnaît
        # plus. RA-08 (22 décembre) : un angle complet peut recouvrir des sommets, c'est même voulu : les bandeaux ne comptent pas
        disques = [(x, y, rr, gg) for a, x, y, rr, gg in sats]        # ce que chacun cache vraiment (disques_de)
        pointes = 1 if self.forme_illisible(c, rf, disques, cx, cy) is not None else 0
        # RL-04, RG-28 : un 1 ou un 2 se lit à ses branches : entre l'anneau intérieur et un angle complet, chacune se voit sur L_POINTE au moins
        dedans_ = getattr(c, "_interieur", 0.0)
        if dedans_ and any(ecart(b_, bd["e"]) < 1 and rf - bd["rho2"] - dedans_ < L_POINTE
                           for b_ in angles_bras(c.val.spec) for bd in d.bandeaux):
            pointes += 1
        # RT-01, RT-04, RG-28 : un cercle dont ses mots effacent plus de la moitié du trait se lit comme un cercle vide (critère de
        # Claude Code : la moitié ; partout ailleurs il en reste les deux tiers)
        efface = 0
        if u and c.etiquette and not c.vide and d.copies and c.place != "satellite":
            z = secteur_texte(cx, cy, d.rb, 90.0, u, c.ak)
            trou = z["a1"] - z["a0"] + 2 * math.degrees(TROU / max(d.rb - c.decalage(), 1.0))
            efface = 1 if len(d.copies) * trou > 180.0 else 0
        return (texte, d.manque_complets, bd_ko, perdues, exc_coupe, pointes, efface)

    def anneau_texte(self, c, rin, rout):
        """La couronne où s'écrit l'annotation de c : ce qui la traverse compte dans la répartition (RG-22)."""
        if c.etiquette:
            return rin - (MILIEU - H_HAUT) * c.ak - 1.5, rin + (H_BAS - MILIEU) * c.ak + 1.5
        if c.vide:
            rb = rin + c.decalage()
            return rb - H_BAS * c.ak - 1.5, rb - H_HAUT * c.ak + 1.5
        return rin - 1.0, rout + 1.0

    def profondeur_plan(self, c, r, sorte="anneau"):
        """Jusqu'où descendent vraiment les arcs et les bandeaux de c au rayon r (un bandeau qui partage sa place avec un
        satellite grandit, RA-09) : la mesure laisse cette place au-dessus de l'anneau intérieur."""
        if not (c.val.arcs or c.val.complets):
            return 0.0
        band = c.bande()
        sats = self.sats_mesure(c, r)
        r_lo, r_hi = self.anneau_texte(c, r, r + band)
        structs, pts = self.structs_connus(c, r_lo, r_hi)
        d = self.disposer(c, 0.0, 0.0, r, r + band, r, sats, structs, pts)
        prof = 0.0
        for z in [bd["zone"] for bd in d.bandeaux] + [a["region"] for a in d.arcs if a["raison"] is None]:
            for x, y in G.points_zone(z, 2.0):
                prof = max(prof, r - math.hypot(x, y))
        return prof + 0.6

    def rayon_couvert(self, c):
        """RG-28, RT-01 : la plus petite taille où le cercle se reconnaît encore sous ses satellites, quand ses pointes ne suffisent pas à
        le dire (critère de Claude Code). Un trait ou une croix : la moitié de sa longueur se voit. Un plein n'a que son trait de cercle :
        la moitié de son tour se voit. Pour un polygone, c'est la moitié des pointes (RG-24, NOMS_MANQUES) et rien d'autre : un satellite
        peut couvrir son centre (24 décembre ; avant, jamais, et les cercles grandissaient en chaîne)."""
        if not c.satellites or c.vide:
            return 0.0
        rs = [(s.r_pile if isinstance(s, Pile) else s.r_out) + 2.5 for s in c.satellites if self.rayon_sat(s)]
        if any(kind in ("line", "cross") for kind, _, _ in c.val.spec):
            return 0.9 * max(rs)
        return 0.75 * max(rs) if not c.val.spec else 0.0

    def rayon_lisible(self, c, sorte, depart):
        """RS-06, RA-05, RG-12, RG-26 : le plus petit rayon (à partir de « depart ») où le cercle se lit, jamais plus : son
        annotation a sa place sur un emplacement de sa base, ses angles complets une paire, ses bandeaux tiennent, ses arcs ne
        sont coupés ni par une autre forme ni par un bandeau (un arc qui cède sa place à un satellite ou à un lien ne fait pas
        grandir le cercle : RG-16), la pointe de ses polygones se voit. On compare à ce que donnerait un très grand cercle :
        ce qui reste impossible là ne fait pas grandir le cercle, et sera dit au contrôle du dessin.
        RG-25 : une étiquette que ses formes rongent passe en bandeau quand c'est plus petit que de grandir pour elle."""
        g = self.grandir
        band = c.bande()
        r = g(c, depart, self.rmid_min(c) - c.trace(), "RG-07 : ses satellites tiennent sans se toucher")
        if sorte == "anneau" and c.mots_caches and c.dessous > 0:      # RL-04 : le lien passe sous les anneaux du centre ; son mot se lit entre eux et le satellite
            r = g(c, r, c.dessous + max(c.mots_caches) + max(self.rayon_sat(s) for s in c.satellites) - c.trace(),
                  "RL-04, RG-24 : le mot de son lien se lit entre le satellite et les anneaux du centre")
        r = g(c, r, self.rayon_couvert(c) + (c.retrait() if sorte == "satellite" else 0.0), "RG-28 : la moitié de son tracé au moins se voit sous ses satellites")
        r = g(c, r, self.rayon_pour_texte(c, r), "RG-12 : son annotation ne s'enroule pas (24° par syllabe au plus)")
        if self.m.extra.get(c.id) and not c.vide:
            r = g(c, r, r + self.m.extra[c.id], "agrandi au dessin : son annotation ne trouvait pas de place")
        etiq = self.m.extra.get(("etiquette", c.id), 0.0)       # RG-25 : ce que l'étiquette demande en plus, le bandeau n'en a pas besoin
        if not (c.val.arcs or c.val.complets or unites(c.mots) or c.satellites or c.symboles):
            return r
        if c.etiquette and self.m.extra.get(("bandeau", c.id)):
            c.etiquette, c.en_bandeau = False, True
            c.tailles.append((round(r, 1), "RG-25 : étiquette passée en bandeau (sur le trait, aucun emplacement ne restait libre une fois tout posé)"))
            return self._chercher(c, sorte, self.rayon_pour_texte(c, r))
        if c.etiquette and unites(c.mots):
            n0 = len(c.tailles)
            if etiq:
                g(c, r, r + etiq, "agrandi au dessin : son annotation ne trouvait pas de place")
            r_trait = self._chercher(c, sorte, r + etiq, exige_texte=True)
            essai_trait = c.tailles[n0:]
            del c.tailles[n0:]
            c.etiquette = False
            r_b = self.rayon_pour_texte(c, r)
            r_bande = self._chercher(c, sorte, r_b)
            del c.tailles[n0:]
            c.etiquette = True
            ext_trait = None if r_trait is None else r_trait + (H_BAS - MILIEU) * c.ak + MARGE
            ext_bande = r_bande + (BAND_S if sorte == "satellite" else BAND_A)
            if ext_trait is None or ext_bande < ext_trait - 0.01:
                c.etiquette = False
                c.en_bandeau = True
                quoi = ("aucun emplacement de sa base n'est libre de ses formes, même sur un très grand cercle" if ext_trait is None else
                        f"sur le trait, il faudrait un cercle de rayon {r_trait:.0f}, bord à {ext_trait:.0f} ; en bandeau, rayon "
                        f"{r_bande:.0f}, bord à {ext_bande:.0f}")
                c.tailles.append((round(r_bande, 1), f"RG-25 : étiquette passée en bandeau ({quoi})"))
                if (c.id, quoi) not in self.m.bandeaux_etiquette:
                    self.m.bandeaux_etiquette.append((c.id, quoi))
                return r_bande
            c.tailles += essai_trait
            return r_trait
        return self._chercher(c, sorte, r)

    def _chercher(self, c, sorte, r, exige_texte=False):
        """RG-13, RG-28 : « ne se répètent que pour combler l'espace » : si la seconde copie d'une annotation demande à elle seule un cercle
        plus de COPIE_MAX fois plus grand, il n'y en a qu'une (critère de Claude Code). RG-27 : dans un satellite, un agrandissement de
        COPIE_SAT au plus qui donne une copie à chaque espace libre est pris."""
        x = self._chercher_copies(c, sorte, r, exige_texte)
        if x is None or c.vide or sorte == "anneau" or not c.satellites:
            return x
        y = x
        while y < x + 8.0 and self.mordue(c, y, sorte):
            y += 0.5
        if y < x + 8.0 and y > x:
            c.tailles.append((round(y, 1), "RG-24 : le papier d'un satellite ne ronge aucun trait de sa forme (couvert franchement, ou pas du tout)"))
            x = y
        n = self.arcs_voles(c, x, sorte)
        if n:
            for k in range(1, 17):
                y = x + 0.5 * k
                if not self.arcs_voles(c, y, sorte) and not self.mordue(c, y, sorte):
                    c.tailles.append((round(y, 1), "RA-02, RA-05 : un satellite voisin ne prend pas la place de l'arc d'un angle où il n'est pas posé"))
                    return y
        return x

    def arcs_voles(self, c, r, sorte):
        """Combien d'arcs d'angle (RA-02) un satellite retire sans être posé sur leur angle (RG-16 ne retire que l'arc de l'angle où
        se pose un satellite)."""
        if not c.val.arcs or c.vide:
            return 0
        rf = r - c.retrait() if sorte == "satellite" else r
        sats = self.sats_mesure(c, r)
        arcs = c.plan_arcs(0.0, 0.0, rf, [(x, y, rr) for _a, x, y, rr, _g in sats])
        return sum(1 for a in arcs if a["raison"] == "satellite"
                   and not any(math.hypot(a["v"][0] - x, a["v"][1] - y) < rr for _a, x, y, rr, _g in sats))

    def mordue(self, c, r, sorte):
        """Le papier d'un satellite de c longe-t-il un trait de sa forme sur 5 unités ou plus, à moins de 0,8 de son bord ? Le trait en
        sortirait aminci, comme une tache (relecture du paquet P001)."""
        rf = r - c.retrait() if sorte == "satellite" else r
        disques = []
        for (a, x, y, rr, gg), s in zip(self.sats_mesure(c, r), c.satellites):
            if isinstance(s, Pile):
                disques.append((x, y, s.r_pile + 2.5))
            else:                                        # une étiquette a en plus une pièce de papier sous chaque copie de son mot
                disques.append((x, y, s.r_out + 2.5))
                if s.etiquette and unites(s.mots):
                    disques.append((x, y, s.r_base + (MILIEU - H_HAUT) * s.ak + 1.5))
        for (x1, y1), (x2, y2) in TR.strokes(rf, c.val.spec):
            L = math.hypot(x2 - x1, y2 - y1)
            n = max(2, int(L / 0.5))
            for x, y, rr in disques:
                suite = 0
                for j in range(n + 1):
                    d = rr - math.hypot(x1 + (x2 - x1) * j / n - x, y1 + (y2 - y1) * j / n - y)
                    suite = suite + 1 if abs(d) < 0.8 else 0
                    if suite * L / n >= 5.0:
                        return True
        return False

    def _chercher_copies(self, c, sorte, r, exige_texte=False):
        c._sans_copie = False
        n0 = len(c.tailles)
        x = self._chercher_rayon(c, sorte, r, exige_texte)
        if x is None:
            return None
        if sorte != "satellite" and not c.vide and x > COPIE_MAX * r + 0.01:
            essai = c.tailles[n0:]
            c._sans_copie = True
            x2 = self._chercher_rayon(c, sorte, r, exige_texte)
            if x2 is not None and x2 * COPIE_MAX < x:
                del c.tailles[n0:n0 + len(essai)]
                c.tailles.append((round(x2, 1), f"RG-13, RG-28 : son annotation n'est écrite qu'une fois ; une seconde copie demanderait un cercle de {x:.0f}"))
                return x2
            c._sans_copie = False
            c.tailles[n0:] = essai
        if sorte == "satellite" and not c.vide and unites(c.mots):
            def copies(y):
                e = self.evaluer(c, y, sorte)
                return e, self.m._cache_copies[(id(c), round(y, 2), sorte, c.etiquette, c._sans_copie, getattr(c, "_exc_dessus", False))]
            e0, (k0, tous) = copies(x)
            if k0 and k0 < min(tous, 2):
                y = x
                while y < x * COPIE_SAT:
                    y += 0.5
                    e1, (k1, tous1) = copies(y)
                    if k1 >= min(tous1, 2) and all(a <= b for a, b in zip(e1, e0)):
                        c.tailles.append((round(y, 1), "RG-27 : chaque espace libre reçoit sa copie"))
                        return y
        return x

    def _chercher_rayon(self, c, sorte, r, exige_texte=False):
        rmax = max(r * 3 + 60, 260.0, 2.5 * max([self.rayon_sat(s) for s in c.satellites] + [0.0]))
        # RG-28 : « le cercle grandit pour lui » : l'arc d'une exception est entier et fermé. Il grandit jusqu'à la taille que l'utilisateur
        # a validée (Doigt de mort, 190) ; au-delà il serait énorme et vide (24 décembre) : l'arc passe alors sur les autres formes
        if c.val.i_exception >= 0 and not getattr(c, "_exc_dessus", False) and self.evaluer(c, max(r, R_EXCEPTION), sorte)[4]:
            c._exc_dessus = True
        cible = self.evaluer(c, rmax, sorte)
        if exige_texte and cible[0]:
            return None
        x, avant = r, None
        while x < rmax:
            e = self.evaluer(c, x, sorte)
            if all(a <= b for a, b in zip(e, cible)):
                if avant is not None and x > r + 0.01:
                    i = next(i for i, (a, b) in enumerate(zip(avant, cible)) if a > b)
                    c.tailles.append((round(x, 1), "RS-06, RG-26 : " + self.NOMS_MANQUES[i]))
                return x
            avant = e
            x = x * 1.03 + 0.5
        c.tailles.append((round(rmax, 1), "RS-06, RG-26 : aucun rayon plus petit ne le rend lisible (plafond de la recherche)"))
        return rmax

    def rayon_pour_texte(self, c, r):
        """RG-12 : si le texte est long, on agrandit l'anneau ; et un mot ne s'enroule pas autour d'un trop petit cercle
        (une syllabe tourne de 24° au plus, l'annotation fait trois quarts du tour au plus)."""
        u = unites(c.mots)
        if not u:
            return r
        for _ in range(600):
            if texte_tient(u, c.ak, r + c.decalage()):
                return r
            r += 1
        return r

    # -------------------------------------------------------------- la disposition (RG-21 à RG-23)
    def disposer(self, c, cx, cy, rin, rout, rf, sats, structs, pts_struct, pts_liens=()):
        """La disposition de tout ce qui se pose autour du cercle c, sur une base (RG-21) :
          - les satellites et les symboles (déjà placés, RG-06, RG-07, RG-24) et les traits et liens qui traversent son
            annotation (RG-22) sont des éléments fixes : la base doit les porter ;
          - puis les angles complets prennent leur paire d'emplacements (RA-08, RA-18) ;
          - puis les copies de l'annotation prennent les emplacements libres de la première couche de la base qui en a, en
            groupe symétrique par rapport à l'axe vertical (RG-23) ; quand une place est prise, tout le groupe change.
        sats : (angle, x, y, rayon, genre) ; structs : (angle, demi-largeur, genre) ; pts_struct : points (x, y, rayon)."""
        if c.vide:
            return self.disposer_vide(c, cx, cy, rin, None, None, sats, pts_struct)
        u = unites(c.mots)
        fixes = [(a, gg) for a, x, y, rr, gg in sats if gg != "obstacle voisin"] + [(a, gg) for a, hw, gg in structs]
        cands = B.bases_possibles([a for a, gg in fixes])
        hors, secours = [], []
        if not cands:
            cands = [4]
            hors = [(a, gg) for a, gg in fixes if not B.sur(a, B.emplacements(4))]
            # si la base 4 est pleine (quatre satellites et quatre symboles), une base plus fine qui porte tout ce qui est sur la 4
            secours = [b for b in B.bases_possibles([a for a, gg in fixes if B.sur(a, B.emplacements(4))]) if b != 4]
            if any(not any(ecart(a, e) < B.TOL for a, gg in fixes) for e in B.emplacements(4)):
                secours = []
        interieur = c.etiquette or bool(c.val.complets)
        fb = [arg for kind, arg, rot in c.val.spec if kind == "poly"]
        # RG-21 : la base 4, puis la base 3 ; une autre base seulement si ce qu'il y a à poser l'exige (les éléments fixes) ou si
        # les formes l'appellent (l'écriture intérieure d'une étiquette ou d'un angle complet passe entre les sommets du polygone)
        simples = [b for b in cands if b in (4, 3)]
        if interieur and fb:                     # la base du polygone, après les bases 4 et 3 : ses copies tombent entre les sommets
            ordre = simples + [b for b in cands if b in fb and b not in simples]
        else:
            ordre = simples
        ordre = ordre or list(cands)
        disques = [(x, y, rr) for a, x, y, rr, gg in sats]
        # RG-27 : l'étendue de chaque élément (demi-largeur en degrés, sur la ligne de base de l'annotation) : les copies se centrent
        # entre leurs bords
        rb = max(rin + c.decalage(), 1.0)
        etendues = ([(a, math.degrees(math.asin(min(1.0, rr / rb)))) for a, x, y, rr, gg in sats if gg != "obstacle voisin"]
                    + [(a, math.degrees(hw / rb)) for a, hw, gg in structs])
        # RG-21 : « si le nombre d'éléments répond mal à ces deux bases, on en crée une autre » : les autres bases ne sont
        # essayées que si les premières laissent un élément sans place, ou si leurs copies tombent loin du centre de leur espace
        # libre (RG-27 : « on compte les copies avec les éléments pour choisir la base »)
        reste = [b for b in cands if b not in ordre]
        res = []

        def plein(d_):
            # chaque espace libre a sa copie (ou il n'y a rien à poser)
            return not getattr(d_, "toutes", None) or len(d_.copies) >= d_.toutes
        for rang, b in enumerate(ordre + reste + secours):
            if rang >= len(ordre) + 6 or (b in secours and min(r[0] for r in res)[0] == 0):
                break
            if rang >= len(ordre) and res:
                p0 = min(r[0] for r in res)
                if p0[0] == 0 and p0[1] == 0 and any(r[1] <= ECART_CENTRE and plein(r[3]) for r in res if r[0] == p0):
                    break
            d = self._disposer_base(c, b, cx, cy, rin, rout, rf, u, fixes, disques, pts_struct, pts_liens, etendues,
                                    [(x, y, rr) for a, x, y, rr, gg in sats if gg in ("satellite voisin", "obstacle voisin")] if c.place != "satellite" else ())
            d.hors_base = hors
            # une forme dont aucun arc ne se lit perd son annotation (RA-05) : la base qui l'évite passe avant
            perdues = sum(1 for i in {a["i"] for a in d.arcs} if all(a["raison"] is not None for a in d.arcs if a["i"] == i))
            prim = (d.manque_complets + (1 if (u and not d.copies) else 0), perdues)
            if c.etiquette:                      # RG-14 : l'étiquette se répète autour du cercle
                prim += (-min(len(d.copies), 2),)
            res.append((prim, d.ecart, rang, d))
            if not c.etiquette and prim[0] == 0 and prim[1] == 0 and d.ecart <= ECART_CENTRE and plein(d):
                break
        p0 = min(r[0] for r in res)
        bons = [r for r in res if r[0] == p0]
        if len(c.val.complets) == 1:             # RA-08 : un angle complet seul va sur un axe, sinon sur une diagonale, avant toute autre place
            for pas in (90.0, 45.0):
                droits = [r for r in bons if r[3].bandeaux and all(min(bd["e"] % pas, pas - bd["e"] % pas) < 1 for bd in r[3].bandeaux)]
                if droits:
                    bons = droits
                    break
        # RG-27 : une copie par espace : la base qui en pose le plus, ses copies centrées à 15° près ; puis la mieux centrée
        proches = [r for r in bons if r[1] <= 15.0]
        if proches:
            nmax = max(len(r[3].copies) for r in proches)
            bons = [r for r in proches if len(r[3].copies) == nmax]
        e0 = min(r[1] for r in bons)
        # la base la plus simple dont les copies sont centrées à ECART_CENTRE près de ce que permet la meilleure
        choisi = min([r for r in bons if r[1] <= e0 + ECART_CENTRE], key=lambda r: (r[2], -len(r[3].copies)))
        if not c.etiquette and choisi[2] >= len(ordre) and choisi[1] > ECART_CENTRE >= e0:
            # on a déjà quitté les bases simples pour centrer les copies : autant prendre la première base qui les centre à 5° près
            # (RG-27, critère validé). Une étiquette, elle, se place entre les sommets de sa forme (RG-12, RG-25)
            choisi = min([r for r in bons if r[1] <= ECART_CENTRE], key=lambda r: (r[2], -len(r[3].copies)))
        d = choisi[3]
        if len(c.val.complets) == 1 and d.bandeaux and not any(ecart(bd["e"], x) < 1 for bd in d.bandeaux for x in (0.0, 90.0, 180.0, 270.0)) and all(
                any(ecart(a, x) < B.TOL for a, gg in fixes) or (c.val.exception and x in (90.0, 270.0)) for x in (0.0, 90.0, 180.0, 270.0)):
            # RA-06 (24 décembre) : les quatre points cardinaux sont pris : le bandeau sur les deux diagonales, quatre fois, si la place le
            # permet (il tient quatre fois, l'annotation garde au moins deux copies si elle les avait, aucun arc ne se perd)
            lus = lambda d_: sum(1 for a in d_.arcs if a["raison"] is None)
            essais4 = [self._disposer_base(c, b_, cx, cy, rin, rout, rf, u, fixes, disques, pts_struct, pts_liens, etendues,
                                           [(x, y, rr) for a, x, y, rr, gg in sats if gg in ("satellite voisin", "obstacle voisin")] if c.place != "satellite" else (), quatre=True)
                       for b_ in dict.fromkeys([b0 for b0 in cands if B.sur(45.0, B.emplacements(b0))] + [d.base])]
            essais4 = [d_ for d_ in essais4 if d_.tient_4 and d_.manque_complets <= d.manque_complets and len(d_.copies) >= min(2, len(d.copies)) and lus(d_) >= lus(d)]
            if essais4:
                d4 = max(essais4, key=lambda d_: min(4, len(d_.copies)))
                d4.hors_base = d.hors_base
                d = d4
        # la base a été prise pour centrer les copies : une base plus simple, aussi bonne par ailleurs, les centrait moins bien
        d.centrage = bool(d.copies) and any(r[2] < choisi[2] for r in bons)
        d.raison, d.elements = self._raison_base(c, d, fixes, fb, interieur)
        # une base plus fine que les bases simples, prise seulement parce que celles-ci n'avaient pas de place (et non pour centrer
        # les copies), se lit comme un décalage : on agrandit le cercle plutôt (pas pour un cercle qui porte des angles complets :
        # leur paire peut demander une autre base, RA-08, RA-18)
        d.base_simple = bool(c.val.complets) or choisi[2] < len(ordre) or any(r[0] == p0 and r[2] < len(ordre) for r in res)
        return d

    def _disposer_base(self, c, b, cx, cy, rin, rout, rf, u, fixes, disques, pts_struct, pts_liens, etendues=(), voisins_d=(), quatre=False):
        E = B.emplacements(b)
        occ = {e: [] for e in E}
        for a, gg in fixes:
            e, d_ = B.accrocher(a, b)
            if d_ < B.TOL:
                occ[e].append(gg)
        # les angles complets (RA-08 : nord et sud d'abord ; RA-18 : est et ouest avec une exception ; RG-11 : une paire libre,
        # sinon une paire partagée avec un satellite, qui grandit (RA-09) ; un trait ou un lien prend la place)
        bandeaux, manque = [], 0
        n_c = len(c.val.complets)
        if n_c:
            ensembles = B.paires_complets(b, n_c, est_ouest_dabord=c.val.exception)
            h = (0.0, 180.0)
            if c.val.exception and B.sur(0.0, E):
                # RA-18 : l'exception est sur l'axe nord-sud ; la paire de l'angle complet passe à l'est et à l'ouest. Avec deux
                # angles complets, le second va au nord et au sud (RA-08, réponse du 22 décembre) ; une diagonale en dernier recours
                autres = [(e, B.norm(e + 180)) for e in E if 0 < e < 180 and not B.sur(e, (90.0,))]
                supl = [[h, p] for p in autres] if n_c == 2 else []
                ensembles = [s for s in ensembles if h in s] + supl + [s for s in ensembles if h not in s]
            choisi = None
            # RA-08 et la capture 14 : les paires cardinales d'abord (nord-sud, est-ouest), libres puis partagées avec un satellite ou
            # un symbole (RG-11, RA-09) ; les diagonales si un trait ou un lien prend un point cardinal, ou si les deux bouts de la
            # paire sont pris par des éléments qui recouvriraient un bandeau (genee, plus bas)
            permis = ("satellite", "symbole", "satellite complexe", "satellite voisin", "trait au bord", "lien au bord")
            cardinal = lambda p: any(ecart(p[0], x) < 1 for x in (0.0, 90.0, 180.0, 270.0))
            valides = [ens for ens in ensembles if all(all(gg in permis for gg in occ[B.accrocher(e, b)[0]]) for p in ens for e in p)]
            # RS-06 (24 décembre) : un satellite d'un anneau intérieur, posé par-dessus, ne cache pas un mot : l'angle complet va
            # ailleurs ; si un seul bout de sa paire est caché, l'autre se lit et suffit (RA-09)
            disques_b = [q for q in disques if q not in voisins_d] if voisins_d else disques

            def bloque(e):
                if not voisins_d:
                    return False
                for mot in c.val.complets:
                    bd = geo_bandeau(cx, cy, rin, e, mot, disques_b)
                    zb = {"forme": "secteur", "cx": bd["p"][0], "cy": bd["p"][1], "r0": max(0.0, bd["rho1"] - 1), "r1": bd["rho2"] + 1,
                          "a0": e + 180 - bd["demi"], "a1": e + 180 + bd["demi"]}
                    if any(G.dist_zone(zb, x, y) < rr for x, y, rr in voisins_d):
                        return True
                return False
            valides = [ens for ens in valides if not any(bloque(p[0]) and bloque(p[1]) for p in ens)]
            if valides:
                # RG-22 : un trait ou un lien qui touche le cercle sans le traverser n'y prend pas de place
                pris_ = lambda e: any(not gg.endswith("au bord") for gg in occ[B.accrocher(e, b)[0]])

                # RG-11 (réponse du 22 décembre, 13 h 15 ; les petits rayons d'Embruns) : quatre symboles aux points cardinaux laissent
                # la place des angles complets sous eux, à leur taille d'origine, comme sur le rayon rouge ; la paire dont les deux
                # bouts sont pris ne passe après les diagonales que si un élément recouvrirait un bandeau (il devrait grandir, RA-09)
                def genee(p):
                    bds = [geo_bandeau(cx, cy, rin, e, mot, disques_b) for e in p for mot in c.val.complets]
                    # un angle complet seul ne se décale pas de quelques degrés sous un satellite (RA-08, RG-21), et ne va pas en
                    # diagonale couvrir ses formes
                    if n_c == 1 and not cardinal(p) and any(
                            bd["grandi"] and (min(ecart(p[0], x) for x in (0.0, 90.0, 180.0, 270.0)) < 22.5
                                              or bd["rho2"] > PART_BANDEAU * bd["r"]) for bd in bds):
                        return True
                    return pris_(p[0]) and pris_(p[1]) and any(bd["grandi"] for bd in bds)
                def se_couvrent(ens):              # RA-06 : deux angles complets ne se recouvrent pas : cela passe avant tout le reste
                    bds = [geo_bandeau(cx, cy, rin, e, mot, disques_b) for mot, p in zip(c.val.complets, ens) for e in p]
                    return sum(1 for i_ in range(len(bds)) for j_ in range(i_) if math.hypot(
                        bds[i_]["p"][0] - bds[j_]["p"][0], bds[i_]["p"][1] - bds[j_]["p"][1]) < bds[i_]["rho2"] + bds[j_]["rho2"] + 2)
                choisi = min(valides, key=lambda ens: (n_c > 1 and se_couvrent(ens), sum(1 for p in ens for e in p if bloque(e)),
                                                       sum(1 for p in ens if genee(p)),
                                                       sum(1 for p in ens if not cardinal(p)),
                                                       sum(1 for p in ens for e in p if pris_(e)), ensembles.index(ens)))
            if choisi is None:
                manque = n_c
                choisi = ensembles[0] if ensembles else []
            if c.val.exception and h not in choisi:
                manque += 1                         # RA-18 : pas de paire est-ouest sur cette base
            poses_c = list(zip(c.val.complets, choisi))
            if quatre and n_c == 1:                   # RA-06 (24 décembre) : les quatre points cardinaux sont pris : les deux diagonales
                poses_c = [(c.val.complets[0], p) for p in ((135.0, 315.0), (45.0, 225.0))]    # sur une base fine, l'emplacement voisin est pris
            for mot, (e1, e2) in poses_c:
                for e in (e1, e2):
                    bandeaux.append(geo_bandeau(cx, cy, rin, e, mot, disques_b))   # sur le cercle visible (un satellite trace ses formes 2,5 plus bas)
                    occ[B.accrocher(e, b)[0]].append("angle complet")
            # RA-09 réécrite : une copie qui a dû grandir et ne tient pas (trop grande pour le cercle, ou sur une autre) est retirée
            # quand son miroir, l'autre bout de sa paire, se lit
            def couvrant(bd):
                # trois formes superposées ou plus se comptent encore moins bien sous lui
                part = PART_BANDEAU if len(c.val.spec) < 3 else PART_BANDEAU_3
                return bd["grandi"] and cardinal((bd["e"],)) and bd["rho2"] > part * bd["r"]

            def mal(bd):
                return bloque(bd["e"]) or bd["grandi"] and (not bd["tient"] or couvrant(bd) or any(
                    x is not bd and math.hypot(x["p"][0] - bd["p"][0], x["p"][1] - bd["p"][1]) < x["rho2"] + bd["rho2"] + 2 for x in bandeaux))
            tient_4 = not any(mal(bd) for bd in bandeaux) and not any(
                math.hypot(x_["p"][0] - y_["p"][0], x_["p"][1] - y_["p"][1]) < x_["rho2"] + y_["rho2"] + 2 for i_, x_ in enumerate(bandeaux) for y_ in bandeaux[:i_])
            retires = []
            for j in range(0, len(bandeaux) - 1, 2):
                a_, b_ = bandeaux[j], bandeaux[j + 1]
                for x, autre in ((a_, b_), (b_, a_)):
                    if mal(x) and not mal(autre):
                        retires.append(x)
                        break
            # les deux copies d'une paire couvrent les formes : aucune ne peut partir, c'est au cercle de grandir (RG-28)
            manque += sum(1 for j in range(0, len(bandeaux) - 1, 2)
                          if all(couvrant(bd) for bd in bandeaux[j:j + 2]))
            for x in retires:
                bandeaux.remove(x)
                occ[B.accrocher(x["e"], b)[0]].remove("angle complet")
            retires_c = [(x["mot"], round(x["e"])) for x in retires]
        else:
            retires_c, tient_4 = [], False
        ex_points = [bd["e"] for bd in bandeaux] if (c.val.exception and n_c) else []
        arcs = c.plan_arcs(cx, cy, rf, disques, pts_liens, [bd["zone"] for bd in bandeaux], ex_points)
        # l'annotation : une couche après l'autre, en groupe symétrique (RG-23)
        copies, couche = [], -1
        rb = rin + c.decalage()
        if u and texte_tient(u, c.ak, rb):
            obst_int = []
            if c.etiquette:                      # son texte déborde dans le cercle : ses formes, ses arcs, ses bandeaux
                obst_int = list(self.points_formes(c, cx, cy, rf))
                for a in arcs:
                    if a["raison"] is None:
                        obst_int += [(x, y, 0.0) for x, y in G.points_zone(a["region"], 2.0)]
                for bd in bandeaux:
                    obst_int += [(x, y, 0.0) for x, y in G.points_zone(bd["zone"], 2.0)]
            zones = {}

            def libre(e):
                if e not in zones:
                    z = secteur_texte(cx, cy, rb, e, u, c.ak)
                    ok = z["a1"] - z["a0"] <= 330
                    ok = ok and not any(G.dist_zone(z, x, y) < rr + 0.5 for x, y, rr in disques)
                    ok = ok and not zone_touche(z, pts_struct, 0.5)
                    ok = ok and not (obst_int and zone_touche(z, obst_int, 1.5))
                    zones[e] = (ok, z)
                return zones[e][0]

            # entre deux copies, un blanc d'au moins deux syllabes : plus que le blanc entre deux mots d'une même copie, sinon
            # l'anneau se lit comme un texte continu et on ne voit pas où l'annotation commence
            blanc = max(3.0, math.degrees(2 * adv(c.ak) / max(rb, 1.0)))

            def sans_chevauchement(gr):
                zs = [zones[e][1] for e in gr]
                for i in range(len(zs)):
                    for j in range(i + 1, len(zs)):
                        a, b_ = zs[i], zs[j]
                        if ecart((a["a0"] + a["a1"]) / 2, (b_["a0"] + b_["a1"]) / 2) < (a["a1"] - a["a0"] + b_["a1"] - b_["a0"]) / 2 + blanc:
                            return False
                return True
            w_txt = secteur_texte(cx, cy, rb, 90.0, u, c.ak)
            w_txt = w_txt["a1"] - w_txt["a0"]
            et = list(etendues) + [(bd["e"], math.degrees(2 * math.asin(min(1.0, bd["rho2"] / (2 * max(bd["r"], 1.0)))))) for bd in bandeaux]
            choisir_copies.voulues = None
            choisir_copies.toutes = None
            copies, couche, ecart_c = choisir_copies(b, occ, libre, sans_chevauchement, et, w_txt, blanc,
                                                     un_par_espace=(c.place == "satellite"),   # un satellite reste petit : une par espace
                                                     plafond=2 if c.place == "satellite" and rin < RAYON_PETIT_SAT else None)
            if quatre and not copies:                # RA-06 : le bandeau est dans le cercle, l'annotation sur l'anneau : elle peut se poser au-dessus de lui
                occ_ = {e_: [x_ for x_ in v_ if x_ != "angle complet"] for e_, v_ in occ.items()}
                copies, couche, ecart_c = choisir_copies(b, occ_, libre, sans_chevauchement, list(etendues), w_txt, blanc,
                                                         un_par_espace=(c.place == "satellite"),   # un satellite reste petit : une par espace
                                                         plafond=2 if c.place == "satellite" and rin < RAYON_PETIT_SAT else None)
            voulues_c = choisir_copies.voulues
            toutes_c = choisir_copies.toutes
        else:
            ecart_c, voulues_c, toutes_c = 0.0, None, None
        for e in copies:
            occ[B.accrocher(e, b)[0]].append("annotation")
        d = Disposition(b, occ, bandeaux, copies, couche, arcs, manque, "", [], rb)
        d.ecart = ecart_c
        d.voulues = voulues_c
        d.toutes = toutes_c                   # RG-27 : une copie par espace libre (deux pour l'espace d'un élément seul)
        d.tient_4 = tient_4
        d.retires = retires_c                 # RA-09 réécrite : les copies d'angle complet retirées (leur miroir se lit)
        return d

    def points_formes(self, c, cx, cy, rf):
        cle = (round(cx, 2), round(cy, 2), round(rf, 2))
        cache = c.__dict__.setdefault("_pts_formes", {})
        if cle not in cache:
            pts = []
            for (x1, y1), (x2, y2) in TR.strokes(rf, c.val.spec):
                n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 1.2))
                pts += [(cx + x1 + (x2 - x1) * t / n, cy + y1 + (y2 - y1) * t / n, EP_S) for t in range(n + 1)]
            cache[cle] = pts
        return cache[cle]

    @staticmethod
    def _raison_base(c, d, fixes, fb, interieur):
        noms = {"trait": "trait d'orbite", "trait au bord": "trait d'orbite (au bord)", "lien au bord": "lien (au bord)"}
        elems = []
        for e in sorted(d.occupants, key=lambda a: (a - 90) % 360):
            if d.occupants[e]:
                elems.append(f"{e:.0f}° " + "+".join(noms.get(x, x) for x in d.occupants[e]))
        if getattr(d, "centrage", False):
            pourquoi = (("RG-27 : la plus simple qui centre ses copies dans les espaces libres entre ses éléments, à 5° près"
                         if d.ecart <= ECART_CENTRE else
                         f"RG-27 : celle qui rapproche le plus ses copies du centre de leur espace libre ({d.ecart:.0f}° : le centre "
                         f"n'est pas libre pour le texte)")
                        + (" (un élément seul et deux copies : base 3)" if d.base == 3 and len(d.copies) == 2 else ""))
        elif interieur and fb and d.base in fb:
            pourquoi = f"celle de son polygone à {d.base} côtés : son écriture intérieure passe entre les sommets"
        elif fixes and d.base != 4:
            pourquoi = "ses satellites, symboles, traits ou liens tombent sur ses emplacements"
        elif fixes:
            pourquoi = "elle porte ses satellites, symboles, traits ou liens, points cardinaux d'abord"
        else:
            pourquoi = "rien d'autre ne la demande : points cardinaux d'abord"
        couche = {0: "première couche", 1: "seconde couche", -1: "aucune place"}.get(d.couche, "")
        return f"base {d.base} ({pourquoi}) ; annotation sur la {couche}", elems

    def disposer_vide(self, c, cx, cy, rin, spec_suivant, rin_suivant, sats, pts_struct, voisins=()):
        """RG-17 : le mot du cercle vide est répété sur les emplacements d'une base (RG-21), 6 fois au moins et 12 au plus,
        à écarts aussi égaux que la place le permet (24 décembre) ;
        RG-18 à RG-20 : entre les côtés de la forme suivante qui le croisent, jamais le long d'un côté, parallèle à lui."""
        u = unites(c.mots)
        ak = c.ak
        rb = rin + c.decalage()
        r0, r1 = rb - H_BAS * ak, rb - H_HAUT * ak
        hauteur = r1 - r0
        segs = [((cx + x1, cy + y1), (cx + x2, cy + y2)) for (x1, y1), (x2, y2) in TR.strokes(rin_suivant, spec_suivant)] if spec_suivant else []
        bloque = [False] * 720
        touche = [False] * 720                    # les places où un trait touche vraiment la lettre
        for (x1, y1), (x2, y2) in segs:
            dx, dy = x2 - x1, y2 - y1
            L = math.hypot(dx, dy) or 1
            n = int(L * 2)
            for k in range(n + 1):
                px, py = x1 + dx * k / n, y1 + dy * k / n
                rho = math.hypot(px - cx, py - cy)
                a = angle_de(px - cx, py - cy)
                tang = (-math.sin(math.radians(a)), -math.cos(math.radians(a)))
                cosang = abs((dx * tang[0] + dy * tang[1]) / L)
                dedans = r0 - 1.5 <= rho <= r1 + 1.5
                le_long = cosang > math.cos(math.radians(25)) and (r0 - hauteur <= rho <= r1 + hauteur)
                if dedans or le_long:
                    demi = math.degrees((TROU + EP_S) / max(rho, 1))
                    if dedans:
                        for b_ in range(int((a - demi) * 2), int((a + demi) * 2) + 1):
                            touche[b_ % 720] = True
                    if le_long and not dedans:
                        demi += math.degrees(adv(ak) / max(rho, 1))
                    for b_ in range(int((a - demi) * 2), int((a + demi) * 2) + 1):
                        bloque[b_ % 720] = True
        disques = [(x, y, rr) for a, x, y, rr, gg in sats]
        zones = {}

        def libre(e):
            if e not in zones:
                z = secteur_texte(cx, cy, rb, e, u, ak)
                ok = not any(bloque[int(round(a * 2)) % 720] for a in [z["a0"] + (z["a1"] - z["a0"]) * j / 20 for j in range(21)])
                ok = ok and not any(G.dist_zone(z, x, y) < rr + 0.5 for x, y, rr in disques)
                ok = ok and not zone_touche(z, pts_struct, 0.5)
                if ok and (voisins or segs):       # RG-18 : jamais le long d'un côté d'une forme voisine, ou de la suivante, parallèle à lui
                    am = math.radians((z["a0"] + z["a1"]) / 2)
                    tx, ty, haut = math.sin(am), math.cos(am), z["r1"] - z["r0"]
                    for (x1, y1), (x2, y2) in [*voisins, *segs]:
                        dx, dy = x2 - x1, y2 - y1
                        L = math.hypot(dx, dy) or 1
                        if abs((dx * tx + dy * ty) / L) < math.cos(math.radians(25)):
                            continue
                        n = max(1, int(L))
                        if sum(1 for k in range(n + 1) if G.dist_zone(z, x1 + dx * k / n, y1 + dy * k / n) < haut + (0.5 if ((x1, y1), (x2, y2)) in voisins else 0.0)) >= 3:
                            ok = False
                            break
                zones[e] = (ok, z)
            return zones[e][0]

        def place(e):
            """Une place d'un cercle vide : « libre » ; « seule » (rien ne touche la lettre, mais elle longe un côté : RG-18 à RG-20
            visent une suite de mots, une lettre seule ne dessine pas de ligne : confirmé le 24 décembre, 10 h 38) ; « satellite » ; « prise »."""
            if libre(e):
                return "libre"
            z = zones[e][1]
            if any(G.dist_zone(z, x, y) < rr + 0.5 for x, y, rr in disques):
                return "satellite"
            if len(c.mots) > 1:                       # un vrai mot reste soumis à RG-18 : jamais le long d'un côté
                return "prise"
            if any(touche[int(round((z["a0"] + (z["a1"] - z["a0"]) * j / 20) * 2)) % 720] for j in range(21)) or zone_touche(z, pts_struct, 0.5):
                return "prise"
            return "seule"
        # RG-27 : les espaces libres entre les traits de la forme suivante ; les mots s'y centrent (pour départager deux bases)
        arcs_libres = []
        if any(bloque) and not all(bloque):
            dep = next(j for j in range(720) if bloque[j] and not bloque[(j + 1) % 720])
            j, cour = (dep + 1) % 720, None
            for _ in range(720):
                if not bloque[j]:
                    cour = [j, j] if cour is None else [cour[0], j]
                elif cour is not None:
                    arcs_libres.append(cour)
                    cour = None
                j = (j + 1) % 720
            if cour is not None:
                arcs_libres.append(cour)

        def decentrage(copies):
            pire = 0.0
            for a0, a1 in arcs_libres:
                lo, hi = a0 / 2.0, a1 / 2.0 if a1 >= a0 else a1 / 2.0 + 360
                dans = [(e if e >= lo else e + 360) for e in copies if lo - 0.01 <= (e if e >= lo else e + 360) <= hi + 0.01]
                if dans:
                    pire = max(pire, abs(sum(dans) / len(dans) - (lo + hi) / 2))
            return pire
        ecart_min = math.degrees(adv(ak) * 0.8 / rb)

        def chevauche(ok):
            zs = sorted((zones[e][1] for e in ok), key=lambda z: (z["a0"] + z["a1"]) / 2)
            return len(zs) > 1 and any(
                ecart((zs[i]["a0"] + zs[i]["a1"]) / 2, (zs[i - 1]["a0"] + zs[i - 1]["a1"]) / 2)
                < (zs[i]["a1"] - zs[i]["a0"] + zs[i - 1]["a1"] - zs[i - 1]["a0"]) / 2 + ecart_min for i in range(len(zs)))
        meilleur = None
        z_ = secteur_texte(cx, cy, rb, 90.0, u, ak)
        for rang, b in enumerate(B.ORDRE_BASES):
            # RG-17 : les bases les plus fines ne servent que si rien ne croise le cercle et que ses mots en couvrent moins de la moitié
            if rang >= 9 and (any(bloque) or meilleur is None or -meilleur[0][0] * (z_["a1"] - z_["a0"]) >= 180.0):
                break
            for ens in (B.emplacements(b),) + B.couches(b):
                ok = B.symetrique([e for e in ens if libre(e)])
                if chevauche(ok):
                    continue
                cle = (-len(ok), round(decentrage(ok) / 3.0), rang)
                if meilleur is None or cle < meilleur[0]:
                    meilleur = (cle, b, ok)
        b, copies = (meilleur[1], meilleur[2]) if meilleur else (4, [])
        b, copies = self.repartir_vide(b, copies, place, chevauche, decentrage)
        occ = {e: [] for e in B.emplacements(b)}
        for e in copies:
            occ[B.accrocher(e, b)[0]].append("annotation")
        raison = (f"base {b} (le mot du cercle vide se répète jusqu'à remplir le tour, RG-17, entre les côtés de la forme "
                  f"suivante, RG-18 à RG-20) : {len(copies)} copies")
        d = Disposition(b, occ, [], copies, 0 if copies else -1, [], 0, raison, [], rb)
        d.elements = [f"{e:.0f}° annotation" for e in sorted(copies, key=lambda a: (a - 90) % 360)]
        return d

    @staticmethod
    def repartir_vide(b, copies, place, chevauche, decentrage):
        """RG-17 (24 décembre, 7 h 59, puis 10 h 38) : ce que répète un cercle vide (son nom, un vrai mot, ou un groupe de mots, qui compte
        pour une copie), 6 fois au moins et 12 au plus, à écarts égaux, en miroir. L'égalité
        des écarts passe avant le nombre ; à égalité, le nombre le plus proche de ce que la place donnait. Un satellite posé sur une place
        du rythme en tient lieu. Une lettre seule peut longer un côté (« seule ») si l'égalité le demande. À défaut d'écarts égaux,
        les moins inégaux. Un cercle où 6 ne tiennent pas en garde le plus possible à écarts égaux ; si
        rien n'est égal, il reste tel quel."""
        bas, haut = COPIES_VIDE
        n0 = len(copies)
        but = min(max(n0, bas), haut)

        def inegal(ens):
            s = sorted(ens)
            pas = 360 / len(s)                            # le plus grand défaut d'un écart, en part de l'écart égal, par crans d'un septième
            return round(max(abs((y - x) % 360 - pas) for x, y in zip(s, s[1:] + s[:1])) / pas * 7)

        def serre(ens):
            s = sorted(ens)
            return min((y - x) % 360 for x, y in zip(s, s[1:] + s[:1])) < 180 / len(s)
        choix, moins = [], []
        for rang, b_ in enumerate(B.ORDRE_BASES):         # les écarts égaux : une couche entière d'une base
            for ens in B.couches(b_):
                etats = [place(e) for e in ens]
                reste = [e for e, s in zip(ens, etats) if s != "satellite"]
                manque = [k for k, s in enumerate(etats) if s == "satellite"]
                if ("prise" in etats or not 2 <= len(reste) <= haut or len(manque) > 2 or chevauche(reste)
                        or any(abs(k - k2) in (1, b_ - 1) for k in manque for k2 in manque) or len(B.symetrique(reste)) != len(reste)):
                    continue
                (choix if len(reste) >= bas else moins).append(((0, len(manque), abs(len(reste) - but), etats.count("seule"), round(decentrage(reste) / 3.0), rang), b_, sorted(reste)))
        if not choix and n0 >= bas:
            if n0 <= haut:
                choix.append(((inegal(copies), 0, 0, 0, round(decentrage(copies) / 3.0), -1), b, copies))
            for strict in (True, False):
                libres = {b_: B.symetrique([e for e in B.emplacements(b_) if place(e) == "libre" or (not strict and place(e) == "seule")]) for b_ in B.ORDRE_BASES}
                for n in range(haut, bas - 1, -1):
                    for rang, b_ in enumerate(B.ORDRE_BASES):
                        if len(libres[b_]) < n:
                            continue
                        for dep in (90.0, 90.0 + 180.0 / n):          # une copie au nord, ou le nord entre deux copies
                            ens = {min(libres[b_], key=lambda e: (round(ecart(e, dep + k * 360 / n), 3), abs(ecart(e, 90)))) for k in range(n)}
                            ens = B.symetrique(ens)
                            if len(ens) == n and not chevauche(ens) and not serre(ens):      # deux copies serrées n'en font pas une de plus
                                choix.append(((inegal(ens), abs(n - but), 0, 0 if strict else 1, round(decentrage(ens) / 3.0), rang), b_, sorted(ens)))
        if not choix and moins:                           # 6 ne tiennent pas : autant de copies que possible, à écarts égaux quand même
            choix = [((abs(len(x[2]) - but), x[0]), *x[1:]) for x in moins]
        if not choix:
            return b, copies
        cle, b, copies = min(choix, key=lambda x: x[0])
        return b, copies

    # -------------------------------------------------------------- placement
    def placer(self, ox, oy, reserves=(), arrivee=None):
        """reserves : directions déjà prises par un lien qui arrive (RG-09 bis : les liens prennent leur axe d'abord).
        arrivee : la direction d'où arrive le trait d'orbite qui relie cette pile à la sienne ; un satellite de l'anneau
        extérieur qui s'y poserait cacherait ce trait (C8 : on compte ce qu'il cache)."""
        self.ox, self.oy = ox, oy
        self.arrivee = arrivee
        m = self.m
        if self.id is not None and not self.principal:
            m.ancres[self.id] = {"x": ox, "y": oy, "r": self.r_pile, "genre": "pile", "pile": self.parent or self, "niveau": 0}
        # 1. les anneaux et leurs satellites
        for k, a in enumerate(self.anneaux):
            c = a.get("cercle")
            if c is None:
                continue
            m.ancres[c.id] = {"x": ox, "y": oy, "cx": ox, "cy": oy, "r": a["rout"], "rout": a["rout"],
                              "genre": c.place if c.place == "ancrage" else "anneau", "pile": self, "niveau": k}
            suivant = self.anneaux[k + 1]["cercle"] if k + 1 < len(self.anneaux) and self.anneaux[k + 1].get("cercle") else None
            rsuiv = self.anneaux[k + 1]["rin"] if suivant else None
            self.placer_satellites(c, ox, oy, a["rin"], a["rmid"], a["rout"], k, suivant, rsuiv,
                                   prec=(self.anneaux[k - 1]["rout"] if k else self.r0 or 0),
                                   arrivee=self.arrivee if k == len(self.anneaux) - 1 else None)
        # 2. le sous-glyphe d'abord (RG-09 bis), sur l'axe nord-sud (RG-08) ; RG-28 : son lien a la longueur de son mot et une
        # petite marge (entre le bord de la pile et le bord du sous-glyphe), plus s'il le faut pour que les orbites du sous-glyphe
        # ne passent pas sur la pile (agrandi au tour suivant du dessin)
        pris = [(a, 0, 1e6, 0, None) for a in reserves]     # (direction, rayon avec ses satellites, distance, rayon du cercle, le cercle)
        self.cercles_sg = []                   # RG-29 : (x, y, rayon, sans papier) de ses cercles d'orbite, qu'un côté d'ici ne vise ni ne longe
        self.obstacles_sg = []                 # (x, y, rayon) relatifs à la pile : le sous-glyphe et ses cercles d'orbite (sans trait d'ici)
        for sg, p in self.sous_glyphes:
            mot = (sg.get("lien") or {}).get("mot", "") if isinstance(sg.get("lien"), dict) else ""
            L_ = largeur(unites([mot]), AK_LIEN) + 2 * MARGE_MOT
            d = self.bord_sur(90) + L_ + p.bord_sur(270)
            d = max(d, self.m.extra.get(("sg", sg.get("id")), 0.0))
            ang = 90
            p.pile_mere = self                 # RG-29 : les côtés de ses polygones passent sous cette pile aussi
            p.placer(ox, oy - d, reserves=(270,), arrivee=270)
            pris.append((ang, p.r_ext, d, p.r_pile, None))
            self.obstacles_sg.append((0.0, -d, p.r_ext, "pile"))
            membres_sg = []                    # ses cercles d'orbite, relatifs à son centre (repère SVG)
            for o2 in p.orbites:
                for x2, a2, d2, t2 in zip(o2["membres"], o2["angles"], o2["dists"], o2["r_tout"]):
                    membres_sg.append((*TR.pt(d2, a2), t2))
            self.obstacles_sg += [(qx, qy - d, t2, "cercle") for qx, qy, t2 in membres_sg]
            for o2 in p.orbites:
                for x2, a2, d2, r2 in zip(o2["membres"], o2["angles"], o2["dists"], o2["rs"]):
                    self.cercles_sg += [(qx, qy - d, r_, v_) for qx, qy, r_, v_, *_ in p.cercles_a_eviter(x2, a2, d2, r2)]
            self.cotes_pris += [((ax, ay - d), (bx, by - d)) for (ax, ay), (bx, by) in p.cotes_pris]
            # ses polygones d'orbite et ses cercles d'orbite ne passent pas sur la pile : sinon, au tour suivant, il s'éloigne
            besoin = d
            for _ in range(400):
                ok = all(math.hypot(qx, qy - besoin) >= self.r_ext + t2 + JEU for qx, qy, t2 in membres_sg)
                if ok:
                    break
                besoin += 2.0
            if besoin > d + 0.5:
                self.m.sg_besoin[("sg", sg.get("id"))] = besoin
                self.m.dire("RG-28", f"sous-glyphe « {sg.get('id')} » : éloigné à {besoin:.0f} pour que ses orbites ne passent pas sur la pile "
                                     f"(son lien seul demandait {self.bord_sur(90) + L_ + p.bord_sur(270):.0f})")
            m.ancres[sg.get("id")] = {"x": ox, "y": oy - d, "r": p.r_pile, "genre": "sous_glyphe", "pile": self, "niveau": 10 ** 6}
            m.disques.append(Disque(sg.get("id"), ox, oy - d, p.r_pile, "sous-glyphe", self.ascendants))
        # 3. les orbites, par priorité : Impacts, puis Composantes, puis les autres (RG-09 bis) ; RG-29 : un polygone n'a pas à
        # contenir les orbites posées après lui
        prio = sorted(self.orbites, key=lambda o: {"impact": 0, "composante": 1}.get(o["critere"], 2))
        for o, choix in self.planifier_orbites(prio, pris):
            self.placer_orbite(o, choix)
        self.conflits_reels()

    def r_anneaux(self):
        return max([a.get("rout", 0) for a in self.anneaux if a.get("cercle") is not None]
                   + [a.get("rext_texte", 0) for a in self.anneaux] + [self.r0 or 10])

    def _sats_pile(self, arrivee=None):
        """(x, y, rayon) des satellites et symboles des anneaux, relatifs au centre de la pile (repère « math »). Avant le
        placement, arrivee : la direction d'où arrivera son trait d'orbite (les satellites de l'anneau extérieur l'éviteront)."""
        out = []
        dernier = max([k for k, a in enumerate(self.anneaux) if a.get("cercle") is not None] + [-1])
        for k, a in enumerate(self.anneaux):
            c = a.get("cercle")
            if c is None:
                continue
            angs = c.angles_sat if c.angles_sat else self.motif(c)
            if not c.angles_sat and arrivee is not None and k == dernier and (c.satellites or c.symboles):
                rm = a["rmid"]

                def cv(ang_, r_, rm=rm):
                    return 1000 if ecart(ang_, arrivee) < math.degrees(math.asin(min(1, (r_ + 2) / max(rm, r_ + 2)))) + 1 else 0
                angs = angles_satellites(c, [self.rayon_sat(s) for s in c.satellites], cv, sommets=self.sommets_a_eviter(c),
                                         eviter=self.voisins_rg30(c))
            rs = [self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
            for a_s, r_s in zip(angs, rs):
                out.append((a["rmid"] * math.cos(math.radians(a_s)), a["rmid"] * math.sin(math.radians(a_s)), r_s))
        return out

    def bord_sur(self, ang, texte=True):
        """RG-28 : jusqu'où va le dessin de la pile sur la demi-droite partant de son centre à l'angle ang (ses anneaux et leurs
        textes, et les satellites que la demi-droite traverse) : un trait ou un lien qui en sort porte son mot au-delà."""
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ext = self.r_anneaux() if texte else max([a.get("rout", 0) for a in self.anneaux if a.get("cercle") is not None] + [self.r0 or 10])
        for sx, sy, r_s in self._sats_pile():
            le_long, perp = sx * ux + sy * uy, abs(-sx * uy + sy * ux)
            if le_long > 0 and perp < r_s:
                ext = max(ext, le_long + math.sqrt(r_s * r_s - perp * perp))
        return ext

    def bord_trait(self, ang):
        """Comme bord_sur, mais au moment de peindre : le texte d'une étiquette ou d'un cercle vide ne compte que là où une de ses
        copies est posée (sur ce rayon, il n'y a souvent que le trait du cercle). Le mot d'un trait ou d'un lien se centre sur
        la partie visible qui reste."""
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ext = max([a.get("rout", 0) for a in self.anneaux if a.get("cercle") is not None] + [self.r0 or 10])
        for a in self.anneaux:
            c = a.get("cercle")
            if c is None or a.get("rext_texte", 0) <= ext or c.disp is None:
                continue
            rb = max(c.disp.rb, 1.0)
            demi = math.degrees((largeur(unites(c.mots), c.ak) / 2 + 4) / rb)
            if any(ecart(ang, e) < demi for e in c.disp.copies):
                ext = max(ext, a["rext_texte"])
        for sx, sy, r_s in self._sats_pile():
            le_long, perp = sx * ux + sy * uy, abs(-sx * uy + sy * ux)
            if le_long > 0 and perp < r_s:
                ext = max(ext, le_long + math.sqrt(r_s * r_s - perp * perp))
        return ext

    def distance_libre(self, ang, t, jeu=None):
        """RG-28 : la plus petite distance (de centre à centre) où un cercle de rayon t posé à l'angle ang ne touche pas la pile
        (ses anneaux et leurs textes, ses satellites et symboles), avec un blanc « jeu » entre eux."""
        jeu = JEU if jeu is None else jeu
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d = self.r_anneaux() + t + jeu
        for sx, sy, r_s in self._sats_pile():
            le_long, perp = sx * ux + sy * uy, abs(-sx * uy + sy * ux)
            R = t + r_s + jeu
            if perp < R:
                d = max(d, le_long + math.sqrt(R * R - perp * perp))
        return d

    def r_depart(self, niveau):
        """RS-04 : d'où part le trait d'une orbite : du bord de l'anneau de son étage. Un étage sans anneau part du bord de l'anneau
        intérieur ; si c'est une étiquette, de son trait (et non du bord de son texte : le trait pendrait dans le vide)."""
        a = self.anneaux[niveau]
        if a.get("niveau_seul"):
            for k in range(niveau - 1, -1, -1):
                c = self.anneaux[k].get("cercle")
                if c is not None:
                    return self.anneaux[k]["rout"] if c.etiquette else a["rout"]
        return a["rout"]

    def bord_cercle(self, x):
        """Où s'arrête le trait d'un cercle d'orbite : au tracé du cercle ; un cercle vide n'a que ses mots, le trait s'arrête donc avant
        eux (RT-03 bis, RG-13 ; Symbole, lot 5 de 5e)."""
        return x.r_formes + (x.epaisseur_texte() if x.vide else x.r_bande)

    def bout_membre(self, x, retour):
        """Du centre d'un cercle d'orbite à son bord, là où arrive son trait (direction retour) : le tracé du cercle, ou le satellite
        qui s'y trouve. Le texte d'une étiquette ne se pose pas au pied du trait (RG-22) : il n'allonge pas le trait (RG-28)."""
        bord_x = (max([a.get("rout", 0) for a in x.anneaux if a.get("cercle") is not None] + [x.r0 or 10]) if isinstance(x, Pile)
                  else self.bord_cercle(x))
        ux_, uy_ = math.cos(math.radians(retour)), math.sin(math.radians(retour))
        for sx, sy, r_s in self.corps_membre(x, retour)[1]:
            le_long, perp = sx * ux_ + sy * uy_, abs(-sx * uy_ + sy * ux_)
            if le_long > 0 and perp < r_s:
                bord_x = max(bord_x, le_long + math.sqrt(r_s * r_s - perp * perp))
        return bord_x

    def bout_pose(self, x, retour, haut=0.0):
        """Comme bout_membre, une fois les satellites posés : du centre d'un cercle d'orbite à la fin visible de son trait (haut : la
        demi-hauteur du nom qu'il porte)."""
        bord = x.r_pile if isinstance(x, Pile) else self.bord_cercle(x)
        ux, uy = math.cos(math.radians(retour)), math.sin(math.radians(retour))
        sats = (x._sats_pile() if isinstance(x, Pile) else
                [((x.r_formes + x.trace()) * math.cos(math.radians(a_)), (x.r_formes + x.trace()) * math.sin(math.radians(a_)), r_)
                 for a_, r_ in zip(x.angles_sat, x.rayons_sat)])
        for sx, sy, r_s in sats:
            le_long, perp = sx * ux + sy * uy, abs(-sx * uy + sy * ux)
            r_s += haut
            if le_long > 0 and perp < r_s:
                bord = max(bord, le_long + math.sqrt(r_s * r_s - perp * perp))
        return bord

    def distance_membre(self, ang, x, t, L, depart=0.0):
        """RG-28 : la distance (de centre à centre) d'un cercle d'orbite posé à l'angle ang : son trait (ou son lien) a la place de
        son mot et d'une petite marge (L) entre le bord de la pile et le bord du cercle, et le cercle ne touche pas la pile. Une
        pile en orbite (médaillon, petite pile) compte ce qu'elle présente vers la pile : ses anneaux, et ses satellites là où
        ils sont (un satellite de l'autre côté ne l'éloigne pas)."""
        retour = (ang + 180) % 360
        corps, sats_x = self.corps_membre(x, retour)
        d = max(self.distance_libre(ang, corps), max(self.bord_sur(ang, texte=False), depart) + L + self.bout_membre(x, retour))
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        R0 = self.r_anneaux()
        for sx, sy, r_s in sats_x:
            us = ux * sx + uy * sy
            R = R0 + r_s + JEU
            disc = us * us - (sx * sx + sy * sy) + R * R
            if disc > 0:
                d = max(d, -us + math.sqrt(disc))
        return d

    def corps_membre(self, x, retour):
        """Un cercle ou une pile d'orbite vu depuis la pile : (rayon de son corps, ses satellites (x, y, rayon) relatifs à son
        centre, repère « math »), les satellites posés comme ils le seront, hors du trait qui arrive de la direction retour."""
        if isinstance(x, Pile):
            return x.r_anneaux(), x._sats_pile(arrivee=retour)
        corps = max(x.r_formes + x.r_bande, x.r_formes + x.epaisseur_texte())
        if not (x.satellites or x.symboles):
            return corps, []
        rs = [self.rayon_sat(s) for s in x.satellites]
        rm = x.r_formes + x.trace()

        def cv(a_, r_):
            return 1000 if ecart(a_, retour) < math.degrees(math.asin(min(1, (r_ + 2) / max(rm, r_ + 2)))) + 1 else 0
        angs = angles_satellites(x, rs, cv, sommets=self.sommets_a_eviter(x))
        rr = rs + [R_SYMBOLE + 2.5] * len(x.symboles)
        return corps, [(rm * math.cos(math.radians(a_)), rm * math.sin(math.radians(a_)), r_) for a_, r_ in zip(angs, rr)]

    def mot_du_trait(self, x, o):
        """RG-28 : la longueur qu'il faut au trait d'un cercle d'orbite hors de la pile : son mot (le nom de l'étage, ou le mot du
        lien « choix » ou « hasard » qui le remplace) et une petite marge de chaque côté."""
        for l in self.m.liens_glyphe:
            if l.get("de") == getattr(x, "id", None) and l.get("mot") in ("choix", "hasard"):
                return largeur(unites([l["mot"]]), AK_LIEN) + 2 * MARGE_MOT
        return largeur(unites([o["critere"]]), AK_TRAIT) + 2 * TROU + 2 * MARGE_MOT

    def satellites_exterieurs(self, niveau):
        """(angle, rayon, rmid) des satellites et symboles des anneaux extérieurs à un étage : un trait ne passe pas dessus."""
        out = []
        for k2, an in enumerate(self.anneaux):
            c = an.get("cercle")
            if k2 > niveau and c is not None:
                for a_s, r_s in zip(c.angles_sat, c.rayons_sat):
                    out.append((a_s, r_s, an["rmid"]))
        return out

    def candidats_orbite(self, o, pris):
        """Les répartitions possibles des cercles d'une orbite, de la meilleure à la moins bonne (RG-07, RG-09, RG-21) ; et ce qu'il faut en
        dire."""
        n = len(o["membres"])
        dires, sym_par_taille, inegaux = [], 0, False
        if n == 1:
            cands = [[90], [270], [0], [180], [135], [45], [225], [315]]
            if self.arrivee is not None:
                # une orbite dans une pile elle-même en orbite (l'exil d'Embruns prismatiques) : sur l'axe vertical (RG-08), du
                # côté opposé à l'arrivée de son propre trait, donc vers le dehors : vers le dedans, elle couvrirait la pile
                cands = sorted(cands[:2], key=lambda c_: -ecart(c_[0], self.arrivee)) + cands[2:]
        elif n == 2:
            # RG-09 et Q2 : une orbite chargée au nord et au sud, une simple à l'est et à l'ouest ; sinon les diagonales,
            # en gardant la symétrie verticale (une paire : nord-ouest et nord-est), puis les autres places de la base 3
            # (RG-21 : jamais un angle quelconque)
            t_ = [x.r_pile if isinstance(x, Pile) else x.r_formes + x.r_bande for x in o["membres"]]
            inegaux = max(t_) > SEMBLABLE * min(t_)       # RG-07 : chacun est seul de sa taille : l'axe vertical, où chacun la garde (RG-10)
            axe = [[270, 90], [90, 270]] if inegaux and t_[0] > t_[1] else [[90, 270], [270, 90]]
            cands = (axe + [[180, 0]] if o["charge"] or inegaux else [[180, 0]] + axe) + [[135, 45], [225, 315], [150, 30], [210, 330]]
        else:
            # RG-07 (22 décembre) : la symétrie se fait par tailles, pour les cercles d'une orbite aussi : ceux de taille semblable
            # se font face en miroir, celui qui est seul de sa taille se centre sur l'axe vertical
            visibles = [x.r_pile if isinstance(x, Pile) else x.r_formes + x.r_bande for x in o["membres"]]
            cands = repartitions_par_taille(visibles)       # la taille qu'on voit : le cercle, pas ses satellites
            pas = 360 / n
            simples_ = [[(90 + k * pas) % 360 for k in range(n)], [(90 + pas / 2 + k * pas) % 360 for k in range(n)]]
            if not cands:
                dires.append(("RG-07, RG-09", f"orbite {o['critere']} : cercles de tailles trop différentes pour se faire face par tailles ; les plus gros sur l'axe vertical"))
                # RG-07, RG-09 (paquet P001, Contrôle de l'eau) : les plus gros vont sur l'axe vertical (le plus gros au sud, le
                # suivant au nord s'il y a une place), les autres se font face deux à deux, du plus gros au plus petit
                cands = axe_par_taille(visibles)
            sym_par_taille = len(cands)
            cands = cands + [s_ for s_ in simples_ if s_ not in cands]
        exterieurs = self.satellites_exterieurs(o["niveau"])
        # RG-21, RG-23 : les traits d'orbite se posent sur la base que forment déjà les satellites et les autres traits des
        # anneaux qu'ils traversent : à priorité égale, la place qui garde la base la plus simple
        deja = [a for (a, rr_, dd, rv, _) in pris] + [a_s for a_s, r_s, rm in exterieurs]
        niv = self.anneaux[o["niveau"]].get("cercle")
        if niv is not None:
            deja += list(niv.angles_sat)

        def rang_base(c):
            bs = B.bases_possibles(deja + list(c))
            return B.ORDRE_BASES.index(bs[0]) if bs else 99
        rangs_ = {tuple(c_): i for i, c_ in enumerate(cands)}
        if not (n == 1 and self.arrivee is not None):
            face = lambda c_: n != 2 or abs(ecart(c_[0], c_[1]) - 180) < 1              # RG-07 : une paire se fait face, d'abord
            cands = sorted(cands, key=lambda c_: (n >= 3 and rangs_[tuple(c_)] >= sym_par_taille, not face(c_), n == 2 and inegaux and rangs_[tuple(c_)], rang_base(c_)))
        return cands, dires

    def essai_orbite(self, o, c, plus, cotes_pris):
        """Les distances et les tailles des cercles de l'orbite o pour la répartition c, éloignés de « plus », avec les côtés de polygone
        déjà posés : (c, distances, rayons, rayons avec satellites, plus)."""
        m, n = self.m, len(o["membres"])
        mots = [self.mot_du_trait(x, o) for x in o["membres"]]

        def sur_axe(a):
            return ecart(a, 90) < 0.5 or ecart(a, 270) < 0.5

        def est_ouest(c, v):
            """RG-10 : les deux cercles posés à l'est et à l'ouest prennent la plus grande de leurs deux tailles."""
            v = list(v)
            io, ie = next((i for i, a in enumerate(c) if ecart(a, 180) < 0.5), None), next((i for i, a in enumerate(c) if ecart(a, 0) < 0.5), None)
            if io is not None and ie is not None:
                v[io] = v[ie] = max(v[io], v[ie])
            # RG-04, RG-07 : une paire en miroir ailleurs (le bas d'un triangle) prend la même taille quand les deux sont semblables
            for i in range(len(c)):
                for j in range(i + 1, len(c)):
                    if ecart(c[i], 180 - c[j]) < 0.5 and not sur_axe(c[i]) and max(v[i], v[j]) <= SEMBLABLE * min(v[i], v[j]):
                        v[i] = v[j] = max(v[i], v[j])
            return v

        def cote_convient(p_, q_, tp, tq):
            """RG-29 (24 décembre) : le côté peut passer SOUS la pile ; il lui faut alors, hors d'elle, une portion assez longue pour
            porter le nom de l'étage. Il ne longe pas son bord au ras."""
            d_ = G.dist_point_segment(0.0, 0.0, *p_, *q_)
            R_ = self.r_anneaux()
            if d_ >= R_ + COTE_RAS:
                return True
            if d_ > R_ - COTE_DESSOUS:
                return False
            L_ = math.hypot(q_[0] - p_[0], q_[1] - p_[1])
            tc = -(p_[0] * (q_[0] - p_[0]) + p_[1] * (q_[1] - p_[1])) / (L_ or 1)          # le pied de la perpendiculaire
            h_ = math.sqrt(max(0.0, (R_ + 3) ** 2 - d_ * d_))
            return max(tc - h_ - tp, L_ - tq - tc - h_) >= largeur(unites([o["critere"]]), AK_TRAIT) + 2 * TROU + 2 * MARGE_MOT

        def distances(c, tt, plus=0.0):
            """RG-28 (22 décembre) : chaque cercle au plus près de la pile : son trait (ou son lien) hors de la pile a la place de
            son mot et une petite marge, et le cercle ne touche pas la pile ; sur l'axe vertical, chacun à sa distance (pas
            d'équilibre à garder) ; une paire en miroir à la même distance ; RG-10 : à partir de trois, tous à la même distance
            (polygone régulier), des voisins qui ne se touchent pas ; RG-29 : les côtés du polygone passent sous la pile s'il le faut."""
            depart = self.r_depart(o["niveau"])
            ds = [max(self.distance_gardee(a_, x_, t_, L_, depart), m.extra.get(("trait", getattr(x_, "id", None)), 0.0)) + plus
                  for a_, x_, t_, L_ in zip(c, o["membres"], tt, mots)]
            if n <= 2:
                # RG-29 : le trait peut croiser un côté d'une autre orbite ; son mot garde alors sa place d'un côté ou de l'autre
                for i, (a_, x_, L_) in enumerate(zip(c, o["membres"], mots)):
                    b_ = max(self.bord_sur(a_, texte=False), depart)
                    t_ = self.bout_membre(x_, (a_ + 180) % 360)       # jusqu'au tracé du cercle, comme distance_membre
                    ux, uy = TR.pt(1.0, a_)
                    for (px, py), (qx, qy) in cotes_pris:
                        ex, ey = qx - px, qy - py
                        den = ux * ey - uy * ex
                        if abs(den) < 1e-12:
                            continue
                        tc = (px * ey - py * ex) / den
                        sc = (px * uy - py * ux) / den
                        if 0 <= sc <= 1 and b_ < tc < ds[i] - t_:
                            if max(tc - 2 - b_, ds[i] - t_ - tc - 2) < L_:
                                ds[i] = tc + 2 + L_ + t_
            if n == 2 and not all(sur_axe(a_) for a_ in c):
                ds = [max(ds)] * 2
            if n >= 3:
                ds = [max(ds)] * n
                tour_ = sorted(range(n), key=lambda i: (c[i] - 90) % 360)        # les voisins dans le tour, pas dans l'ordre d'écriture
                for _ in range(400):
                    ok = True
                    for k_ in range(n):
                        i, j = tour_[k_], tour_[(k_ + 1) % n]
                        pi_, pj = TR.pt(ds[i], c[i]), TR.pt(ds[j], c[j])
                        if math.hypot(pi_[0] - pj[0], pi_[1] - pj[1]) < tt[i] + tt[j] + 14:
                            ok = False
                        if not cote_convient(pi_, pj, tt[i], tt[j]):
                            ok = False
                    if ok:
                        break
                    ds = [d_ * 1.01 for d_ in ds]
            return ds

        rr, tt = est_ouest(c, o["r"]), est_ouest(c, o["r_tout"])      # RG-10 : à l'est et à l'ouest, la même taille
        return c, distances(c, tt, plus), rr, tt, plus

    def distance_gardee(self, ang, x, t, L, depart):
        cle = (ang, id(x), round(t, 3), round(L, 3), round(depart, 3))
        if cle not in self._distances:
            self._distances[cle] = self.distance_membre(ang, x, t, L, depart)
        return self._distances[cle]

    def cotes_d_orbite(self, c, ds):
        n = len(c)
        if n < 3:
            return []
        pts = [TR.pt(d_, a_) for a_, d_ in zip(c, ds)]
        tour_ = sorted(range(n), key=lambda i: (c[i] - 90) % 360)
        return [(pts[tour_[j]], pts[tour_[(j + 1) % n]]) for j in range(n)]

    def place_convient(self, o, essai, pris, cotes_pris):
        """RG-09 bis, RG-29 : la place essayée est-elle libre ? net (correction du 23 décembre, Rayon astral) : aucun cercle ne tombe non
        plus sur un côté du polygone d'une autre orbite : on croirait qu'il en fait partie. Le côté passe à côté de lui, ou franchement sous
        lui, loin de son centre (RG-29, 24 décembre)."""
        c, ds, rr, tt, plus = essai
        exterieurs = self.satellites_exterieurs(o["niveau"])

        def libre(x, ang, t, d, r_x):
            for (aa, rr_, dd, rv, x2) in pris:
                if math.hypot(*(a - b for a, b in zip(TR.pt(d, ang), TR.pt(dd, aa)))) < t + rr_ + 10:
                    # RG-28 (24 décembre) : le grand rond qui contient un cercle et ses satellites est trop prudent ; on compare les vrais cercles
                    if x2 is None or any(math.hypot(x_ - x3, y_ - y3) < r_ + r3 + 10 for x_, y_, r_ in self.cercles_membre(x, ang, d, taille=r_x)
                                         for x3, y3, r3 in self.cercles_membre(x2, aa, dd, taille=rv)):
                        return False
                # (ni sur le nom que ce trait porte, qui a une hauteur)
                # un cercle ne se pose pas sur le trait d'une autre orbite, ni un trait sur un cercle : le trait du plus lointain passe à côté du
                # plus proche ; celui du plus proche s'arrête à lui, avant le plus lointain
                loin_, pres_ = (t, d), (rr_, dd)
                if x2 is not None:
                    loin_, pres_ = ((0.0, d), (rr_, dd)) if d - t > dd else ((t, d), (0.0, dd)) if dd - rr_ > d else (loin_, pres_)
                if ecart(ang, aa) < max(math.degrees(math.asin(min(1, (t_ + 6 + (abs(H_HAUT - H_BAS) / 2 * AK_TRAIT if x2 is not None else 0.0)) / d_))) if t_ else 0.0 for t_, d_ in (loin_, pres_)):
                    return False
            for x_, y_, r_, g_ in self.obstacles_sg:         # le sous-glyphe et ses cercles d'orbite
                px_, py_ = TR.pt(d, ang)
                if math.hypot(px_ - x_, py_ - y_) < t + r_ + 10:
                    return False
            for a_s, r_s, rm in exterieurs:       # le trait ne passe pas sur un satellite d'un anneau extérieur
                if ecart(ang, a_s) < math.degrees(math.asin(min(1, (r_s + LARGEUR_LIEN / 2 + 2) / rm))):
                    return False
            return True
        # RG-29 (22 décembre) : le polygone d'une orbite n'a pas à contenir les autres orbites ; il ne passe pas par le centre
        # d'un cercle d'une autre orbite (on croirait que ce cercle en fait partie), ni sur un sous-glyphe ; les traits se croisent
        cotes_c = self.cotes_d_orbite(c, ds)
        # un cercle vide n'a pas de tracé : ce qu'on voit de lui, ce sont ses mots, jusqu'à leur bord (Molosse fidèle, lot 4 de 5e)
        rr = [r_ + x.epaisseur_texte() if not isinstance(x, Pile) and x.vide else r_ for x, r_ in zip(o["membres"], rr)]
        # RG-29 (24 décembre, second message) : un côté peut passer SOUS un cercle d'une autre orbite, comme sous la pile
        miens = [a_ for x, ang, d_, r_ in zip(o["membres"], c, ds, rr) for a_ in self.cercles_a_eviter(x, ang, d_, r_)]
        if any(not cote_et_cercle(p, q, *a_) for a_ in miens for p, q in cotes_pris):
            return False
        autres = [a_ for (aa, rr_, dd, rv, x2) in pris if x2 is not None for a_ in self.cercles_a_eviter(x2, aa, dd, rv)] + self.cercles_sg
        if any(not cote_et_cercle(p, q, *a_) for a_ in autres for p, q in cotes_c):
            return False
        # chaque côté garde, entre tout ce qui passe au-dessus de lui, une portion assez longue pour le nom de son étage
        tous_ = [a_[:3] for a_ in miens + autres]
        mot_ = max([largeur(unites([o_["critere"]]), AK_TRAIT) for o_ in self.orbites if len(o_["membres"]) >= 3] or [0.0]) + 2 * TROU + 2 * MARGE_MOT
        if any(portion_visible(p, q, tous_ + [(0.0, 0.0, self.r_anneaux())]) < mot_ for p, q in cotes_c + cotes_pris if self.cote_croise(p, q, tous_)):
            return False
        if any(G.dist_point_segment(x_, y_, *p, *q) < r_ + 6 for (x_, y_, r_, g_) in self.obstacles_sg if g_ == "pile" for p, q in cotes_c):
            return False
        return all(libre(x, ang, t, d_, r_) for x, ang, t, d_, r_ in zip(o["membres"], c, tt, ds, rr))

    def cercles_membre(self, x, ang, d, mots=True, taille=0.0):
        """Les vrais cercles (x, y, rayon) d'un membre d'orbite posé à l'angle ang et à la distance d : le sien, puis ses satellites, à leur place
        (repère SVG de la pile)."""
        cle = ("cercles", id(x), round(ang, 2))
        if cle not in self._distances:
            retour = (ang + 180) % 360
            corps, sats = self.corps_membre(x, retour)
            if not isinstance(x, Pile):
                poses = list(x.satellites) + list(x.symboles)
                angs = [angle_de(sx, -sy) for sx, sy, _ in sats]
                sats = [(x_, -y_, r_ - 2.5) for s, a_ in zip(poses, angs) for x_, y_, r_ in self.disques_de(s, *G.pt_math(0.0, 0.0, x.r_formes + x.trace(), a_))]
                # les mots d'un satellite complexe qui finit par un cercle vide ou une étiquette débordent de son dernier tracé
                sats += [(*(lambda q: (q[0], -q[1]))(G.pt_math(0.0, 0.0, x.r_formes + x.trace(), a_)), max(b_.get("rext_texte", 0) or 0 for b_ in s.anneaux))
                         for s, a_ in zip(poses, angs) if isinstance(s, Pile) and max(b_.get("rext_texte", 0) or 0 for b_ in s.anneaux) > s.r_pile]
                # leurs places réelles, aux tours où elles ont gêné une autre orbite (conflits_reels) : elles remplacent l'estimation
                reels = self.m.extra.get(("poses", x.id, round(ang)))
                if reels:
                    sats = [(sx, -sy, r_s, r_t) for sx, sy, r_s, r_t in sorted(reels)]
            self._distances[cle] = corps, sats
        corps, sats = self._distances[cle]
        px, py = TR.pt(d, ang)
        return [(px, py, max(corps, taille))] + [(px + v[0], py - v[1], v[2 if mots else -1]) for v in sats]

    def conflits_reels(self):
        """Une orbite se place avant que ses satellites aient leurs angles définitifs (le trait et les côtés qui arrivent les déplacent). Une fois tout
        posé, si l'un d'eux touche un cercle d'une autre orbite, ou se trouve sur un de ses côtés, le tour suivant compte cette place réelle."""
        tous = []
        for o in self.orbites:
            for x, ang, d, r_ in zip(o["membres"], o["angles"], o["dists"], o["rs"]):
                if isinstance(x, Pile):
                    sats = []
                else:
                    sats = self.disques_reels(x, x.r_formes + x.trace(), 0.0, 0.0)
                px, py = TR.pt(d, ang)
                tous.append((o, x, ang, [(px, py, r_, r_)] + [(px + v[0], py + v[1], v[2], v[3]) for v in sats], r_))
        for i, (o, x, ang, cs, r_) in enumerate(tous):
            for o2, x2, ang2, cs2, r2 in tous[:i]:
                if o2 is not o and any(math.hypot(a[0] - b[0], a[1] - b[1]) < a[2] + b[2] + 4 for a in cs for b in cs2):
                    self.noter_poses(x, ang)
                    self.noter_poses(x2, ang2)
        for o, x, ang, cs, r_ in tous:
            for o2 in self.orbites:
                if o2 is not o and any(not cote_et_cercle(p, q, c_[0], c_[1], c_[3], False) for p, q in self.cotes_d_orbite(o2["angles"], o2["dists"])
                                       for c_ in cs[1:] if math.hypot(c_[0] - cs[0][0], c_[1] - cs[0][1]) + c_[3] > r_ + 1):
                    self.noter_poses(x, ang)

    def disques_reels(self, c, rm, x, y):
        """Les satellites et symboles posés sur c, et les leurs, à leur place définitive : (x, y, rayon avec ses mots, rayon du tracé), relatifs au centre du cercle d'orbite."""
        out = []
        for s, a_s in zip(list(c.satellites) + list(c.symboles), c.angles_sat):
            px, py = G.pt_math(x, y, rm, a_s)
            if isinstance(s, str):
                out.append((px, py, R_SYMBOLE, R_SYMBOLE))
            elif isinstance(s, Pile):
                out.append((px, py, max([s.r_pile] + [b_.get("rext_texte", 0) or 0 for b_ in s.anneaux]), s.r_pile))
                for a in s.anneaux:
                    if a.get("cercle") is not None:
                        out += s.disques_reels(a["cercle"], a["rmid"], px, py)
            else:
                out.append((px, py, max(s.r_out, s.r_texte + (4.0 if s.etiquette else 0.0)), s.r_out))
                out += self.disques_reels(s, s.r_base + s.trace(), px, py)
        return out

    def noter_poses(self, x, ang):
        if not isinstance(x, Pile) and x.angles_sat:
            self.m.poses_vues[("poses", x.id, round(ang))] = {tuple(round(v, 1) for v in d_) for d_ in self.disques_reels(x, x.r_formes + x.trace(), 0.0, 0.0)}

    def cercles_a_eviter(self, x, ang, d, r):
        """RG-29 : ce qu'un côté d'une autre orbite ne doit ni viser ni longer : (x, y, rayon, sans papier) du cercle et de ceux de ses satellites
        qui dépassent de lui (un côté qui passe par le centre d'un tel satellite semble s'y attacher aussi)."""
        (px, py, corps), *sats = self.cercles_membre(x, ang, d, mots=False)
        return [(px, py, r, not isinstance(x, Pile) and x.vide, True)] + [(sx, sy, r_s, False) for sx, sy, r_s in sats if math.hypot(sx - px, sy - py) + r_s > r + 1]

    @staticmethod
    def cote_croise(p, q, cercles):
        """Le côté passe-t-il sous un cercle qui n'est pas à l'un de ses bouts ?"""
        return any(G.dist_point_segment(x, y, *p, *q) < r and min(math.hypot(x - p[0], y - p[1]), math.hypot(x - q[0], y - q[1])) > 1 for x, y, r in cercles)

    def ajouter_place(self, o, essai, pris, cotes_pris):
        c, ds, rr, tt, plus = essai
        return pris + [(a_, t_, d_, r_, x_) for a_, t_, d_, r_, x_ in zip(c, tt, ds, rr, o["membres"])], cotes_pris + self.cotes_d_orbite(c, ds)

    def planifier_orbites(self, prio, pris):
        """RG-09 bis, RG-29 : la place de toutes les orbites, avant de les poser. Chacune à son tour prend la première place libre (Impacts,
        Composantes, puis les autres). Si l'une n'en a pas, ou si un cercle tombe sur un trait ou un côté d'une autre orbite (on croirait qu'il
        en fait partie : correction du 23 décembre, Rayon astral), on cherche ensemble une place à toutes, et on garde la plus
        ramassée."""
        m = self.m
        self._distances = {}
        plan, p_, k_, manque, dires = [], list(pris), list(self.cotes_pris), False, []
        for o in prio:
            cands, d_ = self.candidats_orbite(o, p_)
            dires += d_
            choix = None
            # RG-09 bis, RG-29 (paquet P001, Contrôle de l'eau) : quand aucune place n'est libre au plus près de la pile (quatre Impacts
            # sur les quatre points cardinaux, leur polygone sur les diagonales), le groupe s'éloigne sur ses diagonales, juste assez
            # pour passer à l'extérieur du polygone ; à éloignement égal, l'ordre des places ne change pas
            # (pas au premier tour, où les mesures sont encore provisoires)
            loins = range(0, 81 if m.traits_connus else 1)
            ordre_ = [(e_ * 12.0, c_) for e_ in loins for c_ in cands]
            if len(o["membres"]) == 2:             # RG-07 (24 décembre) : une paire se fait face, même un peu plus loin ; sinon les diagonales
                faces = [c_ for c_ in cands if abs(ecart(c_[0], c_[1]) - 180) < 1]
                ordre_ = [(e_ * 12.0, c_) for e_ in list(loins)[:21] for c_ in faces] + [(e_ * 12.0, c_) for e_ in loins for c_ in cands if c_ not in faces]
            for plus, c in ordre_:
                essai = self.essai_orbite(o, c, plus, k_)
                if self.place_convient(o, essai, p_, k_):
                    choix = essai
                    break
            if choix is None:
                manque = True
                choix = self.essai_orbite(o, cands[0], 0.0, k_)
                dires.append(("RG-09 bis", f"orbite {o['critere']} : aucune place libre, posée sur sa première place malgré un chevauchement"))
            elif choix[4]:
                dires.append(("RG-09 bis, RG-29", f"orbite {o['critere']} : aucune place libre au plus près ; éloignée de {choix[4]:.0f} sur "
                                                  f"{' et '.join(f'{a_:.0f}°' for a_ in choix[0])} pour passer hors du polygone"))
            if choix[4]:                           # une orbite éloignée pour en laisser passer une autre : peut-être tiennent-elles mieux autrement
                manque = True
            if len(o["membres"]) == 2 and abs(ecart(choix[0][0], choix[0][1]) - 180) > 1:      # RG-07 : une paire qui ne se fait pas face : l'autre orbite peut lui laisser l'axe
                manque = True
            if self.passages(o, choix, p_, k_):    # un côté sous un cercle : seulement si le glyphe y gagne vraiment
                manque = True
            p_, k_ = self.ajouter_place(o, choix, p_, k_)
            plan.append((o, choix))
        if manque and len(prio) > 1:
            mieux = self.places_ensemble(prio, pris)
            if mieux is not None:
                plan = self.resserrer(mieux, pris)
                dires = [d for d in dires if d[0] == "RG-07, RG-09"]
                dires.append(("RG-29, RG-09 bis", "orbites placées ensemble pour qu'aucun cercle ne tombe sur un trait ou un côté d'une autre orbite : "
                              + " ; ".join(f"{o['critere']} à {', '.join(f'{a_:.0f}°' for a_ in e_[0])}" for o, e_ in plan)))
        for d_ in dires:
            m.dire(*d_)
        m.places_orbites[self.id if not self.principal else "glyphe"] = [tuple(round(a_) for a_ in e_[0]) for o, e_ in plan]
        return plan

    def passages(self, o, essai, pris, cotes_pris):
        """RG-29 : combien de fois un côté passe sous un cercle d'une autre orbite si o prend cette place."""
        c, ds, rr, tt, plus = essai
        miens = [a_[:3] for x, ang, d_, r_ in zip(o["membres"], c, ds, rr) for a_ in self.cercles_a_eviter(x, ang, d_, r_)[:1]]
        autres = [a_[:3] for (aa, rr_, dd, rv, x2) in pris if x2 is not None for a_ in self.cercles_a_eviter(x2, aa, dd, rv)[:1]]
        return (sum(G.dist_point_segment(x, y, *p, *q) < r for x, y, r in miens for p, q in cotes_pris)
                + sum(G.dist_point_segment(x, y, *p, *q) < r for x, y, r in autres for p, q in self.cotes_d_orbite(c, ds)))

    def resserrer(self, plan, pris):
        """RG-28, RG-29 : la recherche d'ensemble éloigne une orbite par grands pas ; une fois les places choisies, chacune revient au plus près
        que les autres permettent (par pas de 4), sans nouveau passage sous un cercle."""
        plan = list(plan)
        for _ in range(2):
            for i in sorted(range(len(plan)), key=lambda i_: max(plan[i_][1][1])):       # de la plus proche de la pile à la plus lointaine
                o, essai = plan[i]
                p_, k_ = list(pris), list(self.cotes_pris)
                for j, (o2, e2) in enumerate(plan):
                    if j != i:
                        p_, k_ = self.ajouter_place(o2, e2, p_, k_)
                plus = 0.0
                while plus < essai[4]:
                    neuf = self.essai_orbite(o, essai[0], plus, k_)
                    if (max(neuf[1]) < max(essai[1]) - 0.5 and self.place_convient(o, neuf, p_, k_)
                            and self.passages(o, neuf, p_, k_) <= self.passages(o, essai, p_, k_)):
                        plan[i] = (o, neuf)
                        break
                    plus += 4.0
        return plan

    def places_ensemble(self, prio, pris, par_orbite=6, loin=False):
        """Toutes les orbites à la fois : chaque répartition de chacune, au plus près, ou éloignée juste assez ; un polygone peut aussi
        s'écarter un peu pour laisser passer un cercle au-dedans. Rend le plan le moins étendu (une place moins bonne dans l'ordre de RG-09
        compte 4 % de plus, un côté sous un cercle, compté par centaines dans le rang, 8 % : il faut qu'il fasse gagner de la place), ou None."""
        meilleur, essais = [None, float("inf")], {}

        def cout(plan):
            x = y = self.r_ext
            for o, (c, ds, rr, tt, plus), rang in plan:
                for a_, d_, t_ in zip(c, ds, tt):
                    px, py = TR.pt(d_, a_)
                    x, y = max(x, abs(px) + t_), max(y, abs(py) + t_)
            return x * y * (1 + 0.04 * sum(rang % 100 for o, e_, rang in plan)) * (1 + 0.08 * sum(rang // 100 for o, e_, rang in plan))

        def suite(i, plan, p_, k_):
            if plan and cout(plan) >= meilleur[1]:
                return
            if i == len(ordre):
                meilleur[:] = [list(plan), cout(plan)]
                return
            o = ordre[i]
            poly = len(o["membres"]) >= 3        # RG-09 bis (24 décembre) : une paire va est-ouest, sinon nord-sud, sinon sur les diagonales ; l'orbite qui a la priorité garde les axes
            gardes = 0
            cands = list(enumerate(self.candidats_orbite(o, p_)[0][:24]))
            if loin:                            # au second essai, d'abord une répartition par jeu d'angles, puis les permutations
                vus, neufs, redits = set(), [], []
                for rc in cands:
                    jeu = tuple(sorted(round(a_) % 360 for a_ in rc[1]))
                    (redits if jeu in vus else neufs).append(rc)
                    vus.add(jeu)
                cands = neufs + (redits if len(prio) < 3 else [])
            for rang, c in cands:
                if gardes >= (4 if loin else par_orbite):
                    break
                trouve = False
                for plus in ((ECARTS_LOIN if loin else ECARTS) if poly else [12.0 * e_ for e_ in range(41)]):
                    cle = (id(o), tuple(c), plus) if poly else None         # à trois et plus, la distance ne dépend pas des autres
                    if cle is None or cle not in essais:
                        essais[cle] = self.essai_orbite(o, c, plus, k_)
                    essai = essais[cle]
                    if self.place_convient(o, essai, p_, k_):
                        trouve = True
                        # RG-07 : deux cercles en miroir de tailles différentes comptent autant que trois rangs
                        inegales = sum(1 for i_ in range(len(c)) for j_ in range(i_ + 1, len(c)) if abs(math.cos(math.radians(c[i_]))) > 0.02
                                       and ecart(c[i_], 180 - c[j_]) < 1 and max(o["r"][i_], o["r"][j_]) > SEMBLABLE * min(o["r"][i_], o["r"][j_]) + 0.5)
                        suite(i + 1, plan + [(o, essai, min(rang, 8) + 100 * self.passages(o, essai, p_, k_) + 3 * inegales + (10 + 35 * any(len(o_['membres']) == 2 for o_ in prio[prio.index(o) + 1:]) if len(c) == 2 and abs(ecart(c[0], c[1]) - 180) > 1 else 0))], *self.ajouter_place(o, essai, p_, k_))
                        if not poly:
                            break
                gardes += trouve
        for ordre in ([o for o in prio], sorted(prio, key=lambda o: len(o["membres"]) < 3)):
            suite(0, [], list(pris), list(self.cotes_pris))
        if meilleur[0] is None:                 # des orbites chargées (Emprisonnement, Manoir somptueux) : l'une passe plus loin
            return None if loin else self.places_ensemble(prio, pris, par_orbite, loin=True)
        return sorted(((o, e_) for o, e_, rang in meilleur[0]), key=lambda x: prio.index(x[0]))

    def placer_orbite(self, o, choix):
        m, ox, oy = self.m, self.ox, self.oy
        n = len(o["membres"])
        choisi, dists, rs, tout, plus = (list(v) if isinstance(v, (list, tuple)) else v for v in choix)
        if n >= 3:
            # les cercles dans l'ordre du tour (depuis le nord, dans le sens direct) : le polygone joint des voisins
            tour_ = sorted(range(n), key=lambda i: (choisi[i] - 90) % 360)
            for cle_ in ("membres", "r", "r_tout"):
                o[cle_] = [o[cle_][i] for i in tour_]
            choisi, dists, rs, tout = ([v[i] for i in tour_] for v in (choisi, dists, rs, tout))
        o["angles"], o["dists"], o["rs"] = choisi, dists, rs
        o["bords"] = [self.bord_sur(a_) for a_ in choisi]
        if n >= 3:
            pts_o = [TR.pt(d_, a_) for a_, d_ in zip(choisi, dists)]
            self.cotes_pris += [(pts_o[j], pts_o[(j + 1) % n]) for j in range(n)]
        o["r_niveau"] = self.r_depart(o["niveau"])
        for x, ang, r, t, dist in zip(o["membres"], choisi, rs, tout, dists):
            px, py = TR.pt(dist, ang)
            cx, cy = ox + px, oy + py
            if isinstance(x, Pile):
                x.placer(cx, cy, arrivee=(ang + 180) % 360)
                m.ancres[x.id] = {"x": cx, "y": cy, "r": x.r_pile, "genre": "orbite", "pile": self, "niveau": o["niveau"], "orbite_obj": x}
                m.disques.append(Disque(x.id, cx, cy, x.r_pile, "cercle d'orbite", self.ascendants + ((self.id,) if self.id else ())))
            else:
                x.cx, x.cy = cx, cy
                if r > x.r_formes + x.r_bande:              # RG-10 : même taille à l'est et à l'ouest
                    x.r_formes = r - x.r_bande
                m.ancres[x.id] = {"x": cx, "y": cy, "r": x.r_formes + x.r_bande, "genre": "orbite", "pile": self, "niveau": o["niveau"], "orbite_obj": x}
                m.disques.append(Disque(x.id, cx, cy, x.r_formes + x.r_bande, "cercle d'orbite", x.ascendants))
                arrivees = [(ang + 180) % 360]
                if n >= 3:                                   # les côtés du polygone arrivent vers ses voisins
                    j = choisi.index(ang)
                    for jj in ((j - 1) % n, (j + 1) % n):
                        qx, qy = TR.pt(dists[jj], choisi[jj])
                        arrivees.append(angle_de(ox + qx - cx, oy + qy - cy))
                self.placer_satellites(x, cx, cy, x.r_formes, x.r_formes + x.trace(), x.r_formes + x.r_bande, None, None, None,
                                       prec=0, arrivee=arrivees)
        # les satellites, à leur vraie place, ne mordent pas la pile (mesurés avant la pose, ils pouvaient être ailleurs) : on éloigne au tour suivant
        for x, ang, dist in zip(o["membres"], choisi, dists):
            if isinstance(x, Pile) or not (x.satellites or x.symboles):
                continue
            ux, uy = TR.pt(1.0, ang)
            besoin = 0.0
            for s, a_s in zip(list(x.satellites) + list(x.symboles), x.angles_sat):
                sx, sy = TR.pt(x.r_formes + x.trace(), a_s)
                for px, py, r_s in self.disques_de(s, sx, sy):
                    qx, qy = px, py
                    us, R = ux * qx + uy * qy, self.r_anneaux() + r_s + JEU
                    disc = us * us - (qx * qx + qy * qy) + R * R
                    if disc > 0:
                        besoin = max(besoin, -us + math.sqrt(disc))
            if besoin > dist + 0.5:
                m.sg_besoin[("trait", x.id)] = max(m.sg_besoin.get(("trait", x.id), 0.0), besoin)
        # SY-03 amendé (RG-02) : un trait de structure dans l'axe d'une branche est signalé, sans rien tourner
        for ang in choisi:
            for k, a in enumerate(self.anneaux):
                c = a.get("cercle")
                if c is None or k <= o["niveau"]:
                    continue
                for kind, arg, rot in c.val.spec:
                    bras = [rot, rot + 180] if kind == "line" else [rot + 90 * j for j in range(4)] if kind == "cross" else []
                    if any(ecart(ang, b) < 3 for b in bras):
                        m.dire("RG-02", f"le trait de l'orbite {o['critere']} (à {ang:.0f}°) tombe dans l'axe d'une branche de « {c.id} »")
                    if kind == "poly" and any(ecart(ang, rot + 360 * j / arg) < 2 for j in range(arg)):
                        m.dire("RG-02", f"le trait de l'orbite {o['critere']} (à {ang:.0f}°) tombe sur un sommet de « {c.id} » (signalé, rien n'est tourné)")
        self.au_niveau(o["niveau"], ("traits", o))

    def placer_satellites(self, c, cx, cy, rin, rmid, rout, k, suivant, rsuiv, prec=0, arrivee=None):
        """S-14, S-15, S-16, SY-24, RG-06, RG-07 : voir angles_satellites."""
        m = self.m
        autres = list(c.satellites)
        syms = list(c.symboles)
        rayons = [self.rayon_sat(s) for s in autres] + [R_SYMBOLE + 2.5] * len(syms)
        tous = autres + [("sym", s) for s in syms]

        def couvert(ang, r):
            """tracé caché par un satellite posé à cet angle (formes du cercle et de l'anneau suivant ; gen_glyphs.resolve_ns)"""
            px, py = TR.pt(rmid, ang)
            tot = 0
            for (spec, rr, lo) in [(c.val.spec, rin, prec)] + ([(suivant.val.spec, rsuiv, rout)] if suivant else []):
                for (x1, y1), (x2, y2) in TR.strokes(rr, spec):
                    for t in range(101):
                        x, y = x1 + (x2 - x1) * t / 100, y1 + (y2 - y1) * t / 100
                        if lo <= math.hypot(x, y) <= rr and math.hypot(x - px, y - py) <= r + 2.5:
                            tot += 1
            for arr in ([] if arrivee is None else (arrivee if isinstance(arrivee, (list, tuple)) else [arrivee])):
                if ecart(ang, arr) < math.degrees(math.asin(min(1, (r + 2) / max(rmid, r + 2)))) + 1:
                    tot += 1000                               # il cacherait le trait qui arrive
            return tot

        angles = angles_satellites(c, rayons[:len(autres)], couvert, m, sommets=self.sommets_a_eviter(c), eviter=self.voisins_rg30(c),
                                   dehors=self.dehors(c))
        prevus = self.motif(c)
        if autres and len(prevus) == len(angles) and any(ecart(a, b) > 0.5 for a, b in zip(angles, prevus)):
            # RG-24 : le cercle a été mesuré avec d'autres places ; si celles-ci cachent une forme que les autres laissent lire, on les garde
            rf_ = rin - (c.retrait() if c.place == "satellite" else 0.0)
            lu = lambda A: self.forme_illisible(c, rf_, [(x, y, rr, "satellite") for s, a in zip(autres, A)
                                                         for x, y, rr in self.disques_de(s, *G.pt_math(0.0, 0.0, rmid, a))]) is None
            if not lu(angles) and lu(prevus) and sum(couvert(a, r) >= 1000 for a, r in zip(prevus, rayons)) <= sum(couvert(a, r) >= 1000 for a, r in zip(angles, rayons)):
                angles = list(prevus)
        c.angles_sat = list(angles)
        m.angles_vus[c.id] = tuple(round(a, 1) for a in angles)
        # RG-24 : les sommets qu'aucune répartition permise n'évite (le satellite est posé dessus) ; dit au contrôle du dessin
        c.sommets_inevitables = [a for a, *_ in c.sommets_polygones(1.0) if any(ecart(a, s) < 1.5 for s in angles)]
        c.rayons_sat = list(rayons)
        for s, ang, r in zip(tous, angles, rayons):
            sx, sy = G.pt_math(cx, cy, rmid, ang)
            if isinstance(s, tuple):
                m.disques.append(Disque(f"symbole {s[1]} de {c.id}", sx, sy, R_SYMBOLE, "symbole", c.ascendants + (c.id,)))
                c.__dict__.setdefault("pos_syms", []).append((s[1], sx, sy))
                continue
            if isinstance(s, Pile):
                s.placer(sx, sy, arrivee=None)
                m.ancres[s.id] = {"x": sx, "y": sy, "r": s.r_pile, "genre": "complexe", "pile": self, "niveau": k if k is not None else 0,
                                  "porteur": c.id, "porteur_obj": c}
                m.disques.append(Disque(s.id, sx, sy, s.r_pile, "satellite complexe", c.ascendants + (c.id,)))
                continue
            s.cx, s.cy, s.angle = sx, sy, ang
            m.ancres[s.id] = {"x": sx, "y": sy, "r": s.r_out, "genre": "satellite", "pile": self, "niveau": k if k is not None else 0,
                              "porteur": c.id, "porteur_obj": c, "id_obj": s.id}
            m.disques.append(Disque(s.id, sx, sy, s.r_out, "satellite", s.ascendants, s.r_texte + 4.0 if s.etiquette else 0.0))
            self.placer_satellites(s, sx, sy, s.r_base, s.r_base + s.trace(), s.r_out, k, None, None, prec=0)

    def au_niveau(self, k, chose):
        self.niveaux.setdefault(k, []).append(chose)

    # -------------------------------------------------------------- les traits d'orbite (RS-04), préparés avant la peinture
    def preparer_traits(self, o):
        m, ox, oy = self.m, self.ox, self.oy
        o["traits"] = []
        for j, (x, ang, r, dist) in enumerate(zip(o["membres"], o["angles"], o["rs"], o["dists"])):
            if getattr(x, "sans_trait", False):
                continue                                  # un lien « choix » ou « hasard » remplace le trait simple
            niv = self.anneaux[o["niveau"]].get("cercle")
            if self.cache_un_bras(o, ang) and m.ancres.get(x.id):
                # RL-04 (23 décembre) : ce trait recouvrirait un 1 ou un 2 d'un anneau extérieur : il prend le tracé d'un lien
                a_ = {"genre": "anneau", "x": ox, "y": oy, "cx": ox, "cy": oy, "r": o["r_niveau"], "pile": self, "niveau": o["niveau"]}
                info = m.preparer_bande(a_, m.ancres[x.id], o["critere"], False, f"trait:{id(o)}:{j}", niv.id if niv is not None else o["critere"], x.id,
                                        prop=proprietaires(x), attacher=False)
                if info is not None:
                    info.update({"membre": x, "ang": ang, "dist": dist, "x1": info["p"][0], "y1": info["p"][1], "x2": info["q"][0], "y2": info["q"][1]})
                    o["traits"].append(info)
                    continue
            p1 = TR.pt(o["r_niveau"], ang)
            fin = dist - (x.r_pile if isinstance(x, Pile) else self.bord_cercle(x))
            p2 = TR.pt(fin, ang)
            seg = {"cle": f"trait:{id(o)}:{j}", "forme": "seg", "x1": ox + p1[0], "y1": oy + p1[1], "x2": ox + p2[0], "y2": oy + p2[1],
                   "ep": EP_S, "membre": x, "ang": ang, "dist": dist, "pile": self,
                   "proprietaires": proprietaires(x) | ({niv.id} if niv is not None else set())}
            m.ajouter_structure(seg)
            o["traits"].append(seg)
        o["cotes"] = []
        n = len(o["membres"])
        if n >= 3:
            pts = [(ox + TR.pt(d_, a)[0], oy + TR.pt(d_, a)[1]) for a, d_ in zip(o["angles"], o["dists"])]
            for j in range(n):
                (ax, ay), (bx, by) = pts[j], pts[(j + 1) % n]
                ra, rb = o["rs"][j], o["rs"][(j + 1) % n]
                x1m, x2m = o["membres"][j], o["membres"][(j + 1) % n]
                ra = x1m.r_pile if isinstance(x1m, Pile) else ra
                rb = x2m.r_pile if isinstance(x2m, Pile) else rb
                L = math.hypot(bx - ax, by - ay) or 1
                ux, uy = (bx - ax) / L, (by - ay) / L
                seg = {"cle": f"cote:{id(o)}:{j}", "forme": "seg", "x1": ax + ux * ra, "y1": ay + uy * ra, "x2": bx - ux * rb, "y2": by - uy * rb,
                       "ep": EP_S, "proprietaires": proprietaires(x1m) | proprietaires(x2m), "pile": self,
                       "t_milieu": L / 2 - ra}     # le milieu du côté entre les centres : les noms des côtés restent en miroir
                # RG-27 : le milieu de ce qui s'en voit, d'un cercle (ou de son satellite) à l'autre
                va = self.bout_pose(x1m, angle_de(bx - ax, by - ay), abs(H_HAUT - H_BAS) / 2 * AK_TRAIT)
                vb = self.bout_pose(x2m, angle_de(ax - bx, ay - by), abs(H_HAUT - H_BAS) / 2 * AK_TRAIT)
                seg["_vu"] = (L, ra, max(va, ra), max(vb, rb))
                m.ajouter_structure(seg)
                o["cotes"].append(seg)
            for j, seg in enumerate(o["cotes"]):
                L, ra, va, vb = seg["_vu"]
                milieu = (va + L - vb) / 2
                a1, a2 = o["angles"][j], o["angles"][(j + 1) % n]
                for j2, autre in enumerate(o["cotes"]):          # RG-04 : la même place que sur le côté qui lui fait miroir
                    if ecart(o["angles"][j2], B.miroir(a2)) < 0.5 and ecart(o["angles"][(j2 + 1) % n], B.miroir(a1)) < 0.5:
                        L2, _, va2, vb2 = autre["_vu"]
                        milieu = (milieu + L2 - (va2 + L2 - vb2) / 2) / 2
                if abs(milieu - L / 2) > 0.15 * (L - va - vb):       # sinon le milieu entre les centres, à peu près le même
                    seg["t_milieu"] = milieu - ra

    def cache_un_bras(self, o, ang):
        """RL-04 (23 décembre) : le trait de l'orbite o, à l'angle ang, recouvrirait le trait d'un 1 ou un bras d'un 2 d'un anneau
        extérieur au sien (il passe par-dessus ces anneaux, RS-02 bis)."""
        return any(ecart(ang, b_) < 3 for a in self.anneaux[o["niveau"] + 1:] if a.get("cercle") is not None and not a["cercle"].vide
                   for b_ in angles_bras(a["cercle"].val.spec))

    def peindre_traits(self, o):
        """RS-04 : chaque cercle d'orbite relié à la pile par un trait simple qui porte le nom de l'étage, du niveau de l'étage,
        par-dessus les anneaux extérieurs ; à partir de trois cercles, le polygone qui les joint, le nom sur chaque côté.
        RT-03 bis : le trait s'interrompt pour son nom, et là où il passe sur une annotation déjà peinte (un mot d'anneau,
        un angle complet, un arc)."""
        m = self.m
        u = unites([o["critere"]])
        for x, ang, dist in zip(o["membres"], o["angles"], o["dists"]):       # pour le contrôle du dessin (RG-29) : à quelle orbite est ce cercle
            px, py = TR.pt(dist, ang)
            m.emit("", {"t": "place", "cx": self.ox + px, "cy": self.oy + py, "r": x.r_pile if isinstance(x, Pile) else x.r_formes + x.r_bande,
                        "id": getattr(x, "id", None), "orbite": str(id(o)), "critere": o["critere"], "vide": not isinstance(x, Pile) and x.vide})
        for seg in o["traits"]:
            # le nom sur la partie du trait hors de la pile
            x1, y1, x2, y2 = seg["x1"], seg["y1"], seg["x2"], seg["y2"]
            L = math.hypot(x2 - x1, y2 - y1) or 1
            t0 = max(0.0, (self.bord_trait(seg["ang"]) + 2) - o["r_niveau"])    # RG-28 : son mot hors de la pile, sur ce rayon
            # RL-04, RG-13 : un satellite posé au pied du trait passe par-dessus : le mot se centre sur ce qui reste visible
            t1 = min(L, seg["dist"] - self.bout_pose(seg["membre"], (seg["ang"] + 180) % 360) - o["r_niveau"])
            a_niv = self.anneaux[o["niveau"]].get("cercle")
            if seg.get("p") is not None:                 # RL-04 : un trait d'orbite qui a pris le tracé d'un lien
                m.peindre_lien(seg, quoi="trait d'orbite")
                pose = seg.get("pose", True)
            else:
                pose = self.trait_annote(seg, u, t0, t1, "trait d'orbite", o["critere"], sauf_groupes=(f"annotation:{a_niv.id}",) if a_niv else ())
            if not pose:
                # RG-29, RS-04 : le polygone d'une orbite posée après celle-ci coupe le trait, et son mot n'a de place ni d'un côté ni
                # de l'autre : au tour suivant du dessin, le cercle s'éloigne juste assez pour que le mot tienne au-delà
                ux, uy = (x2 - x1) / L, (y2 - y1) / L
                coupes = []
                for s in m.structures:
                    if str(s.get("cle", "")).startswith("cote:"):
                        coupes += [(px - x1) * ux + (py - y1) * uy for px, py, rad in s["_pts"]
                                   if abs(-(px - x1) * uy + (py - y1) * ux) < rad + EP_S + 0.5 and 0 <= (px - x1) * ux + (py - y1) * uy <= t1]
                coupes += [b_ for a_, b_ in self.bouts_caches(seg, x1, y1, ux, uy, t0, t1) if b_ <= t1]
                if coupes:
                    besoin = seg["dist"] + max(coupes) + 2 + largeur(u, AK_TRAIT) + 2 * TROU + 2 * MARGE_MOT - t1
                    if besoin > seg["dist"] + 0.5:
                        k_ = ("trait", getattr(seg["membre"], "id", None))
                        m.sg_besoin[k_] = max(m.sg_besoin.get(k_, 0.0), besoin)

    def peindre_cotes(self, o):
        """RG-29 (24 décembre) : les côtés du polygone d'une orbite, peints avant la pile : ils passent sous elle. Le nom de l'étage s'écrit
        sur ce qui en reste à l'extérieur : une copie par portion (RG-27)."""
        m = self.m
        u = unites([o["critere"]])
        for j, seg in enumerate(o["cotes"]):
            # RG-27 (lot 1 de 5e, Tempête vengeresse) : le nom d'un côté s'écrit sur ce qui s'en voit, d'un satellite à l'autre ; s'il n'a
            # pas la place, l'orbite s'éloigne juste assez au tour suivant
            L, ra, va, vb = seg["_vu"]
            t0, t1 = va - ra, L - vb - ra
            if not self.trait_annote(seg, u, t0, t1, "côté de polygone", o["critere"]):
                x1, y1, x2, y2 = seg["x1"], seg["y1"], seg["x2"], seg["y2"]
                Ls = math.hypot(x2 - x1, y2 - y1) or 1
                debut_, plus_long = t0, 0.0            # la plus longue portion qui reste visible
                for a_, b_ in sorted(self.bouts_caches(seg, x1, y1, (x2 - x1) / Ls, (y2 - y1) / Ls, t0, t1)) + [(t1, t1)]:
                    plus_long, debut_ = max(plus_long, a_ - debut_), max(debut_, b_)
                manque = largeur(u, AK_TRAIT) + 2 * TROU + 2 * MARGE_MOT + 2 - plus_long
                demi = ecart(o["angles"][j], o["angles"][(j + 1) % len(o["angles"])]) / 2
                if manque > 0 and demi > 1:
                    k_ = ("trait", getattr(o["membres"][j], "id", None))
                    m.sg_besoin[k_] = max(m.sg_besoin.get(k_, 0.0), o["dists"][j] + manque / (2 * math.sin(math.radians(demi))))

    def bouts_caches(self, seg, x1, y1, ux, uy, t0, t1):
        """Les intervalles [t, t'] du trait seg que cache le papier d'un cercle d'orbite, d'une petite pile ou de leurs satellites, autres
        que ceux de ses bouts (ils se peignent tous après les traits de la pile)."""
        out = []
        if str(seg.get("cle", "")).startswith("cote:"):       # RG-29 : la pile, et ses satellites, passent par-dessus les côtés
            for P in [self] + ([self.pile_mere] if getattr(self, "pile_mere", None) is not None else []) + [p for sg, p in self.sous_glyphes]:
                for x, y, rr in [(P.ox, P.oy, P.r_anneaux() + 3 + abs(H_HAUT - H_BAS) / 2 * AK_TRAIT)] + [(P.ox + sx, P.oy - sy, r_s) for sx, sy, r_s in P._sats_pile()]:
                    tc, d = (x - x1) * ux + (y - y1) * uy, abs(-(x - x1) * uy + (y - y1) * ux)
                    if d < rr:
                        h = math.sqrt(rr * rr - d * d)
                        if tc + h > t0 and tc - h < t1:
                            out.append((tc - h, tc + h))
        for D in self.m.disques:
            if D.quoi == "symbole" or D.id in seg.get("proprietaires", ()) or any(i in seg.get("proprietaires", ()) for i in D.dans if i):
                continue
            if D.quoi != "cercle d'orbite" and not any(o_.quoi == "cercle d'orbite" and o_.id in D.dans for o_ in self.m.disques):
                continue
            tc, d = (D.x - x1) * ux + (D.y - y1) * uy, abs(-(D.x - x1) * uy + (D.y - y1) * ux)
            rr = D.r + 2.5 + (abs(H_HAUT - H_BAS) / 2 * AK_TRAIT if str(seg.get("cle", "")).startswith("cote:") else 0.0)     # le nom a une hauteur
            if d < rr:
                h = math.sqrt(rr * rr - d * d)
                if tc + h > t0 and tc - h < t1:
                    out.append((tc - h, tc + h))
        return out

    def trait_annote(self, seg, u, t0, t1, quoi, critere, sauf_groupes=()):
        m = self.m
        x1, y1, x2, y2 = seg["x1"], seg["y1"], seg["x2"], seg["y2"]
        L = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        grp = f"{quoi}:{seg['cle']}"
        # le sens d'écriture : de gauche à droite (de haut en bas sur un trait vertical)
        sens_direct = (x2 > x1 + 0.5) or (abs(x2 - x1) <= 0.5 and y2 > y1)
        obst = m.obstacles_structures(sauf=(seg["cle"],)) + [p for it in m.geo if it["t"] == "texte" for p in it.setdefault("_pts", obstacle_points(it, 1.5))]
        w = largeur(u, AK_TRAIT)

        def chercher(t0_, t1_, milieu=None):
            if t1_ - t0_ <= w + 2 * TROU + 2:
                return None
            if milieu is None or not (t0_ + w / 2 + TROU <= milieu <= t1_ - w / 2 - TROU):
                milieu = (t0_ + t1_) / 2
            essais = sorted({round(milieu + s * k, 2) for k in range(0, int((t1_ - t0_) / 2) + 1, 2) for s in (1, -1)},
                            key=lambda c: abs(c - milieu))
            for c in essais:
                a, b = c - w / 2, c + w / 2
                # centré sur son encre, et non sur sa chasse : écrit dans un sens ou dans l'autre, le mot garde le même blanc de
                # chaque côté (relecture du 22 décembre : 8,7 contre 5,0 sur le trait écrit à rebours)
                for _ in range(2):
                    if sens_direct:
                        z, lo, hi, s0 = zone_ligne(x1, y1, x2, y2, u, AK_TRAIT, debut=a)
                        m_ = (lo + hi) / 2
                    else:
                        z, lo, hi, s0 = zone_ligne(x2, y2, x1, y1, u, AK_TRAIT, debut=L - b)
                        m_ = L - (lo + hi) / 2
                    a, b = a + (c - m_), b + (c - m_)
                if a < t0_ + TROU or b > t1_ - TROU:
                    continue
                if sens_direct:
                    z, lo, hi, s0 = zone_ligne(x1, y1, x2, y2, u, AK_TRAIT, debut=a)
                else:
                    z, lo, hi, s0 = zone_ligne(x2, y2, x1, y1, u, AK_TRAIT, debut=L - b)
                if not zone_touche(z, obst, 1.5):          # un vrai blanc entre le nom et un lien ou un autre trait
                    return (a, b)
            return None
        # RG-27 (22 décembre, capture 53) : là où un lien ou un autre trait coupe celui-ci, le trait a deux espaces libres ; le
        # nom se centre dans chacun (une copie par espace) ; sinon, une copie au milieu
        coupures = []
        for s in m.structures:
            if s.get("cle") == seg["cle"]:
                continue
            ts = [(px - x1) * ux + (py - y1) * uy for px, py, rad in s["_pts"]
                  if abs(-(px - x1) * uy + (py - y1) * ux) < rad + EP_S + 0.5 and t0 - 2 <= (px - x1) * ux + (py - y1) * uy <= t1 + 2]
            if ts and max(ts) - min(ts) < 0.9 * (t1 - t0):
                coupures.append((min(ts) - 2.0, max(ts) + 2.0))
        # RG-27 (lot 1 de 5e) : un cercle d'une autre orbite, peint après, cache un bout du trait : le nom s'écrit là où le trait se voit
        caches = self.bouts_caches(seg, x1, y1, ux, uy, t0, t1)
        coupures += caches
        espaces, debut_ = [], t0
        for a_c, b_c in sorted(coupures):
            if a_c > debut_:
                espaces.append((debut_, a_c))
            debut_ = max(debut_, b_c)
        if debut_ < t1:
            espaces.append((debut_, t1))
        places = [p for p in (chercher(a_e, b_e) for a_e, b_e in espaces) if p is not None] if len(espaces) > 1 or caches else []
        if not places and not (caches and quoi == "côté de polygone"):        # un nom ne s'écrit pas là où la pile le cacherait
            p = chercher(t0, t1, seg.get("t_milieu"))
            places = [p] if p is not None else []
        trous = []
        textes_ = []
        if not places:
            m.dire("RS-04", f"orbite {critere} : le {quoi} n'a pas de place libre pour porter le nom de l'étage")
        for a, b in places:
            if sens_direct:
                svg_txt, it_txt, (lo, hi) = ecrire_ligne(x1, y1, x2, y2, u, AK_TRAIT, debut=a, groupe=grp, quoi=f"nom d'étage ({quoi})", id=critere, mots=critere)
            else:
                svg_txt, it_txt, (lo, hi) = ecrire_ligne(x2, y2, x1, y1, u, AK_TRAIT, debut=L - b, groupe=grp, quoi=f"nom d'étage ({quoi})", id=critere, mots=critere)
                lo, hi = L - hi, L - lo
            trous.append((lo - TROU, hi + TROU))
            textes_.append((svg_txt, it_txt))
        # là où le trait passe sur une annotation déjà peinte : il s'interrompt (RG-12, RT-03 bis)
        bx0, bx1 = min(x1, x2) - 4, max(x1, x2) + 4
        by0, by1 = min(y1, y2) - 4, max(y1, y2) + 4
        for it in m.geo:
            if it["t"] == "texte" or (it["t"] == "trait" and it.get("quoi") in ("arc d'angle", "angle complet")):
                if it.get("groupe") in sauf_groupes:
                    continue
                if it["t"] == "texte":
                    zx0, zy0, zx1, zy1 = it.setdefault("_bb", G.boite_zone(it["hull"]))
                else:
                    zx0, zy0, zx1, zy1 = it["cx"] - it["r"], it["cy"] - it["r"], it["cx"] + it["r"], it["cy"] + it["r"]
                if zx1 < bx0 or zx0 > bx1 or zy1 < by0 or zy0 > by1:
                    continue
                z = it["hull"] if it["t"] == "texte" else None
                ts = []
                n = int(L)
                for k in range(n + 1):
                    px, py = x1 + ux * k, y1 + uy * k
                    if z is not None:
                        if G.dist_zone(z, px, py) < EP_S + TROU:
                            ts.append(k)
                    else:
                        d = abs(math.hypot(px - it["cx"], py - it["cy"]) - it["r"])
                        aa = angle_de(px - it["cx"], py - it["cy"])
                        if d < EP_S + TROU and (it["a0"] - 2 <= aa <= it["a1"] + 2 or it["a0"] - 2 <= aa + 360 <= it["a1"] + 2):
                            ts.append(k)
                if ts:
                    trous.append((min(ts) - 1, max(ts) + 1))
        # un trait d'orbite ou un côté de polygone ne passe pas sur un lien : il s'interrompt sous lui (le lien garde ses deux bords)
        for s in m.structures:
            if s.get("p") is None:
                continue
            ts = [k for k in range(int(L) + 1) if G.dans_poly(x1 + ux * k, y1 + uy * k, s["pts"])
                  or G.dist_point_poly(x1 + ux * k, y1 + uy * k, s["pts"]) < EP_S + 0.6]
            if ts:
                trous.append((min(ts) - 1, max(ts) + 1))
        for (a1, b1, a2, b2) in pieces_segment(x1, y1, x2, y2, trous):
            m.emit(f'<line x1="{a1:.2f}" y1="{b1:.2f}" x2="{a2:.2f}" y2="{b2:.2f}" class="ink-s"/>',
                   {"t": "trait", "forme": "seg", "x1": a1, "y1": b1, "x2": a2, "y2": b2, "ep": EP_S, "quoi": quoi, "id": critere, "groupe": grp})
        for svg_txt, it_txt in textes_:
            m.emit(svg_txt, it_txt)
        return bool(places)

    # -------------------------------------------------------------- peinture : les couches (RS-02, RS-02 bis, RL-04)
    def peindre_dessous(self):
        """RG-29 (24 décembre) : ce qui passe sous la pile : les côtés de ses polygones, et ceux de son sous-glyphe."""
        for etage in self.niveaux.values():
            for genre, chose in etage:
                if genre == "traits":
                    self.peindre_cotes(chose)
        for sg, p in self.sous_glyphes:
            p.peindre_dessous()

    def peindre(self):
        m = self.m
        ox, oy = self.ox, self.oy
        if getattr(self, "pile_mere", None) is None:
            self.peindre_dessous()
        for k in reversed(range(len(self.anneaux))):         # du plus extérieur (le plus bas) au plus intérieur (le plus haut)
            a = self.anneaux[k]
            c = a.get("cercle")
            if c is not None:
                self.peindre_anneau(c, a, k)
                for info in c.liens_internes:
                    self.cache_du_centre(info, k)
                    m.peindre_lien(info)
            for genre, chose in self.niveaux.get(k, []):     # les liens et les traits de cet étage, sous ses satellites
                if genre == "lien":
                    m.peindre_lien(chose)
                else:
                    self.peindre_traits(chose)
            if c is not None:
                self.peindre_satellites(c)
        if self.r0:
            self.peindre_noyau(ox, oy, self.r0)
        m.etendre(ox, oy, self.r_pile)
        for o in self.orbites:
            for x in o["membres"]:
                if isinstance(x, Pile):
                    x.peindre()
                else:
                    self.peindre_cercle_seul(x)
                    for info in x.liens_internes:
                        m.peindre_lien(info)
                    self.peindre_satellites(x)
        for sg, p in self.sous_glyphes:
            p.peindre()

    def cache_du_centre(self, info, k):
        """RL-04 : un lien entre deux satellites du k-ième anneau passe sous les anneaux du centre. La partie cachée, en distances
        le long du lien : son mot s'écrit de chaque côté, dans ce qui se voit (RG-27 : une copie par espace)."""
        (px, py), (qx, qy) = info["p"], info["q"]
        L = math.hypot(qx - px, qy - py) or 1
        ux, uy = (qx - px) / L, (qy - py) / L
        t_c, perp_c = (self.ox - px) * ux + (self.oy - py) * uy, abs(-(self.ox - px) * uy + (self.oy - py) * ux)
        bornes = []
        for sens in (-1, 1):
            ang = angle_de(sens * ux, sens * uy)
            ext = self.r0 or 0.0
            for a in self.anneaux[:k]:
                c = a.get("cercle")
                if c is None:
                    continue
                ext = max(ext, a.get("rout", 0))
                if a.get("rext_texte", 0) > ext and c.disp is not None:
                    demi = math.degrees((largeur(unites(c.mots), c.ak) / 2 + 4) / max(c.disp.rb, 1.0))
                    if any(ecart(ang, e) < demi for e in c.disp.copies):
                        ext = a["rext_texte"]
                for a_s, r_s in zip(getattr(c, "angles_sat", ()) or (), getattr(c, "rayons_sat", ()) or ()):
                    sx, sy = G.pt_math(0.0, 0.0, c.r_formes + c.trace(), a_s)
                    le_long, perp = sens * (sx * ux + sy * uy), abs(-sx * uy + sy * ux)
                    if le_long > 0 and perp < r_s + LARGEUR_LIEN / 2:
                        ext = max(ext, le_long + r_s)
            bornes.append(ext)
        if perp_c < max(bornes):
            info["cache"] = (t_c - bornes[0], t_c + bornes[1])

    def peindre_noyau(self, x, y, r):
        """Le Noyau : un cercle et le pictogramme du verbe, orienté selon sa polarité (build_picto.picto ; NY-03 amendé)."""
        m = self.m
        m.emit(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="paper-f"/>', {"t": "papier", "forme": "disque", "cx": x, "cy": y, "r": r, "quoi": "Noyau", "id": self.id})
        m.emit(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="ink-s"/>', {"t": "trait", "forme": "cercle", "cx": x, "cy": y, "r": r, "ep": EP_S, "quoi": "Noyau", "id": self.id})
        if not self.verbe:
            m.dire("RC-01", f"{self.chemin} : verbe inconnu, Noyau vide")
            return
        k = r / 46
        m.emit(f'<g class="pk pos" transform="translate({x:.2f},{y:.2f}) scale({k:.3f})">{TR.picto(*self.verbe)}</g>',
               {"t": "tache", "forme": "disque", "cx": x, "cy": y, "r": r * 0.8, "quoi": "pictogramme du Noyau", "id": self.id})

    def emettre_formes(self, c, cx, cy, r, r_traits=None):
        """r_traits (RG-15) : le rayon où vont le trait du 1 et la croix du 2 d'un satellite qui porte aussi un polygone : jusqu'au
        cercle, quand le polygone s'inscrit un peu en deçà."""
        if not c.val.spec:
            return
        par_forme = [((r_traits if r_traits and kind in ("line", "cross") else r), [(kind, arg, rot)]) for kind, arg, rot in c.val.spec]
        items = [{"t": "trait", "forme": "seg", "x1": cx + x1, "y1": cy + y1, "x2": cx + x2, "y2": cy + y2, "ep": EP_S, "quoi": "forme", "id": c.id,
                  "cercle": (cx, cy, r), "simple": sp_[0][0] in ("line", "cross")}
                 for r_, sp_ in par_forme for (x1, y1), (x2, y2) in TR.strokes(r_, sp_)]
        som = c.sommets_polygones(r, cx, cy)
        if som:                                   # pour le contrôle du dessin : chaque pointe doit se voir (RG-24)
            items.append({"t": "sommets", "forme": "points", "pts": som, "id": c.id, "quoi": "sommets", "formes": c.formes_des_pointes(), "cotes": c.cotes_des_pointes(r, cx, cy),
                          "inevitables": list(getattr(c, "sommets_inevitables", [])),
                          "raison_inevitables": "conflit RG-24 / RG-06, RG-07, RG-11 : aucune répartition permise de ses satellites "
                                                "n'évite ce sommet ; le satellite est posé dessus"})
        self.m.emit(f'<g transform="translate({cx:.2f},{cy:.2f})" style="stroke-linejoin:round">{"".join(TR.value(r_, sp_) for r_, sp_ in par_forme)}</g>', *items)

    def disques_satellites(self, c):
        out = []
        for nom, sx, sy in getattr(c, "pos_syms", []):
            out.append((sx, sy, R_SYMBOLE + 2.5))
        for s in c.satellites:
            if isinstance(s, Pile):
                if hasattr(s, "ox"):
                    out.append((s.ox, s.oy, s.r_total))
            elif hasattr(s, "cx"):
                out.append((s.cx, s.cy, s.r_out + 2.5))
        return out

    def r_papier(self):
        """Jusqu'où va le papier des anneaux de la pile : un cercle vide n'en a pas, celui d'une étiquette s'arrête à son trait."""
        for a in reversed(self.anneaux):
            c = a.get("cercle")
            if c is not None and not c.vide:
                return a["rin"] if c.etiquette else a["rout"]
        return self.r0 or 0.0

    def cache_un_cote(self, s, x, y):
        """RG-29 : le point (x, y) du côté de polygone s est-il sous le papier de cette pile ? (les côtés se peignent avant tout le reste)"""
        P = s.get("pile")
        return (str(s.get("cle", "")).startswith("cote:") and P is not None and (P is self or P.principal or getattr(P, "pile_mere", None) is not None)
                and math.hypot(x - self.ox, y - self.oy) < self.r_papier())

    def papier_d_orbite(self, c, cx, cy, rin, rout):
        """RS-02 bis (lot 1 de 5e) : les cercles d'orbite d'une pile, et les petites piles posées en orbite, se peignent après ses traits et
        les côtés de ses polygones : ce que leur papier en cache ne compte ni comme élément ni comme obstacle, et ne fait pas grandir
        le cercle. Rend la fonction (structure, x, y) -> caché."""
        if c.porteur is not None:
            return lambda s, x, y: False
        P = c.pile
        if c.place == "orbite":
            rp = rin if c.etiquette else rout               # le papier d'une étiquette s'arrête à son trait
            return lambda s, x, y: s.get("pile") is P and math.hypot(x - cx, y - cy) < rp
        if getattr(P, "en_orbite", False):
            return lambda s, x, y: s.get("pile") is not None and s["pile"] is not P and math.hypot(x - P.ox, y - P.oy) < P.r_pile
        return lambda s, x, y: False

    def structures_sur(self, c, cx, cy, r_lo, r_hi, rin=None):
        """RG-22 : les traits d'orbite, les côtés de polygone et les liens qui traversent ou touchent la couronne [r_lo, r_hi]
        où s'écrit l'annotation du cercle : chacun compte dans la répartition, à l'angle où il la traverse ; leurs points
        sont des obstacles pour le texte."""
        out, pts = [], []
        # RG-22 (paquet P001) : un satellite est posé sur les traits de son étage ; ce que son papier en cache ne compte pas : le trait ne
        # fait que toucher son bord
        papier = (c.r_out + 2.5) if c.porteur is not None and hasattr(c, "r_out") else 0.0
        couvre = self.papier_d_orbite(c, cx, cy, r_lo if rin is None else rin, r_hi)
        for s in self.m.structures:
            if s.get("p") is not None:
                (x1, y1), (x2, y2) = s["p"], s["q"]
                hw, gg = LARGEUR_LIEN / 2, "lien"
            else:
                x1, y1, x2, y2 = s["x1"], s["y1"], s["x2"], s["y2"]
                hw, gg = EP_S, "trait"
            if G.dist_point_segment(cx, cy, x1, y1, x2, y2) > r_hi + hw + 2:
                continue
            # RG-29 (24 décembre) : un côté passe sous les satellites des autres orbites, et sous la pièce de papier de leur étiquette
            sous = c.porteur is not None and str(s.get("cle", "")).startswith("cote:") and c.id not in s.get("proprietaires", ())
            papier_s = max(papier, c.r_texte + 6.5) if sous and c.etiquette and hasattr(c, "r_texte") else papier
            L = math.hypot(x2 - x1, y2 - y1) or 1
            n = max(1, int(L / 0.8))
            run, runs = [], []
            for k in range(n + 1):
                x, y = x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n
                d = math.hypot(x - cx, y - cy)
                if r_lo - hw - 1 <= d <= r_hi + hw + 1 and (hw != EP_S or d >= papier_s) and not couvre(s, x, y) and not c.pile.cache_un_cote(s, x, y):
                    run.append((x, y))
                elif run:
                    runs.append(run)
                    run = []
            if run:
                runs.append(run)
            # RG-22 : un trait compte s'il traverse la couronne ; s'il ne fait que la toucher (il part de son bord, ou il y arrive),
            # il ne compte que pour le cercle auquel il appartient (l'ancrage d'où il part, le cercle d'orbite où il arrive)
            a_lui = False  # RG-22 précisée (22 décembre) : un trait qui touche un anneau sans le traverser ne compte pas
            gardes = []
            for rr in runs:
                traverse = any(r_lo + 1.5 < math.hypot(x - cx, y - cy) < r_hi - 1.5 for x, y in rr)
                if traverse or a_lui:
                    mx, my = rr[len(rr) // 2]
                    # il n'entre pas dans le cercle (il arrive à son trait, sous une étiquette) : il ne retient pas la place d'un
                    # angle complet, qui est dedans (RA-08)
                    entre = rin is None or any(math.hypot(x - cx, y - cy) < rin - 1.5 for x, y in rr)
                    out.append((angle_de(mx - cx, my - cy), hw, gg if entre else gg + " au bord"))
                    gardes.append(rr)
            vus = s["_pts"] if gardes or runs else []
            if vus and s.get("pile") is not None:
                vus = [p for p in vus if not couvre(s, p[0], p[1]) and not c.pile.cache_un_cote(s, p[0], p[1])
                       and not (sous and math.hypot(p[0] - cx, p[1] - cy) < papier_s)]
            if gardes:
                pts += [p for p in vus if r_lo - 12 <= math.hypot(p[0] - cx, p[1] - cy) <= r_hi + 12]
            elif runs:                          # il touche seulement : ses points hors de la couronne restent des obstacles
                pts += [p for p in vus if r_hi + 0.5 < math.hypot(p[0] - cx, p[1] - cy) <= r_hi + 12
                        or r_lo - 12 <= math.hypot(p[0] - cx, p[1] - cy) < r_lo - 0.5]
        return out, pts

    def disposition_peinte(self, c, cx, cy, rin, rout, rf, suivant=None):
        """La disposition du cercle au moment de le peindre (RG-21 à RG-23) : ses satellites et symboles posés, et les traits
        et liens réellement tracés qui traversent son annotation (RG-22). Gardée pour la planche et pour la mesure du tour
        suivant."""
        m = self.m
        rm = rin + c.trace()
        genres = ["satellite complexe" if isinstance(s, Pile) else "satellite" for s in c.satellites] + ["symbole"] * len(c.symboles)
        sats = []
        for ang, gg, s in zip(c.angles_sat, genres, list(c.satellites) + list(c.symboles)):
            x, y, rr = self.disques_de(s, *G.pt_math(cx, cy, rm, ang))[0]       # leurs propres satellites viennent avec les voisins, plus bas
            sats.append((ang, x, y, rr + 0.5, gg))
        r_lo, r_hi = self.anneau_texte(c, rin, rout)
        formes_dessus, pts_dessus = [], []
        if c.etiquette and suivant is not None and suivant.get("cercle") is not None:
            # le texte d'une étiquette déborde au-dessus de son trait : les formes de l'anneau du dessus y passent (son papier ne
            # s'arrête qu'au trait) ; ses bras de trait ou de croix comptent dans la répartition, ses côtés sont des obstacles
            sc = suivant["cercle"]
            for (x1, y1), (x2, y2) in TR.strokes(suivant["rin"], sc.val.spec):
                n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 1.2))
                for t in range(n + 1):
                    x, y = cx + x1 + (x2 - x1) * t / n, cy + y1 + (y2 - y1) * t / n
                    if rin - 0.5 <= math.hypot(x - cx, y - cy) <= r_hi + 3:
                        pts_dessus.append((x, y, EP_S))
            for kind, arg, rot in sc.val.spec:
                if kind in ("line", "cross"):
                    formes_dessus += [(a % 360, EP_S, "forme") for a in ([rot, rot + 180] if kind == "line" else [rot + 90 * j for j in range(4)])]
        c._geo = (cx, cy, rin, rout)
        if c.etiquette:
            # RG-22, RG-27 : le texte d'une étiquette chevauche son trait ; les bouts de son propre trait ou de sa croix y arrivent et
            # partagent ses espaces libres comme les éléments posés (les côtés de ses polygones restent des obstacles)
            petits = [(arg, rot) for kind, arg, rot in c.val.spec if kind == "poly"]
            for kind, arg, rot in c.val.spec:
                if kind in ("line", "cross"):
                    formes_dessus += [(a % 360, EP_S, "forme") for a in ([rot, rot + 180] if kind == "line" else [rot + 90 * j for j in range(4)])]
            if len(petits) == 1 and petits[0][0] <= 4:   # un seul triangle ou carré : ses pointes coupent le texte en grands espaces
                arg, rot = petits[0]
                formes_dessus += [((rot + 360 * j / arg) % 360, EP_S, "forme") for j in range(arg)]
        # l'étiquette d'un satellite déborde de son papier : le trait de son cercle porteur, qui passe par lui, compte dans sa
        # répartition (sinon il arrive droit dans le mot)
        po = c.porteur
        if c.etiquette and po is not None and getattr(po, "_geo", None) is not None:
            pcx, pcy, prin, prout = po._geo
            rm = (r_lo + r_hi) / 2
            dd = math.hypot(pcx - cx, pcy - cy) or 1e-9
            for R in ([prin] if po.etiquette else [prin, prout]):
                if abs(R - rm) <= dd <= R + rm:
                    a_ = (rm * rm - R * R + dd * dd) / (2 * dd)
                    h_ = math.sqrt(max(0.0, rm * rm - a_ * a_))
                    ux, uy = (pcx - cx) / dd, (pcy - cy) / dd
                    for sg in (1, -1):
                        x, y = cx + a_ * ux + sg * h_ * (-uy), cy + a_ * uy + sg * h_ * ux
                        formes_dessus.append((angle_de(x - cx, y - cy), EP_S, "trait du porteur"))
                for j in range(720):
                    x, y = G.pt_math(pcx, pcy, R, j / 2)
                    if r_lo - 1 <= math.hypot(x - cx, y - cy) <= r_hi + 3:
                        pts_dessus.append((x, y, EP_S))
        # les satellites des autres cercles qui avancent jusqu'à son annotation : obstacles et éléments de la répartition (RG-22)
        prof = max(c.profondeur_angles()) + 1
        propres = {getattr(s, "id", None) for s in c.satellites} | {f"symbole {x} de {c.id}" for x in c.symboles}
        for D in m.disques:
            if D.quoi not in ("satellite", "symbole", "satellite complexe") or D.id in propres or D.id == c.id or D.id in c.ascendants:
                continue
            dd = math.hypot(D.x - cx, D.y - cy)
            rr = max(D.r + 3.0, D.piece)
            if dd + rr >= r_lo - 1 and dd - rr <= r_hi + 1 and dd > 1:
                po_ = m.ancres.get(D.id, {}).get("porteur_obj")          # le satellite d'un satellite : un obstacle, pas un élément à lui seul
                sats.append((angle_de(D.x - cx, D.y - cy), D.x, D.y, rr, "satellite voisin" if po_ is None or po_.pile is c.pile and po_.porteur is None
                             else "obstacle voisin"))
            elif dd + rr >= rin - prof and dd - rr <= r_hi + 1 and dd > 1:     # il n'atteint que ses arcs ou ses bandeaux, à l'intérieur
                sats.append((angle_de(D.x - cx, D.y - cy), D.x, D.y, rr, "obstacle voisin"))
        structs, pts = self.structures_sur(c, cx, cy, r_lo, r_hi, rin)
        structs += formes_dessus
        pts += pts_dessus
        liens = [s for s in m.structures if s.get("p") is not None]
        pts_liens = [p for s in liens for p in s["_pts"] if math.hypot(p[0] - cx, p[1] - cy) < rf * 1.1 + 2]
        if c.val.exception and len(c.val.complets) >= 2:
            m.dire("RA-18, RA-08", f"« {c.id} » : une forme fait exception et le cercle porte {len(c.val.complets)} angles complets : le "
                                  f"premier à l'est et à l'ouest (RA-18), le second au nord et au sud (RA-08, réponse du 22 décembre)")
        if c.vide:
            sc = suivant["cercle"] if (suivant is not None and suivant.get("cercle") is not None) else None
            voisins = []
            if c.porteur is not None:              # un satellite : les côtés des formes déjà peintes qui se voient hors de son papier
                rp = max(rout + 2.5, getattr(c, "r_texte", 0))
                for it in m.geo:
                    if it["t"] == "trait" and it.get("quoi") == "forme" and it["forme"] == "seg":
                        if G.dist_point_segment(cx, cy, it["x1"], it["y1"], it["x2"], it["y2"]) > rp + 40:
                            continue
                        dx, dy = it["x2"] - it["x1"], it["y2"] - it["y1"]
                        n = max(1, int(math.hypot(dx, dy)))
                        dehors = [(it["x1"] + dx * k / n, it["y1"] + dy * k / n) for k in range(n + 1)
                                  if math.hypot(it["x1"] + dx * k / n - cx, it["y1"] + dy * k / n - cy) > rp]
                        if len(dehors) > 1:
                            voisins.append((dehors[0], dehors[-1]))
            d = self.disposer_vide(c, cx, cy, rin, sc.val.spec if sc else None, suivant["rin"] if sc else None, sats, pts, voisins)
        else:
            d = self.disposer(c, cx, cy, rin, rout, rf, sats, structs, pts, pts_liens)
        m.traits_vus[(c.id, bool(c.etiquette))] = sorted((round(a, 1), round(hw, 2), gg) for a, hw, gg in structs)
        c.disp = d
        m.dispositions.append((c.id, c.place, d, [(round(a), gg) for a, hw, gg in structs], rin, rout))
        demi_ = [secteur_texte(cx, cy, d.rb, ce, unites(c.mots), c.ak) for ce in d.copies] if d.hors_base else []
        for a, gg in d.hors_base:
            # RG-21 (24 décembre, 8 h 37) : un élément hors de toute base n'est signalé que s'il touche le mot
            if not any((a - z["a0"]) % 360 <= z["a1"] - z["a0"] for z in demi_):
                continue
            m.dire("RG-21", f"« {c.id} » : un {gg} tombe à {a:.0f}°, sur aucun emplacement d'une base ; il compte comme obstacle seulement")
        return d

    def peindre_anneau(self, c, a, k):
        m, ox, oy = self.m, self.ox, self.oy
        rin, rout = a["rin"], a["rout"]
        suivant = None                            # le premier anneau tracé au-dessus (un cercle vide laisse passer ses formes)
        for a2 in self.anneaux[k + 1:]:
            if a2.get("cercle") is not None and not a2["cercle"].vide:
                suivant = a2
                break
        d = self.disposition_peinte(c, ox, oy, rin, rout, rin, suivant if (c.vide or c.etiquette) else None)
        rp = rin if c.etiquette else rout          # l'étiquette : son papier s'arrête au trait ; une pièce sous chaque copie du texte
        quoi = "satellite complexe" if getattr(self, "en_satellite", False) and k == len(self.anneaux) - 1 else "anneau"
        if not c.vide:                             # le cercle vide n'a pas de trait : un papier y couperait les formes sans bord visible ;
            m.emit(f'<circle cx="{ox:.2f}" cy="{oy:.2f}" r="{rp:.2f}" class="paper-f"/>',     # elles passent donc jusqu'au cercle intérieur (RG-18)
                   {"t": "papier", "forme": "disque", "cx": ox, "cy": oy, "r": rp, "quoi": quoi, "id": self.id if quoi != "anneau" else c.id})
        self.emettre_formes(c, ox, oy, rin)
        c.peindre_angles(ox, oy, rin, d)
        self.annotation(c, ox, oy, rin, rout, d)
        m.etendre(ox, oy, max(rout, a.get("rext_texte", rout)))

    def peindre_cercle_seul(self, x):
        m = self.m
        rin, rout = x.r_formes, x.r_formes + x.r_bande
        d = self.disposition_peinte(x, x.cx, x.cy, rin, rout, rin)
        rp = rin if x.etiquette else max(rout, rin)
        m.emit(f'<circle cx="{x.cx:.2f}" cy="{x.cy:.2f}" r="{rp:.2f}" class="paper-f"/>',
               {"t": "papier", "forme": "disque", "cx": x.cx, "cy": x.cy, "r": rp, "quoi": "cercle d'orbite", "id": x.id})
        self.emettre_formes(x, x.cx, x.cy, rin)
        x.peindre_angles(x.cx, x.cy, rin, d)
        self.annotation(x, x.cx, x.cy, rin, rout, d)
        if x.etiquette:                            # le texte d'une étiquette n'agrandit le cadre que là où il est écrit
            m.etendre(x.cx, x.cy, rin + 2)
            for ce in d.copies:
                for px_, py_ in G.points_zone(secteur_texte(x.cx, x.cy, d.rb, ce, unites(x.mots), x.ak), 2.0):
                    m.etendre(px_, py_, 2)
        else:
            m.etendre(x.cx, x.cy, max(rout, rin + x.epaisseur_texte()) + 2)

    def annotation(self, c, cx, cy, rin, rout, d):
        """Le cercle annoté (RT-02), l'étiquette sur un trait qui s'interrompt (RT-03, RT-03 bis, RG-14), le cercle vide
        (RT-04, RG-17 à RG-20), l'étiquette passée en bandeau (RG-25) ; les copies sur les emplacements de la base que la
        disposition a choisis (RG-21 à RG-23)."""
        m = self.m
        ak = c.ak
        u = unites(c.mots)
        mots = " · ".join(c.mots)
        if c.vide:
            grp = f"vide:{c.id}"
            for ce in d.copies:
                svg, it = ecrire_cercle(cx, cy, d.rb, ce, u, ak, groupe=grp, quoi="cercle vide", id=c.id, mots=mots, vide=True,
                                        base=d.base, emplacement=ce, raison=d.raison)
                if getattr(self, "en_satellite", False):
                    # RS-06 : dans un satellite complexe, le tracé du cercle qualifié passerait entre ses mots : une pièce de papier sous chacun
                    z = it["hull"]
                    dd = math.degrees(1.5 / max(z["r0"], 1))
                    pts = [G.pt_math(cx, cy, z["r1"] + 1.5, z["a0"] - dd + (z["a1"] - z["a0"] + 2 * dd) * j / 16) for j in range(17)] + \
                          [G.pt_math(cx, cy, max(0.0, z["r0"] - 1.5), z["a1"] + dd - (z["a1"] - z["a0"] + 2 * dd) * j / 16) for j in range(17)]
                    m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts),
                           {"t": "papier", "forme": "poly", "pts": pts, "quoi": "pièce sous une étiquette", "id": c.id, "groupe": grp, "sous_texte": True})
                m.emit(svg, it)
            if not d.copies:
                m.demandes.add(c.id)
                m.dire("RG-17, RG-18", f"« {c.id} » : les mots du cercle vide ne trouvent aucun emplacement entre les côtés de la forme suivante")
            return
        grp = f"annotation:{c.id}"
        if u and not d.copies:
            m.demandes.add(c.id)
            if c.etiquette:
                m.etiquettes.add(c.id)
            m.dire("RG-21, RG-13", f"« {c.id} » : l'annotation « {mots} » ne trouve aucun emplacement libre sur sa base : le cercle grandira")
        textes, trous = [], []
        for ce in d.copies:
            svg, it = ecrire_cercle(cx, cy, d.rb, ce, u, ak, groupe=grp, quoi="annotation", id=c.id, mots=mots, annotation=True,
                                    base=d.base, emplacement=ce, raison=d.raison)
            if min(ecart(ce, x) for x in CARDINAUX) > 22.5:
                it["expl"] = {"diagonale": d.raison}
            textes.append((svg, it))
            z = it["hull"]
            dd = math.degrees(TROU / max(rin, 1))
            trous.append((z["a0"] - dd, z["a1"] + dd))
        if c.etiquette:
            svg = svg_cercle_troue(cx, cy, rin, trous)
            m.emit(svg, {"t": "trait", "forme": "cercle", "cx": cx, "cy": cy, "r": rin, "trous": fusion_trous(trous), "ep": EP_S,
                         "quoi": "trait de l'étiquette", "id": c.id, "groupe": grp})
        else:
            m.emit(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rin:.2f}" class="ink-s"/>',
                   {"t": "trait", "forme": "cercle", "cx": cx, "cy": cy, "r": rin, "ep": EP_S, "quoi": "bande", "id": c.id, "groupe": grp})
            m.emit(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rout:.2f}" class="ink-s"/>',
                   {"t": "trait", "forme": "cercle", "cx": cx, "cy": cy, "r": rout, "ep": EP_S, "quoi": "bande", "id": c.id, "groupe": grp})
        for svg, it in textes:
            if c.etiquette:
                # le texte d'une étiquette déborde du trait : une pièce de papier sous lui cache ce qui est dessous (RT-03 bis)
                z = dict(it["hull"])
                dd = math.degrees(1.5 / max(z["r0"], 1))
                z.update(r0=max(0.0, z["r0"] - 1.5), r1=z["r1"] + 1.5, a0=z["a0"] - dd, a1=z["a1"] + dd)
                pts = [G.pt_math(cx, cy, z["r1"], z["a0"] + (z["a1"] - z["a0"]) * j / 16) for j in range(17)] + \
                      [G.pt_math(cx, cy, z["r0"], z["a1"] - (z["a1"] - z["a0"]) * j / 16) for j in range(17)]
                piece = {"t": "papier", "forme": "poly", "pts": pts, "quoi": "pièce sous une étiquette", "id": c.id, "groupe": grp, "sous_texte": True}
                m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts), piece)
            m.emit(svg, it)

    def peindre_satellites(self, c):
        m = self.m
        poses = [(f"{nom} de {c.id}", sx, sy, R_SYMBOLE) for nom, sx, sy in getattr(c, "pos_syms", [])]
        poses += [(s.id, s.ox, s.oy, s.r_pile) if isinstance(s, Pile) else (s.id, s.cx, s.cy, s.r_out) for s in c.satellites if hasattr(s, "ox") or hasattr(s, "cx")]
        for i_, x_, y_, r_ in poses:                     # pour le contrôle du dessin (RS-06) : qui est posé sur qui
            m.emit("", {"t": "pose", "id": i_, "porteur": c.id, "cx": x_, "cy": y_, "r": r_, "dans": list(c.ascendants) + [c.id]})
        for nom, sx, sy in getattr(c, "pos_syms", []):
            m.emit(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{R_SYMBOLE + 2.5}" class="paper-f"/>',
                   {"t": "papier", "forme": "disque", "cx": sx, "cy": sy, "r": R_SYMBOLE + 2.5, "quoi": "symbole", "id": f"{nom} de {c.id}"})
            m.emit(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{R_SYMBOLE}" class="ink-s"/>',
                   {"t": "trait", "forme": "cercle", "cx": sx, "cy": sy, "r": R_SYMBOLE, "ep": EP_S, "quoi": "symbole", "id": f"{nom} de {c.id}"})
            m.emit(f'<g transform="translate({sx:.2f},{sy:.2f})">{TR.symbole(nom, R_SYMBOLE)}</g>',
                   {"t": "tache", "forme": "disque", "cx": sx, "cy": sy, "r": R_SYMBOLE - 1.5, "quoi": "symbole", "id": f"{nom} de {c.id}"})
            m.etendre(sx, sy, R_SYMBOLE + 2.5)
        for s in c.satellites:
            if isinstance(s, Pile):
                s.peindre()
                continue
            if not hasattr(s, "cx"):
                continue
            self.peindre_satellite(s)

    def peindre_satellite(self, s):
        m = self.m
        r_in, r_out = s.r_base, s.r_out
        papier = r_out + 2.5                    # le liseré autour du cercle visible (une étiquette a ses pièces sous le texte)
        if s.vide:                              # un cercle vide n'a que ses mots : la bande qui le porte s'interrompt autour d'eux (RT-03 bis)
            papier = max(papier, s.r_texte)
        m.emit(f'<circle cx="{s.cx:.2f}" cy="{s.cy:.2f}" r="{papier:.2f}" class="paper-f"/>',
               {"t": "papier", "forme": "disque", "cx": s.cx, "cy": s.cy, "r": papier, "quoi": "satellite", "id": s.id})
        d = self.disposition_peinte(s, s.cx, s.cy, r_in, r_out, r_in - s.retrait())
        if s.val.spec:
            self.emettre_formes(s, s.cx, s.cy, r_in - s.retrait(), r_in)
        s.peindre_angles(s.cx, s.cy, r_in - s.retrait(), d)
        self.annotation(s, s.cx, s.cy, r_in, r_out, d)
        m.etendre(s.cx, s.cy, papier)
        # le liseré de papier du satellite a couvert le bout des liens qui le touchent : on rejoint leurs deux bords à son cercle
        for (px, py), (nx, ny), autre in m.raccords.get(s.id, []):
            ux, uy = px - s.cx, py - s.cy
            L = math.hypot(ux, uy) or 1
            ux, uy = ux / L, uy / L
            for sg in (1, -1):
                x1, y1 = px + sg * nx, py + sg * ny
                x2, y2 = x1 + ux * (papier - r_out + 0.6), y1 + uy * (papier - r_out + 0.6)
                m.emit(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="ink-s"/>',
                       {"t": "trait", "forme": "seg", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "ep": EP_S, "quoi": "lien", "id": "raccord"})
        # un lien qui passe sous le satellite sans y finir : son liseré de papier ouvrait un jour entre le cercle et le lien ;
        # on prolonge les deux bords du lien jusqu'au cercle
        deja = {id(a) for _, _, a in m.raccords.get(s.id, [])}
        for L in [x for x in m.structures if x.get("p") is not None]:
            if (L.get("de") == s.id or L.get("vers") == s.id) and not L.get("large"):
                continue
            P = L["pts"]
            for (ax, ay), (bx, by) in ((P[0], P[1]), (P[3], P[2])):
                Lg = math.hypot(bx - ax, by - ay) or 1
                n = max(1, int(Lg / 0.25))
                run, runs = [], []
                for k in range(n + 1):
                    x, y = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
                    if r_out - 0.2 <= math.hypot(x - s.cx, y - s.cy) <= papier + 0.4:
                        run.append((x, y))
                    elif run:
                        runs.append(run)
                        run = []
                if run:
                    runs.append(run)
                for rr in runs:
                    if len(rr) < 2:
                        continue
                    (x1, y1), (x2, y2) = rr[0], rr[-1]
                    m.emit(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="ink-s"/>',
                           {"t": "trait", "forme": "seg", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "ep": EP_S, "quoi": "lien", "id": "raccord"})
        for info in s.liens_internes:
            m.peindre_lien(info)
        self.peindre_satellites(s)


def cote_et_cercle(p, q, x, y, r, sans_papier, attache=False):
    """RG-29 (24 décembre) : le côté pq d'un polygone d'orbite et un cercle d'une autre orbite. Le côté passe franchement dehors, ou
    franchement dessous : jamais par son centre ni tout près (on croirait que le cercle est un sommet de ce polygone), ni au ras de son bord. Un cercle
    sans tracé n'a pas de papier : rien ne passe sous lui. attache : un cercle d'orbite, relié au centre par son trait ; un côté qui ressort de sous lui
    au pied de ce trait formerait un angle avec lui, et le cercle semblerait un sommet (relecture du 24 décembre)."""
    d = G.dist_point_segment(x, y, *p, *q)
    dehors, sous = (COTE_BORD, COTE_SOUS) if attache or sans_papier else (COTE_SAT, COTE_SAT)
    if d >= r + dehors:
        return True
    if sans_papier or not SOUS_CERCLE * r + 0.5 <= d <= r - sous:
        return False
    R = math.hypot(x, y)
    return not attache or R < 1 or G.dist_point_segment(x * (1 - r / R), y * (1 - r / R), *p, *q) >= COTE_ATTACHE


def portion_visible(p, q, cercles):
    """La plus longue portion du côté pq qu'aucun de ces cercles (x, y, rayon) ne couvre."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    caches = []
    for x, y, r in cercles:
        tc, d = (x - p[0]) * ux + (y - p[1]) * uy, abs(-(x - p[0]) * uy + (y - p[1]) * ux)
        r = r + 3 + abs(H_HAUT - H_BAS) / 2 * AK_TRAIT           # le nom du côté a une hauteur
        if d < r:
            h = math.sqrt(r * r - d * d)
            caches.append((tc - h, tc + h))
    debut, plus = 0.0, 0.0
    for a, b in sorted(caches) + [(L, L)]:
        plus, debut = max(plus, min(a, L) - debut), max(debut, b)
    return plus


def angles_bras(spec):
    """Les angles des bras d'un 1 (un trait) et d'un 2 (une croix)."""
    out = []
    for kind, arg, rot in spec or ():
        out += [rot % 360, (rot + 180) % 360] if kind == "line" else [(rot + 90 * j) % 360 for j in range(4)] if kind == "cross" else []
    return out


def proprietaires(x):
    """RG-22 : les cercles auxquels appartient un trait qui arrive à x (un cercle, ou une pile et ses anneaux)."""
    if isinstance(x, Pile):
        return {x.id} | {a["cercle"].id for a in x.anneaux if a.get("cercle") is not None}
    return {getattr(x, "id", None)}


# ======================================================================== la place des satellites (S-14, S-15, S-16, SY-24, RG-06, RG-07)
TABLE_S15 = {(1, 1): ([90], [270]), (4, 1): ([90], [135, 225, 315, 45]), (4, 2): ([90, 270], [135, 225, 315, 45]),
             (5, 1): ([90], [135, 225, 315, 45]), (2, 1): ([90], [225, 315]), (1, 2): ([225, 315], [90])}


def angles_satellites(c, rayons, couvert, m=None, sommets=(), eviter=(), dehors=None):
    """Les angles des satellites (dans l'ordre de c.satellites) puis des symboles (dans l'ordre de c.symboles).
    - deux satellites liés entre eux se font face de part et d'autre de l'axe vertical, à l'ouest et à l'est (RG-07, RG-04) ;
      les autres prennent le nord et le sud (un symbole au nord : proposition de Claude pour « vent », à confirmer) ;
    - un satellite bien plus gros que les autres (un satellite complexe) prend le nord ou le sud, et les autres se répartissent
      également de part et d'autre (RG-07) ;
    - avec des symboles, la table de la charte (S-15, SY-24) ;
    - sinon : un seul au nord ou au sud, du côté où il cache le moins de tracé (le nord à égalité, RG-06) ; une paire en
      nord-sud ou est-ouest selon ce qu'elle cache (deux Durées : nord et sud, S-16) ; trois et plus répartis également ;
    - RG-07 (22 décembre) : la symétrie se fait par tailles : ceux de taille semblable se font face en miroir, celui qui est seul
      de sa taille se centre sur l'axe vertical (un satellite complexe bien plus gros prend donc le nord ou le sud) ;
    - RG-30 : à l'opposé des satellites de l'anneau voisin (eviter : leurs angles), pour que leurs places se superposent ;
    - RG-24 : parmi les répartitions permises, celle qui couvre le moins de sommets (sommets : leurs angles) ; puis celle qui
      cache le moins de tracé (RG-06)."""
    autres = list(c.satellites)
    syms = list(c.symboles)
    n_a, n_s = len(autres), len(syms)
    n = n_a + n_s
    if n == 0:
        return []
    cv = couvert if couvert is not None else (lambda a, r: 0)

    def cs(angs):                                  # RG-24 : les sommets que ces satellites couvriraient
        return round(sum(max(0.0, 1 - ecart(a, t) / 25.0) for a in angs for t in sommets), 3)
    rs = list(rayons) + [R_SYMBOLE + 2.5] * n_s
    ids = [getattr(s, "id", None) for s in autres]
    paire = None
    for a, b in getattr(c, "paires_liees", []):
        if a in ids and b in ids:
            paire = (ids.index(a), ids.index(b))
            break
    if paire is not None:
        ang = [None] * n
        ang[paire[0]], ang[paire[1]] = 180, 0
        reste = [i for i in range(n) if ang[i] is None]
        sym_reste = [i for i in reste if i >= n_a]
        sat_reste = [i for i in reste if i < n_a]
        places = [90, 270, 135, 45, 225, 315]
        if len(reste) == 1:
            i = reste[0]
            ang[i] = 90 if (i >= n_a or cv(90, rs[i]) <= cv(270, rs[i])) else 270
        elif len(reste) == 2 and len(sym_reste) == 1:
            ang[sym_reste[0]], ang[sat_reste[0]] = 90, 270
        elif len(reste) == 2:
            i, j = reste
            ang[i], ang[j] = (90, 270) if cv(90, rs[i]) + cv(270, rs[j]) <= cv(270, rs[i]) + cv(90, rs[j]) else (270, 90)
        else:
            for i, p in zip(sym_reste + sat_reste, places):
                ang[i] = p
        return ang
    if n_s and n_a and (n_s, n_a) in TABLE_S15:
        a_aut, a_sym = TABLE_S15[(n_s, n_a)]
        if (n_s, n_a) == (5, 1):
            faces = [i for i, s in enumerate(syms) if s in ("lumineux", "ténébreux")]
            if len(faces) == 1:
                ordre = [i for i in range(n_s) if i != faces[0]]
                a_sym2 = [None] * n_s
                a_sym2[faces[0]] = 270
                for i, a in zip(ordre, a_sym):
                    a_sym2[i] = a
                a_sym = a_sym2
        return list(a_aut) + list(a_sym)
    if n_s and n_a and m is not None:
        m.dire("S-15, SY-24", f"« {c.id} » : {n_s} symbole(s) et {n_a} autre(s) satellite(s) : configuration absente de la table de la charte ; "
                              f"répartis également depuis le nord (RG-07)")

    def rg30(angs):                                # RG-30 : au même angle qu'un satellite de l'anneau voisin (leurs places s'additionnent)
        return sum(1 for a in angs for e in eviter if ecart(a, e) < 1.0)

    def cle(angs):
        # RG-24 : « trois satellites sur un triangle vont à l'opposé de ses pointes » : à partir de trois, avant l'alternance de RG-30
        p = (rg30(angs), cs(angs)) if len(angs) < 3 else (cs(angs), rg30(angs))
        return (*p, round(sum(cv(a, r) for a, r in zip(angs, rs)), 3))
    if n == 1:
        # RG-06 : au nord ou au sud ; RG-30 : à l'opposé du satellite de l'anneau voisin ; RG-24 puis ce qu'il cache ; le nord à égalité
        # RG-06, RS-06 (24 décembre) : le satellite d'un satellite va vers l'extérieur, là où il ne cache aucun autre cercle
        vers = 0.0 if dehors is None else round(math.sin(math.radians(dehors)), 2)
        return min(([90], [270]), key=lambda a: (vers * (1 if a[0] == 90 else -1) < 0, cle(a), a[0] != 90))
    if n == 2 and n_a == 2 and all(isinstance(s, Cercle) and s.critere == "durée" for s in autres):
        return [90, 270]                                   # S-16 : deux Durées au nord et au sud
    if n_a == 0 and n == 4:
        return [(90 + j * 90) % 360 for j in range(4)]     # RG-11 : quatre symboles seuls tombent sur les points cardinaux
    # RG-07 (22 décembre) : la symétrie se fait par tailles ; trois et plus se répartissent également ; une paire en nord-sud ou
    # est-ouest selon ce qu'elle cache (deux de tailles différentes : chacune seule de sa taille, donc nord et sud)
    cands = repartitions_par_taille(rs)
    if not cands:
        if m is not None:
            m.dire("RG-07", f"« {c.id} » : {n} satellites de tailles trop différentes pour se faire face par tailles ; répartis également "
                            f"dans l'ordre d'écriture, le plus gros sur l'axe")
        k_gros = max(range(n), key=lambda i: rs[i])
        cands = []
        for base in (90, 270):
            ang = [None] * n
            ang[k_gros] = base
            for j, i in enumerate([i for i in range(n) if i != k_gros]):
                ang[i] = (base + (j + 1) * 360 / n) % 360
            cands.append(ang)
    return min(enumerate(cands), key=lambda t: (cle(t[1]), t[0]))[1]


# RG-28 : la pointe d'une étoile se lit si l'on y loge un rond de ce rayon, selon le nombre de côtés (critère de Claude Code, abaissé le
# 24 décembre : « les cercles sont déjà trop grands » ; relu à l'œil : 5 + 5 à 37 de rayon, 7 + 7 à 43, 9 + 9 à 58 ; avant, 47, 85 et 137)
RAYON_POINTE = {3: 3.2, 4: 3.2, 5: 3.2, 6: 2.0, 7: 2.0, 8: 1.7, 9: 1.7}


def finesse_etoile(spec):
    """Le rayon du plus grand rond qu'on loge dans une pointe d'étoile, pour un cercle de rayon 1 : une pointe d'un polygone
    que coupe un côté d'une autre copie du même polygone (deux pentagones, l'un inversé). None s'il n'y a pas d'étoile."""
    polys = [(i, arg, rot) for i, (kind, arg, rot) in enumerate(spec) if kind == "poly"]
    best = None
    for i, n, rot in polys:
        autres = [(j, rot2) for j, n2, rot2 in polys if j != i and n2 == n and ecart(rot2, rot) > 0.5]
        if not autres:
            continue
        s_ = math.sin(math.pi * (n - 2) / n / 2)
        segs = [seg for j, rot2 in autres for seg in TR.strokes(1.0, [("poly", n, rot2)])]
        for k in range(n):
            vx, vy = TR.pt(1.0, rot + 360 * k / n)
            ux, uy = -vx, -vy
            tmin = None
            for (px, py), (qx, qy) in segs:
                if G.dist_point_segment(vx, vy, px, py, qx, qy) < 0.02:
                    continue
                ex, ey = qx - px, qy - py
                den = ux * ey - uy * ex
                if abs(den) < 1e-12:
                    continue
                t = ((px - vx) * ey - (py - vy) * ex) / den
                s = ((px - vx) * uy - (py - vy) * ux) / den
                if t > 1e-6 and -1e-9 <= s <= 1 + 1e-9:
                    tmin = t if tmin is None else min(tmin, t)
            if tmin is not None:
                f = tmin * s_ / (1 + s_)
                best = f if best is None else min(best, f)
    return best


def pointes_requises(n):
    """RG-24 précisée : une forme se reconnaît tant qu'au moins la moitié de ses pointes se voient ou se devinent (arrondi
    au-dessus)."""
    return (n + 1) // 2


PART_COTE = CD.PART_COTE    # RG-24 : un côté se voit quand la moitié au moins de sa longueur se voit (lecture de Claude, dite au rendu)
NB_COTE = 24                # le nombre de points où on le regarde


BLANC_FORME = 2.5     # RS-06 : le blanc entre le milieu d'un côté et le cercle où la forme s'inscrit, pour 7 côtés et plus
BLANC_SAT = 1.5       # le même dans un satellite (réponse du 22 décembre, 13 h 15) ; ses formes s'inscrivent 2,5 en deçà de son cercle
                      # tracé : on y voit donc 4 de blanc (5 avant)
R_EXCEPTION = 195.0   # RG-28 : jusqu'où un cercle grandit pour l'arc d'une exception ; au-delà, l'arc passe sur les autres formes
SOUS_CERCLE = 0.6     # RG-29 : un côté qui passe sous un cercle d'une autre orbite reste à 0,6 de son rayon au moins du centre (choix de Claude, révocable)
COTE_BORD = 14.0      # RG-29 : dehors, il passe à 14 au moins de son bord, sinon il semble tangent
COTE_SOUS = 10.0      # RG-29 : dessous, à 10 au moins de son bord
COTE_SAT = 6.0        # RG-29 : pour un satellite qui dépasse de ce cercle, 6 suffisent des deux côtés (il n'a pas de trait vers la pile)
COTE_ATTACHE = 12.0   # RG-29 : et à 12 au moins du pied de son trait
COTE_DESSOUS = 18.0   # RG-29 : un côté passe sous la pile d'au moins 18 : moins, il semble tangent à son bord (relecture du 24 décembre)
BLANC_TANGENT = 5.0   # RS-06 : le blanc entre le bord d'un satellite et le tracé d'un anneau qu'il ne recouvre pas
COTE_RAS = 18.0        # RG-29 : un côté de polygone passe franchement sous la pile, ou à 18 au moins de son bord (sinon il semble le frôler)
JEU = 8.0             # RG-28 : le blanc entre une pile et un cercle d'orbite posé au plus près
ETIQUETTE_CHERE = 15.0  # RG-25, RG-28 : ce qu'un anneau grandit au plus pour laisser une étiquette de satellite sur son trait (critère de Claude)
COPIES_VIDE = (6, 12)  # RG-17 : ce que répète un cercle vide l'est 6 fois au moins, 12 fois au plus (24 décembre 2026, 7 h 59 et 10 h 38)
DEBUT_EGAUX = 6.0     # RL-07, RG-13 : le mot écrit de chaque bout d'un lien commence à 6 du satellite, hors de son papier
MARGE_MOT = 6.0       # RG-28 : la petite marge de chaque côté du mot d'un trait ou d'un lien
COPIE_MAX = 1.25      # RG-13, RG-28 : une seconde copie, ou des copies mieux centrées, n'agrandissent pas un cercle de plus d'un quart
                      # (critère de Claude Code ; 2 avant le 24 décembre : « les cercles sont déjà trop grands »)
COPIE_SAT = 1.08      # RG-27 : un satellite grandit de 8 % au plus pour qu'une copie retrouve son miroir (critère de Claude Code)
ECART_CENTRE = 5.0    # RG-27 : une copie est centrée dans son espace libre à 5° près (sinon on cherche une base qui la centre mieux)
SEMBLABLE = 1.22     # RG-07 : rangées par taille, une nouvelle classe commence quand une taille dépasse la précédente de plus de 22 % (critère de Claude)


def classes_de_taille(rs):
    """RG-07 : les classes d'éléments de taille semblable ; rend, pour chaque élément, le numéro de sa classe. Les tailles sont
    rangées ; une nouvelle classe commence là où une taille dépasse la précédente de plus de SEMBLABLE (un saut de taille)."""
    ordre = sorted(range(len(rs)), key=lambda i: rs[i])
    classe, k, prec = [0] * len(rs), -1, None
    for i in ordre:
        if prec is None or rs[i] > SEMBLABLE * rs[prec] + 1e-9:
            k += 1
        classe[i] = k
        prec = i
    return classe


def _face_a_face(rs):
    """RG-07 : pour un nombre impair d'éléments dont les extrêmes ne sont pas de taille semblable : un seul sur l'axe, les autres
    par deux, chaque paire semblable (moins de 22 %). Le seul est le plus gros qui n'a pas son pareil (« sens » de Détection des
    pensées : le plus gros sur l'axe, comme le demandait la capture 46). None si ce n'est pas le cas, ou si aucun choix ne donne des
    paires semblables."""
    n = len(rs)
    if max(rs) <= SEMBLABLE * min(rs) + 1e-9:
        return None
    par_taille = sorted(range(n), key=lambda i: rs[i])

    def paires(seul):
        reste = [i for i in par_taille if i != seul]
        ps = [(reste[j], reste[j + 1]) for j in range(0, n - 1, 2)]
        return ps if all(rs[b] <= SEMBLABLE * rs[a] + 1e-9 for a, b in ps) else None

    def pareil(i):
        return any(j != i and max(rs[i], rs[j]) <= 1.01 * min(rs[i], rs[j]) for j in range(n))
    for i in sorted(range(n), key=lambda i: (pareil(i), -rs[i])):
        ps = paires(i)
        if ps is not None:
            classe = [n] * n                           # celui qui est seul garde une classe à lui
            for j, (a, b) in enumerate(ps):
                classe[a] = classe[b] = j
            return classe
    return None


def axe_par_taille(rs):
    """RG-07, RG-09 : quand les éléments ne peuvent pas tous se faire face par tailles. Ceux qui ont leur semblable se font face, deux à
    deux ; parmi les autres, les plus gros se centrent sur l'axe vertical, et le reste se répartit également de part et d'autre, deux à
    deux, du plus gros au plus petit. Rend des listes d'angles dans l'ordre des éléments."""
    n = len(rs)
    if n < 3:
        return []
    nb_axe = 1 if n % 2 else 2
    par_classe = {}
    for i, k in enumerate(classes_de_taille(rs)):
        par_classe.setdefault(k, []).append(i)
    paires, seuls = [], []
    for k in par_classe:
        v = sorted(par_classe[k], key=lambda i: (-rs[i], i))
        if len(v) % 2:
            seuls.append(v.pop(0))
        paires += [v[j:j + 2] for j in range(0, len(v), 2)]
    paires.sort(key=lambda p: -rs[p[0]])
    seuls.sort(key=lambda i: (-rs[i], i))
    axe = seuls[:nb_axe]
    while len(axe) < nb_axe:                    # personne de seul en nombre suffisant : la plus grosse paire va sur l'axe
        axe += paires.pop(0)
    reste = [i for i in seuls if i not in axe]
    paires += [reste[j:j + 2] for j in range(0, len(reste), 2)]
    paires.sort(key=lambda p: -rs[p[0]])
    out = []
    for haut in ((270, 90), (90, 270)):
        pos = [B.norm(haut[0] + j * 360 / n) for j in range(n)]
        ang = [None] * n
        for i, a in zip(axe, haut):
            ang[i] = B.norm(a)
        cotes = sorted([p for p in pos if 90 < p < 270 and ecart(p, 90) > 0.5 and ecart(p, 270) > 0.5], key=lambda p: ecart(p, haut[0]))
        for p, (i1, i2) in zip(cotes, paires):
            i1, i2 = sorted((i1, i2))
            ang[i1], ang[i2] = p, min(pos, key=lambda x: ecart(x, B.miroir(p)))
        out.append(ang)
    return out


def repartitions_par_taille(rs, limite=720):
    """RG-07 (Baptiste, 22 décembre) : les répartitions également réparties (une couche depuis le nord, l'autre décalée d'un
    demi-pas) où les éléments de taille semblable se font face en miroir et où celui qui est seul de sa taille (ou le dernier
    d'une classe impaire) se centre sur l'axe vertical. Rend des listes d'angles dans l'ordre des éléments ; la première est
    la répartition « naturelle » : sur l'axe, le premier de sa classe dans l'ordre d'écriture ; les paires du nord vers le sud
    dans l'ordre d'écriture, le premier de chaque paire à l'ouest. Les autres suivent (autre couche, autre ordre des paires)."""
    n = len(rs)
    if n < 2:
        return [[90.0]] if n == 1 else []
    classe = classes_de_taille(rs)
    if len(set(classe)) == 1:
        if n % 2 == 0 and n >= 4 and max(rs) > 1.1 * min(rs):
            # de taille semblable, mais pas égaux : les deux plus proches se font face, puis les deux suivants (Festin des héros)
            par_taille = sorted(range(n), key=lambda i: rs[i])
            classe = [0] * n
            for j, i in enumerate(par_taille):
                classe[i] = j // 2
        elif n % 2 == 1 and _face_a_face(rs) is not None:
            # les tailles se suivent de moins de 22 %, mais la plus grande dépasse la plus petite de plus de 22 % : elles ne peuvent
            # pas se faire face ; le plus gros se centre sur l'axe, les autres se font face, deux à deux semblables (« sens »)
            classe = _face_a_face(rs)
        else:                          # tous de taille semblable : également répartis dans l'ordre d'écriture, depuis le nord
            return [[B.norm(90 + j * 360 / n) for j in range(n)], [B.norm(90 + 180 / n + j * 360 / n) for j in range(n)]]
    membres = {}
    for i in range(n):
        membres.setdefault(classe[i], []).append(i)
    impaires = [k for k in sorted(membres, key=lambda k: membres[k][0]) if len(membres[k]) % 2]
    out, vus = [], set()
    for couche in (0, 1):
        pos = [B.norm(90 + (180 / n if couche else 0) + j * 360 / n) for j in range(n)]
        axe = sorted([p for p in pos if ecart(p, 90) < 0.5 or ecart(p, 270) < 0.5], key=lambda a: ecart(a, 90))
        paires, pris_ = [], set()
        for p in sorted(pos, key=lambda a: (ecart(a, 90), a)):
            if p in axe or p in pris_:
                continue
            q = min(pos, key=lambda x: ecart(x, B.miroir(p)))
            pris_ |= {p, q}
            paires.append((p, q) if 90 < p < 270 else (q, p))          # (ouest, est)
        paires.sort(key=lambda gd: ecart(gd[0], 90))
        if len(impaires) > len(axe) or (len(axe) - len(impaires)) % 2:
            continue
        # les places de paire : celles des côtés, et l'axe s'il reste ses deux bouts libres (deux de même taille au nord et au sud)
        places_paire = list(paires) + ([(axe[0], axe[1])] if len(axe) == 2 and not impaires else [])
        # le seul de sa classe sur l'axe : chaque membre d'une classe impaire peut l'être
        for seuls in itertools.product(*[membres[k] for k in impaires]):
            unites_p = []
            for k in sorted(membres, key=lambda k: membres[k][0]):
                reste = [i for i in membres[k] if i not in seuls]
                unites_p += [(reste[j], reste[j + 1]) for j in range(0, len(reste), 2)]
            unites_p.sort(key=lambda u: u[0])
            if len(unites_p) != len(places_paire):
                continue
            for perm in itertools.permutations(range(len(places_paire))):
                ang = [None] * n
                for i, p in zip(seuls, axe):
                    ang[i] = p
                for u, j in zip(unites_p, perm):
                    ang[u[0]], ang[u[1]] = places_paire[j]
                cle_ = tuple(round(a, 3) for a in ang)
                if cle_ not in vus:
                    vus.add(cle_)
                    out.append(ang)
                if len(out) >= limite:
                    return out
    return out


def dessiner(g, tours=8, avec_moteur=False):
    """(svg, constats, contrôle du dessin) d'un glyphe (dict) ; avec le moteur en plus si avec_moteur (bases, tailles).
    Un cercle dont l'annotation ne trouve pas sa place grandit, et on refait le dessin (RG-12 : « si le texte est long, on
    agrandit »). Les traits d'orbite et les liens ne sont connus qu'une fois les orbites placées : le tour suivant mesure les
    cercles avec eux (RG-22 : ils comptent dans la répartition), jusqu'à ce que rien ne change."""
    extra, traits, angles, places, avant, oublis, deplacees = {}, {}, {}, None, 0.0, 0, 0
    for tour in range(5 * tours):       # au-delà de tours, seulement tant qu'un cercle demande encore à grandir (Tempête vengeresse)
        m = Moteur(g, extra, traits, angles)
        svg = m.dessiner()
        # les traits vus s'ajoutent à ceux des tours d'avant (sans quoi un cercle qui change de façon d'écrire, étiquette ou
        # bandeau, peut osciller d'un tour à l'autre) : stable quand ce tour n'apprend rien de nouveau
        vus = {k: sorted(set(map(tuple, traits.get(k, []))) | set(map(tuple, v))) for k, v in m.traits_vus.items() if v}
        vus.update({k: v for k, v in traits.items() if k not in vus})
        if places is not None and m.places_orbites != places and (tour < tours // 2 or deplacees < 2):       # ensuite, deux fois au plus
            deplacees += tour >= tours // 2
            vus = {k: v for k, v in m.traits_vus.items() if v}       # une orbite a changé de place : les traits de l'ancienne ne comptent plus
        stable = vus == traits and (tour >= tours // 2 or m.angles_vus == angles)
        places = m.places_orbites
        if tour < tours // 2:
            angles = m.angles_vus
        # RG-28 : ce que les tours d'avant demandaient d'éloigner valait pour une pile plus grosse (ses traits n'étaient pas connus,
        # ou une étiquette vient de passer en bandeau) ; au-delà des premiers tours, deux fois au plus, pour ne pas osciller
        taille = m.pile.r_ext
        if taille < avant - 4.0 and (tour < tours // 2 or oublis < 2):
            oublis += tour >= tours // 2
            loin = [k for k in extra if isinstance(k, tuple) and k[0] == "trait"]
            for k in loin:
                del extra[k]
            stable = stable and not loin
        avant = taille
        for k, v in m.sg_besoin.items():
            if v > extra.get(k, 0.0) + 0.5:
                extra[k] = v
                stable = False
        for cid in sorted(m.bandeaux_voulus):
            if ("bandeau", cid) not in extra:
                extra[("bandeau", cid)] = True
                stable = False
        for k, v in m.poses_vues.items():
            if not v <= extra.get(k, set()):
                extra[k] = extra.get(k, set()) | v
                stable = False
        if not m.demandes and stable:
            break
        if tour == 2 * tours - 1:        # RG-25 : une étiquette qui n'a trouvé sa place à aucun tour passe en bandeau, à sa taille d'avant
            for cid in m.demandes & m.etiquettes:
                extra[("bandeau", cid)] = True
                extra.pop(cid, None)
                extra.pop(("etiquette", cid), None)
        if stable:                       # les traits étaient connus : le cercle doit vraiment grandir
            for cid in m.demandes:
                if ("bandeau", cid) not in extra or tour >= 2 * tours:
                    cle = ("etiquette", cid) if cid in m.etiquettes else cid
                    extra[cle] = extra.get(cle, 0.0) + (10.0 if tour < 2 * tours else 20.0)
        traits = vus
        if tour >= tours - 1 and not m.demandes and (stable or tour >= 2 * tours):
            break
    else:
        m.dire("RG-12", "le dessin a atteint le nombre de tours permis sans que toutes les annotations trouvent leur place")
    m.controle = CD.controler(m.geo)
    m.extra_final = extra
    if avec_moteur:
        return svg, m.constats, m.controle, m
    return svg, m.constats, m.controle


if __name__ == "__main__":
    g = json.load(open(sys.argv[1], encoding="utf-8"))
    svg, cs, ctl = dessiner(g)
    sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(sys.argv[1])[0] + ".svg"
    open(sortie, "w", encoding="utf-8").write(svg)
    for r, msg in cs:
        print(f"[{r}] {msg}")
    sans, avec = CD.resume(ctl)
    print(f"-- contrôle du dessin : {len(sans)} ligne(s) sans explication, {len(avec)} expliquée(s)")
    for c, r, msg, e in sans:
        print(f"   ! [{c} | {r}] {msg}")
    for c, r, msg, e in avec:
        print(f"   ~ [{c} | {r}] {msg} — {e}")
    print("->", sortie)
