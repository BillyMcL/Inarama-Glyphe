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
GAP_SOUS = 16            # couronne d'une pile secondaire (médaillon, petite pile, satellite complexe) : taille de référence
R0_MEDAILLON = 20        # Noyau réduit d'un médaillon (RS-09)
R_SYMBOLE = 10           # rayon d'un symbole (gen_glyphs)
CARDINAUX = (90, 270, 0, 180)   # nord, sud, est, ouest (RG-12)
DIAGONALES = (45, 135, 225, 315)
PROFONDEUR_ARC = 0.42    # un arc d'angle ne descend pas plus loin que 0,42 rayon dans sa forme (RA-05) : ses formes restent visibles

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
    return len(u) * adv(ak)


def _syll(s):
    return AL.dessin_syllabe(*s)


def _etendue(u):
    idx = [i for i, s in enumerate(u) if s is not None]
    b0, b1 = G.boite_syllabe(*u[idx[0]]), G.boite_syllabe(*u[idx[-1]])
    return idx[0], idx[-1], b0[0], b1[2]


def secteur_texte(cx, cy, rb, centre, u, ak):
    """La zone d'une annotation écrite le long d'un cercle (ligne de base rb, centrée sur l'angle « centre », le haut des
    lettres vers l'extérieur), mesurée sur les vrais signes."""
    n = len(u)
    pas = math.degrees(adv(ak) / rb)
    i0, i1, x0, x1 = _etendue(u)
    r0, r1 = rb - H_BAS * ak, rb - H_HAUT * ak
    rr = max(r0, 1.0)
    base = centre + (n - 1) / 2 * pas
    return {"forme": "secteur", "cx": cx, "cy": cy, "r0": r0, "r1": r1,
            "a0": base - i1 * pas - math.degrees(x1 * ak / rr), "a1": base - i0 * pas - math.degrees(x0 * ak / rr)}


def ecrire_cercle(cx, cy, rb, centre, u, ak, **meta):
    """Une annotation le long d'un cercle (comme gen_glyphs.label_alde) : (svg, objet texte du dessin)."""
    n = len(u)
    pas = math.degrees(adv(ak) / rb)
    out, boites = [], []
    for i, s in enumerate(u):
        if s is None:
            continue
        phi = -centre - (n - 1) / 2 * pas + i * pas
        x, y = cx + rb * math.cos(math.radians(phi)), cy + rb * math.sin(math.radians(phi))
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({phi + 90:.2f}) scale({ak}) translate({-ALW / 2 + 4},0) skewX(-14)" class="alde">{_syll(s)}</g>')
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
    w = largeur(u, ak)
    s0 = (L - w) / 2 if debut is None else debut
    i0, i1, bx0, bx1 = _etendue(u)
    t_lo = s0 + (i0 + 0.5) * adv(ak) + bx0 * ak
    t_hi = s0 + (i1 + 0.5) * adv(ak) + bx1 * ak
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
    for i, s in enumerate(u):
        if s is None:
            continue
        d = s0 + (i + 0.5) * adv(ak)
        x, y = x1 + ux * d, y1 + uy * d
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({alpha:.2f}) scale({ak}) translate({-ALW / 2 + 4},{dy:.2f}) skewX(-14)" class="alde">{_syll(s)}</g>')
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


def lire_valeur(v, pol, angles):
    v = v if isinstance(v, dict) else {}
    s = v.get("sorte")
    formes, arcs, complets, dessinable, note = [], [], [], True, ""
    exception = False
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
    elif s == "barrieres":
        formes = list(v["formes"]) if isinstance(v.get("formes"), list) else []
    elif s == "silhouette":
        formes = [] if v.get("forme") == "plein" else [v.get("forme")]
    elif s == "bornes":
        bas, haut = valeur_formes(v.get("plancher")), valeur_formes(v.get("plafond"))
        formes = bas + haut
        arcs += [(i, "plancher") for i in range(len(bas))] + [(len(bas) + i, "plafond") for i in range(len(haut))]   # RA-19
    elif s == "attente":
        if isinstance(v.get("ancienne"), dict):
            val = lire_valeur(v["ancienne"], pol, angles)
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
    return Valeur(formes, TR.spec_de(formes, pol), s or "", complets, arcs, dessinable, note, exception)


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
    return max(8.0, w / math.radians(150) * 1.15, adv(AK_ANGLE) / math.radians(PAS_MAX))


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


class Moteur:
    def __init__(self, g, extra=None):
        self.g = g
        self.extra = dict(extra or {})     # id → rayon ajouté (un tour précédent n'a pas trouvé de place)
        self.demandes = set()              # ids des cercles qui doivent grandir
        self._cache_eval = {}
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
                    w = 2 * largeur(unites([l.get("mot", "")]), AK_LIEN) + 12
                    a.porteur.liens_egaux.append((a.id, b.id, w))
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
            self.preparer_bande(a, b, l.get("mot", ""), l.get("egaux") is True, f"lien{k}", l.get("de"), l.get("vers"))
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

    def preparer_bande(self, a, b, mot, egaux, cle, de, vers):
        cb = (b["x"], b["y"]) if b.get("genre") not in ("anneau", "ancrage") else (b["cx"], b["cy"])
        ca = (a["x"], a["y"]) if a.get("genre") not in ("anneau", "ancrage") else (a["cx"], a["cy"])
        if a.get("genre") in ("anneau", "ancrage") and b.get("genre") in ("anneau", "ancrage"):
            self.dire("RL-06", f"lien {de} → {vers} : entre deux anneaux, il n'a pas de direction ; il n'est pas dessiné")
            return
        p = self.bord(a, cb)
        q = self.bord(b, ca if a.get("genre") not in ("anneau", "ancrage") else p)
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nx, ny = -(q[1] - p[1]) / L * LARGEUR_LIEN / 2, (q[0] - p[0]) / L * LARGEUR_LIEN / 2
        pts = [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]
        info = {"cle": cle, "forme": "poly", "pts": pts, "p": p, "q": q, "mot": mot, "egaux": egaux, "de": de, "vers": vers,
                "n": (nx, ny),
                "bout_de": (a.get("cx", a["x"]) if a.get("genre") in ("anneau", "ancrage") else a["x"],
                            a.get("cy", a["y"]) if a.get("genre") in ("anneau", "ancrage") else a["y"], a["r"], f"« {de} »"),
                "bout_vers": (b.get("cx", b["x"]) if b.get("genre") in ("anneau", "ancrage") else b["x"],
                              b.get("cy", b["y"]) if b.get("genre") in ("anneau", "ancrage") else b["y"], b["r"], f"« {vers} »")}
        self.ajouter_structure(info)
        self.mots_ecrits.append(mot)
        for bout, pt_ in ((a, p), (b, q)):
            if bout.get("genre") == "satellite":
                self.raccords.setdefault(bout.get("id_obj"), []).append((pt_, (nx, ny), (b if bout is a else a)))
        # l'étage du lien : celui du bout le plus intérieur (RL-04)
        if a.get("porteur_obj") is not None and a.get("porteur_obj") is b.get("porteur_obj"):
            a["porteur_obj"].liens_internes.append(info)          # deux satellites d'un même cercle (RL-05)
            return
        cands = []
        for bout in (a, b):
            if bout.get("pile") is not None:
                cands.append((bout["pile"].profondeur, bout.get("niveau", 0), bout))
        cands.sort(key=lambda t: (t[0], t[1]))
        bout = cands[0][2]
        bout["pile"].au_niveau(bout.get("niveau", 0), ("lien", info))

    def peindre_lien(self, info):
        """Un lien : une bande double fermée, son mot écrit de celui qui porte vers celui qui reçoit (RL-01 à RL-03, RL-07)."""
        p, q, pts, mot = info["p"], info["q"], info["pts"], info["mot"]
        grp = "lien:" + info["cle"]
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        self.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts),
                  {"t": "papier", "forme": "poly", "pts": pts, "quoi": "lien", "id": info["cle"]})
        self.emit("", {"t": "lien", "forme": "poly", "pts": pts, "p": p, "q": q, "de": info["de"], "vers": info["vers"], "mot": mot,
                       "bout_de": info["bout_de"], "bout_vers": info["bout_vers"]})
        for i in range(4):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
            self.emit(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="ink-s"/>',
                      {"t": "trait", "forme": "seg", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "ep": EP_S, "quoi": "lien", "id": info["cle"], "groupe": grp})
        u = unites([mot])
        ak = AK_LIEN
        if (2 * largeur(u, ak) + 8 if info["egaux"] else largeur(u, ak) + 6) > L:
            self.dire("RL-01", f"lien « {mot} » : la bande est trop courte pour son mot ({L:.0f} unités)")
        if info["egaux"]:      # le mot deux fois, de chaque bout vers le milieu (RL-07)
            for (x1, y1), (x2, y2) in ((p, q), (q, p)):
                svg, it, _ = ecrire_ligne(x1, y1, x2, y2, u, ak, debut=3, groupe=grp, quoi="mot de lien", id=info["cle"], mots=mot)
                self.emit(svg, it)
        else:
            svg, it, _ = ecrire_ligne(p[0], p[1], q[0], q[1], u, ak, groupe=grp, quoi="mot de lien", id=info["cle"], mots=mot)
            self.emit(svg, it)
        self.etendre(p[0], p[1], LARGEUR_LIEN)
        self.etendre(q[0], q[1], LARGEUR_LIEN)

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
            if n in AL.HOMOGRAPHES:
                autres = ", ".join(x.lower() for x in AL.HOMOGRAPHES[n])
                self.dire("RG-16 bis", f"« {m} » a le même dessin en Alde que « {autres} » (transcription provisoire, aucune graphie inventée)")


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
        self.angles_sat = []                        # angles des satellites et symboles posés
        self.rayons_sat = []
        self.sans_trait = False

    # ---- tailles
    @property
    def ak(self):
        return AK_SAT if self.place == "satellite" else AK_ANNEAU

    def bande(self):
        """La bande double paroi (RT-02) ; 0 pour l'étiquette et le cercle vide, qui n'en ont pas."""
        if self.etiquette or self.vide:
            return 0.0
        return BAND_S if self.place == "satellite" else BAND_A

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
                # entre le milieu d'un côté et le cercle, au moins 2,5 de blanc (sinon on ne lit qu'un cercle épais)
                creux = 1 - math.cos(math.pi / arg)
                base = max(base, (2.5 / creux) if sorte != "satellite" else (1.0 / creux + 2.5))
        return base

    def profondeur_angles(self):
        """Jusqu'où les arcs et les angles complets descendent dans le cercle (RA-05)."""
        prof = 0.0
        for i, mot in self.val.arcs:
            if i >= len(self.val.spec):
                continue
            w = largeur(unites([mot]), AK_ANGLE)
            for _, ouverture, genre in sommets(self.val.spec[i], 1):
                _, rho = geo_arc(genre, ouverture, w)
                prof = max(prof, profondeur_arc(rho, AK_ANGLE))
        for mot in self.val.complets:
            prof = max(prof, profondeur_arc(rho_complet(largeur(unites([mot]), AK_ANGLE)), AK_ANGLE))
        return prof

    def rayon_angles(self):
        """RA-05 : le cercle grandit pour que ses arcs se lisent sans se toucher au centre."""
        p = self.profondeur_angles()
        return p / PROFONDEUR_ARC if p else 0.0

    # ---- les annotations de valeur (section 6), formes au rayon r autour de (cx, cy)
    def plan_angles(self, cx, cy, r, sats, pts_liens=(), angles_liens=()):
        """Où vont les angles complets et les arcs, sans rien peindre (sert à la mesure et à la peinture).
        sats : disques (x, y, r) des satellites et symboles ; pts_liens : points des liens qui passent au-dessus.
        Rend (paires des angles complets, nombre d'angles complets sans paire libre, arcs : liste de dicts avec « raison »)."""
        ak = AK_ANGLE
        segs = [(i, ((cx + x1, cy + y1), (cx + x2, cy + y2))) for i, spec in enumerate(self.val.spec)
                for (x1, y1), (x2, y2) in TR.strokes(r, [spec])]
        pts_formes = {}
        for i, ((x1, y1), (x2, y2)) in segs:
            n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
            pts_formes.setdefault(i, []).extend((x1 + (x2 - x1) * t / n, y1 + (y2 - y1) * t / n) for t in range(n + 1))
        tous_pts_formes = [p for v in pts_formes.values() for p in v]
        # les angles complets : la paire cardinale libre (nord-sud d'abord, RA-08, RG-12), sinon les diagonales (RG-11) ;
        # une paire n'est libre que si aucun satellite ni lien n'y est, et si aucune forme ne la coupe (RA-10 : un angle
        # complet est un angle entier)
        n_c = len(self.val.complets)
        paires, manque, rhos = [], 0, {}
        zones_complets = []
        if n_c:
            # RA-08, RG-12 : les paires cardinales d'abord (nord-sud, puis est-ouest ; l'inverse avec une exception, RA-18) ;
            # les diagonales seulement si les quatre points cardinaux portent réellement un satellite. Un point cardinal pris
            # par un satellite : l'angle complet partage sa place et grandit autour de lui (RG-11, RA-09). Un lien, lui, prend
            # la place (RL-04).
            sat_pos = [(angle_de(x - cx, y - cy), sr, math.hypot(x - cx, y - cy)) for x, y, sr in sats if math.hypot(x - cx, y - cy) > 1]
            quatre = all(any(ecart(ce, a) < 20 for a, _, _ in sat_pos) for ce in CARDINAUX)
            cards = [(0, 180), (90, 270)] if self.val.exception else [(90, 270), (0, 180)]
            diags = [(135, 315), (45, 225)]
            axes = (diags + cards) if quatre else (cards + diags)
            if n_c == 3:
                axes = [(90 + 60 * k, 270 + 60 * k) for k in range(3)]

            def rho_point(e, mot):
                rho = rho_complet(largeur(unites([mot]), ak))
                for a, sr, d in sat_pos:
                    if ecart(e, a) < 20:
                        # le disque du satellite, vu depuis le sommet de l'angle complet
                        px, py = G.pt_math(cx, cy, r, e)
                        sx, sy = G.pt_math(cx, cy, d, a)
                        rho = max(rho, math.hypot(sx - px, sy - py) + sr + 2.5)
                return rho

            def bloque_lien(ax):
                return any(ecart(e, a) < 20 for e in ax for a in angles_liens)
            restants = [ax for ax in axes]
            for mot in self.val.complets:
                choix = next((ax for ax in restants if not bloque_lien(ax)), None)
                if choix is None:
                    manque += 1
                    choix = restants[0] if restants else axes[0]
                paires.append(choix)
                if choix in restants:
                    restants.remove(choix)
                for e in choix:
                    rho = rho_point(e, mot)
                    rhos[(mot, e)] = rho
                    px, py = G.pt_math(cx, cy, r, e)
                    zones_complets.append({"forme": "secteur", "cx": px, "cy": py, "r0": 0.0,
                                           "r1": rb_arc(rho, ak) - H_HAUT * ak + 0.5, "a0": e + 98, "a1": e + 262})
        ex_points = [e for pr in paires for e in pr] if (self.val.exception and n_c) else []
        # les arcs de forme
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
                    if any(ecart(ang, e) < 12 for e in ex_points):
                        raison = "angle complet"                              # RA-18 : l'exception laisse sa place
                    elif any(G.dist_zone(region, sx, sy) < sr + 1 for sx, sy, sr in sats):
                        raison = "satellite"                                  # RG-16
                    elif any(G.dist_zone(region, x, y) < rad + 1 for x, y, rad in pts_liens):
                        raison = "lien"                                       # RL-04 : l'arc cède sa place au lien
                    elif any(G.dist_zone(region, x, y) < EP_S + 0.6 for x, y in autres):
                        raison = "forme"                                      # RA-05 : une autre forme le couperait
                    elif any(G.dist_zone(z, x, y) < 0.8 for z in zones_complets for x, y in G.points_zone(region, 2.0)):
                        raison = "angle complet"
                    arcs.append({"i": i, "mot": mot, "v": (vx, vy), "a1": a1, "a2": a2, "rho": rho, "rb": rb, "raison": raison, "k": k,
                                 "region": region})
        self._rhos_complets = rhos
        return paires, manque, arcs, zones_complets

    def peindre_angles(self, cx, cy, r, disques_sat):
        """Arcs dans chaque angle d'une forme (RA-01 à RA-04) et satellites d'angle complet (RA-06 à RA-08).
        Un arc cède sa place s'il tombe sous un satellite (RG-16), sous un lien (RL-04) ou sur une autre forme (RA-05)."""
        m = self.m
        ak = AK_ANGLE
        liens = [s for s in m.structures if s.get("p") is not None]          # les liens (pas les traits d'orbite)
        pts_liens = [p for s in liens for p in s["_pts"] if math.hypot(p[0] - cx, p[1] - cy) < r * 1.1 + 2]
        angles_liens = [angle_de(x - cx, y - cy) for x, y, _ in pts_liens if r * 0.4 < math.hypot(x - cx, y - cy)]
        paires, manque, arcs, _ = self.plan_angles(cx, cy, r, disques_sat, pts_liens, angles_liens)
        if manque:
            m.dire("RG-11, RA-09", f"« {self.id} » : pas assez de paires libres pour les angles complets : un emplacement est partagé")
        for i, mot in self.val.arcs:
            cands = [c for c in arcs if c["i"] == i and c["mot"] == mot]
            garder = [c for c in cands if c["raison"] is None]
            expl = None
            if not garder and cands:
                ordre = {"forme": 0, "angle complet": 1, "lien": 2, "satellite": 3}
                meilleur = min(cands, key=lambda c: ordre.get(c["raison"], 9))
                garder = [meilleur]
                expl = (f"conflit : chaque angle de la forme {self.val.formes[i]} de « {self.id} » est pris "
                        f"({meilleur['raison']}) ; RA-02/RA-03 veulent un arc dans chaque angle, RG-16 et RA-05 qu'il se lise ; "
                        f"un seul arc « {mot} » est gardé pour ne pas perdre le sens")
                m.dire("RA-05, RG-16", f"« {self.id} » : {expl}")
            u = unites([mot])
            for c in garder:
                grp = f"arc:{self.id}:{i}:{c['k']}:{c['a1']:.0f}"
                vx, vy = c["v"]
                m.emit(svg_arc(vx, vy, c["rho"], c["a1"], c["a2"], "ink-t"),
                       {"t": "trait", "forme": "arc", "cx": vx, "cy": vy, "r": c["rho"], "a0": c["a1"], "a1": c["a2"], "ep": EP_T,
                        "quoi": "arc d'angle", "id": self.id, "groupe": grp})
                svg, it = ecrire_cercle(vx, vy, c["rb"], (c["a1"] + c["a2"]) / 2, u, ak, groupe=grp, quoi="mot d'arc", id=self.id, mots=mot)
                if expl:
                    it["expl"] = {"traverse": expl, "chevauchement": expl, "cache": expl}
                m.emit(svg, it)
        # les angles complets
        rhos = getattr(self, "_rhos_complets", {})
        for mot, (e1, e2) in zip(self.val.complets, paires):
            u = unites([mot])
            for e in (e1, e2):
                rho = rhos.get((mot, e), rho_complet(largeur(u, ak)))
                px, py = G.pt_math(cx, cy, r, e)
                grp = f"complet:{self.id}:{e:.0f}"
                rh = rb_arc(rho, ak) - H_HAUT * ak + 2.0
                fond = [(px, py)] + [G.pt_math(px, py, rh, e + 95 + 170 * j / 24) for j in range(25)]
                m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in fond),
                       {"t": "papier", "forme": "poly", "pts": fond, "quoi": "angle complet", "id": self.id, "sous_texte": True,
                        "expl": {"masque": "RA-06 : l'angle complet passe au-dessus des formes, sans trait en son milieu ; son papier "
                                           "cache donc ce qu'elles ont sous lui (conflit avec la lisibilité des formes, RS-06)"}})
                m.emit(svg_arc(px, py, rho, e + 180 - 80, e + 180 + 80, "ink-t"),
                       {"t": "trait", "forme": "arc", "cx": px, "cy": py, "r": rho, "a0": e + 100, "a1": e + 260, "ep": EP_T,
                        "quoi": "angle complet", "id": self.id, "groupe": grp})
                svg, it = ecrire_cercle(px, py, rb_arc(rho, ak), e + 180, u, ak, groupe=grp, quoi="mot d'angle complet", id=self.id, mots=mot)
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
        etages = [e for e in liste(etages) if isinstance(e, dict)]
        etages.sort(key=lambda e: ORDRE.get(nom_critere(e.get("critere")) or "", 99))      # G-13 ; tri stable : « puis » (RS-01)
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
                elif est_petite_pile(c):
                    membres.append(Pile(m, c.get("etages"), verbe, None, f"petite pile « {c.get('id')} »", id_=c.get("id"), complexe=True, parent=self))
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
            bande = c.bande()
            smax = max([self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5 if c.symboles else 0] + [0])
            prec_sat = 0.0
            for k2 in range(k):
                pc = self.anneaux[k2].get("cercle")
                if pc is not None:
                    ps = max([self.rayon_sat(s) for s in pc.satellites] + [R_SYMBOLE + 2.5 if pc.symboles else 0] + [0])
                    if ps:
                        prec_sat = max(prec_sat, self.anneaux[k2]["rmid"] + ps + 3)
            prof = c.profondeur_angles()
            if k == 0 and self.r0 is None:
                # RS-07 : pas de disque au centre, le premier anneau est le centre ; il grandit pour se lire (RS-06)
                rin = max(12.0, c.rayon_formes_lisible("orbite"), c.rayon_angles())
            else:
                rin = prec + gap
                rin = max(rin, prec + smax - bande / 2 + 3)       # un satellite ne passe pas sous l'anneau intérieur (RS-02 bis)
                rin = max(rin, prec_sat)                           # ni sur l'encart de l'anneau suivant (RG-03)
                rin = max(rin, prec + prof + 3, prec_sat + prof)   # RA-05 : les arcs se lisent, sans passer sous l'anneau intérieur
                prof2 = self.profondeur_plan(c, rin)
                rin = max(rin, prec + prof2 + 3, prec_sat + prof2)
                rin = max(rin, c.rayon_angles())
            rin = self.rayon_lisible(c, "anneau", rin)
            # un côté de polygone ne doit pas longer le cercle de l'anneau intérieur (les deux traits se colleraient)
            for kind, arg, rot in c.val.spec:
                if kind == "poly" and k > 0:
                    ca = math.cos(math.pi / arg)
                    if abs(rin * ca - prec) < 8.0:
                        rin = (prec + 8.0) / ca
            # deux anneaux voisins dont les satellites tombent au même angle : on écarte (gen_glyphs.ring_geo ; RG-11 bis)
            if k > 0 and self.anneaux[k - 1].get("cercle") is not None and c.satellites:
                pc = self.anneaux[k - 1]["cercle"]
                pa, ca = self.motif(pc), self.motif(c)
                prs = [self.rayon_sat(x) for x in pc.satellites] + [R_SYMBOLE + 2.5] * len(pc.symboles)
                crs = [self.rayon_sat(x) for x in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
                pmid = self.anneaux[k - 1]["rmid"]
                for a1, r1 in zip(pa, prs):
                    for a2, r2 in zip(ca, crs):
                        if ecart(a1, a2) < 1:
                            rin = max(rin, pmid + r1 + r2 + 3 - bande / 2)
            if c.vide:
                rin += self.m.extra.get(c.id, 0.0)
            if k > 0 and self.anneaux[k - 1].get("cercle") is not None and self.anneaux[k - 1]["cercle"].vide and c.val.spec:
                pv = self.anneaux[k - 1]
                rin0 = rin
                for _ in range(80):
                    cs_, _rb = Pile.centres_vide(pv["cercle"], 0.0, 0.0, pv["rin"], c.val.spec, rin)
                    if len(cs_) >= 2:
                        break
                    rin += 2.0
                if rin > rin0:
                    self.m.dire("RG-18", f"« {c.id} » s'écarte de {rin - rin0:.0f} du cercle vide « {pv['cercle'].id} » : sans cela, ses côtés "
                                         f"longeraient les mots du cercle vide (l'anneau n'est pas agrandi pour loger le vide dans le creux de sa forme)")
            a["rin"] = rin
            a["rout"] = rin + bande
            a["rmid"] = rin + bande / 2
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

    def rayon_sat(self, s):
        """L'encombrement d'un satellite autour de son centre ; on fixe en passant ses rayons (RS-06 : il prend la taille
        qu'il lui faut pour que sa forme, ses mots et ses arcs se lisent)."""
        if isinstance(s, Pile):
            if not hasattr(s, "r_total"):
                s.mesurer()
            return s.r_total
        if getattr(s, "_foot", None) is not None:
            return s._foot
        bande = s.bande()
        r = max(s.rayon_formes_lisible("satellite"), s.rayon_angles()) + 2.5      # les formes sont tracées à r - 2,5
        r = self.rayon_lisible(s, "satellite", r)
        s.r_base = r
        s.r_out = r + bande
        s.r_texte = r + s.epaisseur_texte()
        kids = max([self.rayon_sat(k) for k in s.satellites] + [R_SYMBOLE + 2.5 if s.symboles else 0] + [0])
        s._foot = max(s.r_out, s.r_texte) + 2.5
        if kids:
            s._foot = max(s._foot, r + bande / 2 + kids)
        return s._foot

    def rayon_orbite(self, x):
        if isinstance(x, Pile):
            return x.r_total
        bande = x.bande()
        r = max(x.rayon_formes_lisible("orbite"), x.rayon_angles())
        r = self.rayon_lisible(x, "orbite", r)
        x.r_formes = r
        x.r_bande = bande
        kids = max([self.rayon_sat(s) for s in x.satellites] + [R_SYMBOLE + 2.5 if x.symboles else 0] + [0])
        x.r_tout = max(r + bande, r + x.epaisseur_texte()) + (kids if kids else 0)
        return r + bande

    def motif(self, c):
        """Les angles où se poseront les satellites et les symboles de ce cercle, dans l'ordre satellites puis symboles
        (même règle que le placement, sans le choix nord ou sud qui dépend du tracé)."""
        return angles_satellites(c, [self.rayon_sat(s) for s in c.satellites], None)

    def rmid_min(self, c):
        """Le rayon où les satellites de ce cercle tiennent sans se toucher (et, pour un lien « égaux », avec la place de ses deux mots)."""
        angs = self.motif(c)
        rs = [self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
        need = 0.0
        for i in range(len(angs)):
            for j in range(i + 1, len(angs)):
                d_ = ecart(angs[i], angs[j])
                if d_ > 0:
                    need = max(need, (rs[i] + rs[j] + 4) / (2 * math.sin(math.radians(d_) / 2)))
        ids = [s.id for s in c.satellites]
        for ia, ib, w in c.liens_egaux:                    # RL-07 : la place des deux mots entre les deux satellites
            if ia in ids and ib in ids:
                i, j = ids.index(ia), ids.index(ib)
                d_ = max(ecart(angs[i], angs[j]), 1)
                need = max(need, (w + rs[i] + rs[j]) / (2 * math.sin(math.radians(d_) / 2)))
        return need

    def evaluer(self, c, r, sorte, sans_formes=False):
        """Ce que donne le cercle c au rayon r (cercle intérieur), sans rien peindre : (texte à sa place, angles complets sans
        paire libre, formes dont aucun arc ne se lit, arcs qui cèdent leur place). Même calcul que la peinture."""
        cle = (id(c), round(r, 2), sorte, sans_formes)
        if cle in self.m._cache_eval:
            return self.m._cache_eval[cle]
        rf = r - 2.5 if sorte == "satellite" else r
        band = c.bande()
        angs = self.motif(c)
        rs = [self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
        rm = r + band / 2
        sats = [(*G.pt_math(0.0, 0.0, rm, a), rr + 0.5) for a, rr in zip(angs, rs)]
        paires, manque, arcs, zones_c = c.plan_angles(0.0, 0.0, rf, sats)
        bloques = sum(1 for a in arcs if a["raison"] is not None)
        perdues = 0
        for i in {a["i"] for a in arcs}:
            if all(a["raison"] is not None for a in arcs if a["i"] == i):
                perdues += 1
        u = unites(c.mots)
        texte_ok = 2                       # 2 : près d'un point cardinal ; 1 : ailleurs (étiquette coincée par ses formes) ; 0 : nulle part
        if u and not c.vide:
            rb = r + c.decalage()
            if not texte_tient(u, c.ak, rb):
                texte_ok = 0
            else:
                cardinaux_pris = all(any(ecart(ce, a) < 1 for a in angs) for ce in CARDINAUX)
                cands = DIAGONALES if cardinaux_pris else CARDINAUX
                obst = list(sats)
                if c.etiquette and not sans_formes:
                    for (x1, y1), (x2, y2) in TR.strokes(rf, c.val.spec):
                        n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
                        obst += [(x1 + (x2 - x1) * t / n, y1 + (y2 - y1) * t / n, EP_S + 1.5) for t in range(n + 1)]
                    for a in arcs:
                        if a["raison"] is None:
                            obst += [(x, y, 0.0) for x, y in G.points_zone(a["region"], 2.0)]
                    for z in zones_c:
                        obst += [(x, y, 0.0) for x, y in G.points_zone(z, 2.0)]
                essais = list(cands) + [ce + s_ * d for d in range(2, 21, 2) for ce in CARDINAUX for s_ in (1, -1)]
                if any(not zone_touche(secteur_texte(0.0, 0.0, rb, ce, u, c.ak), obst, 0.5) for ce in essais):
                    texte_ok = 2
                elif c.etiquette and any(not zone_touche(secteur_texte(0.0, 0.0, rb, a, u, c.ak), obst, 0.5) for a in range(0, 360, 2)):
                    texte_ok = 1
                else:
                    texte_ok = 0
        res = (texte_ok, manque, perdues, bloques)
        self.m._cache_eval[cle] = res
        return res

    def profondeur_plan(self, c, r, sorte="anneau"):
        """Jusqu'où descendent vraiment les arcs et les angles complets de c au rayon r (un angle complet qui partage sa place
        avec un satellite grandit, RA-09) : la mesure laisse cette place au-dessus de l'anneau intérieur."""
        if not (c.val.arcs or c.val.complets):
            return 0.0
        band = c.bande()
        angs = self.motif(c)
        rs = [self.rayon_sat(s) for s in c.satellites] + [R_SYMBOLE + 2.5] * len(c.symboles)
        sats = [(*G.pt_math(0.0, 0.0, r + band / 2, a), rr + 0.5) for a, rr in zip(angs, rs)]
        paires, manque, arcs, zones_c = c.plan_angles(0.0, 0.0, r, sats)
        prof = 0.0
        for z in zones_c + [a["region"] for a in arcs if a["raison"] is None]:
            for x, y in G.points_zone(z, 2.0):
                prof = max(prof, r - math.hypot(x, y))
        return prof + 0.6

    def rayon_couvert(self, c):
        """RS-06, RG-06 : quand un cercle porte des formes, ses satellites n'en cachent que le bord : le disque d'un satellite
        ne descend pas plus bas que 55 % du rayon des formes."""
        if not c.satellites:
            return 0.0
        b = c.bande() / 2
        simples = [self.rayon_sat(s) for s in c.satellites if not isinstance(s, Pile)]
        complexes = [s.r_pile for s in c.satellites if isinstance(s, Pile)]
        need = 0.0
        if simples:
            need = max(need, (max(simples) - b) / (0.45 if c.val.spec else 0.6))
        if complexes:
            need = max(need, (max(complexes) - b) / (0.45 if c.val.spec else 0.75))  # il ne couvre pas plus d'un quart au-delà du centre
        return max(0.0, need)

    def rayon_lisible(self, c, sorte, depart):
        """RS-06, RA-05, RG-12 : le plus petit rayon (à partir de « depart ») où le cercle se lit : son annotation a sa
        place, ses angles complets une paire libre, ses arcs ne sont coupés ni par une autre forme ni par un satellite.
        On compare à ce que donnerait un très grand cercle : ce qui reste impossible là (deux sommets confondus) ne
        fait pas grandir le cercle, et sera dit à la peinture."""
        band = c.bande()
        r = max(depart, self.rmid_min(c) - band / 2, self.rayon_couvert(c) + (2.5 if sorte == "satellite" else 0.0))
        r = self.rayon_pour_texte(c, r)
        r += self.m.extra.get(c.id, 0.0)
        if not (c.val.arcs or c.val.complets or unites(c.mots)):
            return r
        rmax = max(r * 3 + 60, 260.0)
        cible = list(self.evaluer(c, rmax, sorte))
        # RG-01 : un cercle ne grandit pas sans fin pour sa seule étiquette (une étiquette dont les formes inscrites tiennent
        # tout le tour) ; au-delà de 1,6 fois sa taille de départ (ou 25 de plus), on ne cherche plus à loger l'étiquette par la taille : le
        # conflit est dit, avec le rayon qu'il faudrait
        plafond_texte = max(1.6 * r, r + 25)
        if c.etiquette and unites(c.mots):
            def plus_petit(niveau, sans_formes=False, depart=r):
                x = depart
                while x < 1500:
                    if self.evaluer(c, x, sorte, sans_formes)[0] >= niveau:
                        return x
                    x = x * 1.03 + 0.5
                return None
            # ce que demandent les seuls satellites (RG-12 : on agrandit pour que le texte passe entre eux) : toujours tenu
            r_sat = plus_petit(1, sans_formes=True) or r
            r = max(r, r_sat)
            plafond_texte = max(1.6 * r, r + 25)
            b2, b1 = plus_petit(2, depart=r), plus_petit(1, depart=r)
            if b2 is not None and b2 <= plafond_texte:
                cible[0] = 2
            elif b1 is not None and b1 <= plafond_texte:
                cible[0] = 1                           # place décalée (conflit dit à la peinture)
            else:
                cible[0] = 0                           # aucune place sans un cercle démesuré : conflit dit à la peinture
                c._rayon_necessaire = min([b for b in (b1, b2) if b is not None], default=None)
        x = r
        while x < rmax:
            e = self.evaluer(c, x, sorte)
            if e[0] >= cible[0] and e[1] <= cible[1] and e[2] <= cible[2] and e[3] <= cible[3]:
                return x
            x = x * 1.04 + 0.5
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
        # 2. le sous-glyphe d'abord (RG-09 bis), sur l'axe nord-sud (RG-08)
        pris = [(a, 0, 1e6) for a in reserves]
        for sg, p in self.sous_glyphes:
            d = self.r_ext + 40 + p.r_total
            ang = 90
            p.placer(ox, oy - d, reserves=(270,), arrivee=270)
            pris.append((ang, p.r_total, d))
            m.ancres[sg.get("id")] = {"x": ox, "y": oy - d, "r": p.r_pile, "genre": "sous_glyphe", "pile": self, "niveau": 10 ** 6}
            m.disques.append(Disque(sg.get("id"), ox, oy - d, p.r_pile, "sous-glyphe", self.ascendants))
        # 3. les orbites, par priorité : Impacts, puis Composantes, puis les autres (RG-09 bis)
        prio = sorted(self.orbites, key=lambda o: {"impact": 0, "composante": 1}.get(o["critere"], 2))
        for o in prio:
            self.placer_orbite(o, pris)

    def satellites_exterieurs(self, niveau):
        """(angle, rayon, rmid) des satellites et symboles des anneaux extérieurs à un étage : un trait ne passe pas dessus."""
        out = []
        for k2, an in enumerate(self.anneaux):
            c = an.get("cercle")
            if k2 > niveau and c is not None:
                for a_s, r_s in zip(c.angles_sat, c.rayons_sat):
                    out.append((a_s, r_s, an["rmid"]))
        return out

    def placer_orbite(self, o, pris):
        m, ox, oy = self.m, self.ox, self.oy
        n = len(o["membres"])
        rs = list(o["r"])
        if n == 1:
            cands = [[90], [270], [0], [180], [135], [45], [225], [315]]
        elif n == 2:
            # RG-09 et Q2 : une orbite chargée au nord et au sud, une simple à l'est et à l'ouest ; sinon les diagonales,
            # en gardant la symétrie verticale (une paire : nord-ouest et nord-est)
            cands = ([[90, 270], [180, 0]] if o["charge"] else [[180, 0], [90, 270]]) + [[135, 45], [225, 315]]
        else:
            pas = 360 / n
            cands = [[(90 + k * pas) % 360 for k in range(n)], [(90 + pas / 2 + k * pas) % 360 for k in range(n)]]
        choisi, dist = None, None
        tout = o["r_tout"]
        exterieurs = self.satellites_exterieurs(o["niveau"])
        base = self.r_ext + max(30, largeur(unites([o["critere"]]), AK_TRAIT) + 2 * TROU + 16)

        def distances(c):
            """Chaque cercle d'orbite à sa propre distance (un petit cercle n'est pas tenu loin par un grand : RG-01) ; mêmes
            distances à l'est et à l'ouest et pour deux places symétriques (RG-04, RG-10) ; à partir de trois, des voisins qui ne
            se touchent pas et un polygone (RS-04) qui passe hors de la pile."""
            ds = [base + t for t in tout]
            if n == 2 and c == [180, 0]:
                ds = [max(ds)] * 2
            for i in range(n):
                for j in range(n):
                    if i != j and ecart(c[i], 180 - c[j]) < 1:
                        ds[i] = ds[j] = max(ds[i], ds[j])
            if n >= 3:
                for _ in range(400):
                    ok = True
                    for i in range(n):
                        j = (i + 1) % n
                        pi_, pj = TR.pt(ds[i], c[i]), TR.pt(ds[j], c[j])
                        if math.hypot(pi_[0] - pj[0], pi_[1] - pj[1]) < tout[i] + tout[j] + 14:
                            ok = False
                        if G.dist_point_segment(0.0, 0.0, *pi_, *pj) < self.r_ext + 12:
                            ok = False
                    if ok:
                        break
                    ds = [d_ * 1.02 for d_ in ds]
            return ds

        for c in cands:
            rr = [max(rs)] * 2 if (n == 2 and c == [180, 0]) else list(o["r"])
            ds = distances(c)

            def libre(ang, t, d):
                for (aa, rr_, dd) in pris:
                    if math.hypot(*(a - b for a, b in zip(TR.pt(d, ang), TR.pt(dd, aa)))) < t + rr_ + 10:
                        return False
                    # un cercle ne se pose pas sur le trait d'une autre orbite (ni un trait sur un cercle) : même direction
                    if ecart(ang, aa) < max(math.degrees(math.asin(min(1, (t + 6) / d))), math.degrees(math.asin(min(1, (rr_ + 6) / dd)))):
                        return False
                for a_s, r_s, rm in exterieurs:       # le trait ne passe pas sur un satellite d'un anneau extérieur
                    if ecart(ang, a_s) < math.degrees(math.asin(min(1, (r_s + LARGEUR_LIEN / 2 + 2) / rm))):
                        return False
                return True
            if all(libre(ang, t, d_) for ang, t, d_ in zip(c, tout, ds)):
                choisi, dists, rs = c, ds, rr
                break
        if choisi is None:
            choisi = cands[0]
            dists = distances(choisi)
            rs = [max(rs)] * 2 if (n == 2 and choisi == [180, 0]) else list(o["r"])
            m.dire("RG-09 bis", f"orbite {o['critere']} : aucune place libre, posée sur sa première place malgré un chevauchement")
        o["angles"], o["dists"], o["rs"] = choisi, dists, rs
        o["r_niveau"] = self.anneaux[o["niveau"]]["rout"]
        for x, ang, r, t, dist in zip(o["membres"], choisi, rs, tout, dists):
            px, py = TR.pt(dist, ang)
            cx, cy = ox + px, oy + py
            pris.append((ang, t, dist))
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
                self.placer_satellites(x, cx, cy, x.r_formes, x.r_formes + x.r_bande / 2, x.r_formes + x.r_bande, None, None, None,
                                       prec=0, arrivee=arrivees)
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

        angles = angles_satellites(c, rayons[:len(autres)], couvert, m)
        c.angles_sat = list(angles)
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
            m.disques.append(Disque(s.id, sx, sy, s.r_out, "satellite", s.ascendants))
            self.placer_satellites(s, sx, sy, s.r_base, s.r_base + s.bande() / 2, s.r_out, k, None, None, prec=0)

    def au_niveau(self, k, chose):
        self.niveaux.setdefault(k, []).append(chose)

    # -------------------------------------------------------------- les traits d'orbite (RS-04), préparés avant la peinture
    def preparer_traits(self, o):
        m, ox, oy = self.m, self.ox, self.oy
        o["traits"] = []
        for j, (x, ang, r, dist) in enumerate(zip(o["membres"], o["angles"], o["rs"], o["dists"])):
            if getattr(x, "sans_trait", False):
                continue                                  # un lien « choix » ou « hasard » remplace le trait simple
            p1 = TR.pt(o["r_niveau"], ang)
            fin = dist - (x.r_pile if isinstance(x, Pile) else (x.r_formes + x.r_bande))
            p2 = TR.pt(fin, ang)
            seg = {"cle": f"trait:{id(o)}:{j}", "forme": "seg", "x1": ox + p1[0], "y1": oy + p1[1], "x2": ox + p2[0], "y2": oy + p2[1],
                   "ep": EP_S, "membre": x, "ang": ang}
            m.ajouter_structure(seg)
            seg["_pts"].append((ox + p1[0], oy + p1[1], 4.0))         # le pied du trait : l'annotation de l'anneau s'en écarte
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
                       "ep": EP_S}
                m.ajouter_structure(seg)
                o["cotes"].append(seg)

    def peindre_traits(self, o):
        """RS-04 : chaque cercle d'orbite relié à la pile par un trait simple qui porte le nom de l'étage, du niveau de l'étage,
        par-dessus les anneaux extérieurs ; à partir de trois cercles, le polygone qui les joint, le nom sur chaque côté.
        RT-03 bis : le trait s'interrompt pour son nom, et là où il passe sur une annotation déjà peinte (un mot d'anneau,
        un angle complet, un arc)."""
        m = self.m
        u = unites([o["critere"]])
        for seg in o["traits"]:
            # le nom sur la partie du trait hors de la pile
            x1, y1, x2, y2 = seg["x1"], seg["y1"], seg["x2"], seg["y2"]
            L = math.hypot(x2 - x1, y2 - y1) or 1
            t0 = max(0.0, (self.r_ext + 2) - o["r_niveau"])
            a_niv = self.anneaux[o["niveau"]].get("cercle")
            self.trait_annote(seg, u, t0, L, "trait d'orbite", o["critere"], sauf_groupes=(f"annotation:{a_niv.id}",) if a_niv else ())
        for seg in o["cotes"]:
            L = math.hypot(seg["x2"] - seg["x1"], seg["y2"] - seg["y1"]) or 1
            self.trait_annote(seg, u, 0.0, L, "côté de polygone", o["critere"])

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
        place = None
        if t1 - t0 > w + 2 * TROU + 2:
            milieu = (t0 + t1) / 2
            essais = sorted({round(milieu + s * k, 2) for k in range(0, int((t1 - t0) / 2) + 1, 2) for s in (1, -1)},
                            key=lambda c: abs(c - milieu))
            for c in essais:
                a, b = c - w / 2, c + w / 2
                if a < t0 + TROU or b > t1 - TROU:
                    continue
                if sens_direct:
                    z, lo, hi, s0 = zone_ligne(x1, y1, x2, y2, u, AK_TRAIT, debut=a)
                else:
                    z, lo, hi, s0 = zone_ligne(x2, y2, x1, y1, u, AK_TRAIT, debut=L - b)
                if not zone_touche(z, obst, 0.5):
                    place = (a, b)
                    break
        trous = []
        svg_txt, it_txt = "", None
        if place is None:
            m.dire("RS-04", f"orbite {critere} : le {quoi} n'a pas de place libre pour porter le nom de l'étage")
        else:
            a, b = place
            if sens_direct:
                svg_txt, it_txt, (lo, hi) = ecrire_ligne(x1, y1, x2, y2, u, AK_TRAIT, debut=a, groupe=grp, quoi=f"nom d'étage ({quoi})", id=critere, mots=critere)
            else:
                svg_txt, it_txt, (lo, hi) = ecrire_ligne(x2, y2, x1, y1, u, AK_TRAIT, debut=L - b, groupe=grp, quoi=f"nom d'étage ({quoi})", id=critere, mots=critere)
                lo, hi = L - hi, L - lo
            trous.append((lo - TROU, hi + TROU))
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
        for (a1, b1, a2, b2) in pieces_segment(x1, y1, x2, y2, trous):
            m.emit(f'<line x1="{a1:.2f}" y1="{b1:.2f}" x2="{a2:.2f}" y2="{b2:.2f}" class="ink-s"/>',
                   {"t": "trait", "forme": "seg", "x1": a1, "y1": b1, "x2": a2, "y2": b2, "ep": EP_S, "quoi": quoi, "id": critere, "groupe": grp})
        if it_txt is not None:
            m.emit(svg_txt, it_txt)

    # -------------------------------------------------------------- peinture : les couches (RS-02, RS-02 bis, RL-04)
    def peindre(self):
        m = self.m
        ox, oy = self.ox, self.oy
        for k in reversed(range(len(self.anneaux))):         # du plus extérieur (le plus bas) au plus intérieur (le plus haut)
            a = self.anneaux[k]
            c = a.get("cercle")
            if c is not None:
                self.peindre_anneau(c, a, k)
                for info in c.liens_internes:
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

    def emettre_formes(self, c, cx, cy, r):
        if not c.val.spec:
            return
        items = [{"t": "trait", "forme": "seg", "x1": cx + x1, "y1": cy + y1, "x2": cx + x2, "y2": cy + y2, "ep": EP_S, "quoi": "forme", "id": c.id,
                  "cercle": (cx, cy, r)}
                 for (x1, y1), (x2, y2) in TR.strokes(r, c.val.spec)]
        self.m.emit(f'<g transform="translate({cx:.2f},{cy:.2f})">{TR.value(r, c.val.spec)}</g>', *items)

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

    def peindre_anneau(self, c, a, k):
        m, ox, oy = self.m, self.ox, self.oy
        rin, rout = a["rin"], a["rout"]
        rp = rin if c.etiquette else rout          # l'étiquette : son papier s'arrête au trait ; une pièce sous chaque copie du texte
        quoi = "satellite complexe" if getattr(self, "en_satellite", False) and k == len(self.anneaux) - 1 else "anneau"
        m.emit(f'<circle cx="{ox:.2f}" cy="{oy:.2f}" r="{rp:.2f}" class="paper-f"/>',
               {"t": "papier", "forme": "disque", "cx": ox, "cy": oy, "r": rp, "quoi": quoi, "id": self.id if quoi != "anneau" else c.id})
        debut = len(m.geo)
        self.emettre_formes(c, ox, oy, rin)
        c.peindre_angles(ox, oy, rin, self.disques_satellites(c))
        suivant = self.anneaux[k + 1] if k + 1 < len(self.anneaux) else None
        self.annotation(c, ox, oy, rin, rout, m.geo[debut:], suivant=suivant)
        m.etendre(ox, oy, max(rout, a.get("rext_texte", rout)))

    def peindre_cercle_seul(self, x):
        m = self.m
        rin, rout = x.r_formes, x.r_formes + x.r_bande
        rp = rin if x.etiquette else max(rout, rin)
        m.emit(f'<circle cx="{x.cx:.2f}" cy="{x.cy:.2f}" r="{rp:.2f}" class="paper-f"/>',
               {"t": "papier", "forme": "disque", "cx": x.cx, "cy": x.cy, "r": rp, "quoi": "cercle d'orbite", "id": x.id})
        debut = len(m.geo)
        self.emettre_formes(x, x.cx, x.cy, rin)
        x.peindre_angles(x.cx, x.cy, rin, self.disques_satellites(x))
        self.annotation(x, x.cx, x.cy, rin, rout, m.geo[debut:])
        m.etendre(x.cx, x.cy, max(rout, rin + x.epaisseur_texte()) + 2)

    def annotation(self, c, cx, cy, rin, rout, propres, suivant=None):
        """Le cercle annoté (RT-02), l'étiquette sur un trait qui s'interrompt (RT-03, RT-03 bis, RG-14), le cercle vide
        (RT-04, RG-17 à RG-20) ; RG-12, RG-13 : aux points cardinaux libres, jamais sur un satellite, un trait ou un lien."""
        m = self.m
        ak = c.ak
        u = unites(c.mots)
        mots = " · ".join(c.mots)
        if c.vide:
            self.annotation_vide(c, cx, cy, rin, u, ak, suivant)
            return
        rb = rin + c.decalage()
        grp = f"annotation:{c.id}"
        # les obstacles : ses satellites et symboles, les traits d'orbite et les liens, et pour une étiquette, ce qui est
        # peint dans le cercle (formes, arcs) puisque son texte déborde des deux côtés du trait
        dur = self.disques_satellites(c)
        obst = [(x, y, r + 0.5) for x, y, r in dur] + m.obstacles_structures()
        if c.etiquette:
            for it in propres:                       # + 1,5 : la pièce de papier sous l'étiquette ne doit pas mordre sur ses formes
                obst += [(x, y, r + 1.5) for x, y, r in it.setdefault("_pts", obstacle_points(it, 1.2))]
        places, raison = self.places_annotation(c, cx, cy, rb, u, ak, obst)
        textes = []
        trous = []
        for ce in places:
            svg, it = ecrire_cercle(cx, cy, rb, ce, u, ak, groupe=grp, quoi="annotation", id=c.id, mots=mots, annotation=True)
            if raison:
                it["raison"] = raison
                if "RG-12" in raison or "conflit" in raison:
                    it["expl"] = {"diagonale": raison}
                if raison.startswith("conflit RT-03 bis"):
                    it["expl"] = {"diagonale": raison, "traverse": raison, "sortie": raison}
            textes.append((svg, it))
            z = it["hull"]
            d = math.degrees(TROU / max(rin, 1))
            trous.append((z["a0"] - d, z["a1"] + d))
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
                d = math.degrees(1.5 / max(z["r0"], 1))
                z.update(r0=max(0.0, z["r0"] - 1.5), r1=z["r1"] + 1.5, a0=z["a0"] - d, a1=z["a1"] + d)
                pts = [G.pt_math(cx, cy, z["r1"], z["a0"] + (z["a1"] - z["a0"]) * j / 16) for j in range(17)] + \
                      [G.pt_math(cx, cy, z["r0"], z["a1"] - (z["a1"] - z["a0"]) * j / 16) for j in range(17)]
                piece = {"t": "papier", "forme": "poly", "pts": pts, "quoi": "pièce sous une étiquette", "id": c.id, "groupe": grp, "sous_texte": True}
                if it.get("raison", "").startswith("conflit RT-03 bis"):
                    piece["expl"] = {"masque": it["raison"]}
                m.emit('<polygon points="%s" class="paper-f"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts), piece)
            m.emit(svg, it)

    def places_annotation(self, c, cx, cy, rb, u, ak, obst):
        """Les copies de l'annotation : aux points cardinaux libres (RG-12, RG-13). Un point cardinal pris par un trait ou un
        lien (qui ne prend pas la place, RG-12) : le texte se décale à côté. Les diagonales seulement si les quatre points
        cardinaux portent réellement un satellite, et le moteur le dit (RG-12)."""
        m = self.m
        angs_sat = list(c.angles_sat)
        choisis = []

        def libre(ce):
            z = secteur_texte(cx, cy, rb, ce, u, ak)
            if z["a1"] - z["a0"] > 330:
                return False
            for z2 in choisis:
                if ecart((z["a0"] + z["a1"]) / 2, (z2["a0"] + z2["a1"]) / 2) < (z["a1"] - z["a0"] + z2["a1"] - z2["a0"]) / 2 + 3:
                    return False
            return not zone_touche(z, obst, 0.5)
        places = []
        for ce in CARDINAUX:
            if libre(ce):
                places.append(ce)
                choisis.append(secteur_texte(cx, cy, rb, ce, u, ak))
        if places and c.etiquette:
            for ce in CARDINAUX:
                if ce in places or any(ecart(ce, a) < 1 for a in angs_sat):
                    continue
                for delta in range(2, 21, 2):
                    trouve = next((ce + s_ * delta for s_ in (1, -1) if libre(ce + s_ * delta)), None)
                    if trouve is not None:
                        places.append(trouve % 360)
                        choisis.append(secteur_texte(cx, cy, rb, trouve, u, ak))
                        break
        if places:
            return places, None
        pris_sat = [ce for ce in CARDINAUX if any(ecart(ce, a) < 1 for a in angs_sat)]
        if len(pris_sat) == 4:
            for ce in DIAGONALES:
                if libre(ce):
                    return [ce], "RG-12 : les quatre points cardinaux portent un satellite"
        ordre = [ce for ce in CARDINAUX if ce not in pris_sat] + pris_sat
        for delta in range(2, 21, 2):
            for ce in ordre:
                for s in (1, -1):
                    if libre(ce + s * delta):
                        return [(ce + s * delta) % 360], f"décalée de {delta}° : un trait, un lien ou un satellite prend le point cardinal (RT-03 bis, RG-13)"
        if len(pris_sat) == 4:
            for delta in range(2, 21, 2):
                for ce in DIAGONALES:
                    for s in (1, -1):
                        if libre(ce + s * delta):
                            return [(ce + s * delta) % 360], f"RG-12 : les quatre points cardinaux portent un satellite (diagonale décalée de {delta}°)"
        if c.etiquette:
            # une étiquette dont les formes inscrites tiennent les abords des quatre points cardinaux (sommets) : aucune taille
            # n'y fait ; RG-15 veut qu'on déplace l'annotation, RG-12 qu'elle reste droite : on la pose à la place libre la
            # plus proche d'un point cardinal, et on le dit
            for delta in range(22, 181, 2):
                for ce in CARDINAUX:
                    for s in (1, -1):
                        if libre(ce + s * delta):
                            raison = (f"conflit RG-12 / RT-03 bis, RG-15 : les sommets des formes inscrites tiennent les abords des quatre "
                                      f"points cardinaux ; l'étiquette va à la place libre la plus proche (décalée de {delta}°)")
                            m.dire("RG-12, RG-15", f"« {c.id} » : {raison}")
                            return [(ce + s * delta) % 360], raison
            # aucune place, même loin des points cardinaux : la place la moins coupée, près d'un point cardinal, et le conflit dit
            disques = [(x, y, rad) for x, y, rad in obst if rad > 3]          # satellites, symboles : jamais dessous
            traits = [(x, y, rad) for x, y, rad in obst if rad <= 3]

            def coupe(ce):
                z = secteur_texte(cx, cy, rb, ce, u, ak)
                if any(G.dist_zone(z, x, y) < rad + 0.5 for x, y, rad in disques):
                    return 10 ** 6
                return sum(1 for x, y, rad in traits if G.dist_zone(z, x, y) < rad + 0.5)
            axes = DIAGONALES if len(pris_sat) == 4 else CARDINAUX
            meilleur = min(range(0, 360, 2), key=lambda a: (coupe(a), min(ecart(a, ce) for ce in axes)))
            besoin = getattr(c, "_rayon_necessaire", None)
            raison = ("conflit RT-03 bis / RS-06 et RG-01 : les sommets des formes inscrites ne laissent aucune place à l'étiquette "
                      "sans qu'un trait la touche ; il faudrait un cercle de rayon " + (f"{besoin:.0f}" if besoin else "plus de 1 500")
                      + f" au lieu de {rb - c.decalage():.0f} ; l'étiquette est posée où elle est le moins coupée")
            m.dire("RT-03 bis, RS-06", f"« {c.id} » : {raison}")
            return [meilleur % 360], raison
        m.demandes.add(c.id)
        m.dire("RG-12, RG-13", f"« {c.id} » : l'annotation « {' · '.join(c.mots)} » ne trouve aucune place libre : posée au nord")
        return [90], None

    @staticmethod
    def centres_vide(c, cx, cy, rin, spec_suivant, rin_suivant):
        """Les centres des copies du mot d'un cercle vide (RG-17), entre les côtés de la forme suivante qui le croisent
        (RG-18 à RG-20), jamais le long d'un côté, parallèles à lui."""
        u = unites(c.mots)
        ak = c.ak
        rb = rin + c.decalage()
        r0, r1 = rb - H_BAS * ak, rb - H_HAUT * ak
        hauteur = r1 - r0
        segs = [((cx + x1, cy + y1), (cx + x2, cy + y2)) for (x1, y1), (x2, y2) in TR.strokes(rin_suivant, spec_suivant)] if spec_suivant else []
        bloque = [False] * 720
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
                    if le_long and not dedans:
                        demi += math.degrees(adv(ak) / max(rho, 1))
                    for b in range(int((a - demi) * 2), int((a + demi) * 2) + 1):
                        bloque[b % 720] = True
        libres = []
        if not any(bloque):
            libres = [(0.0, 360.0)]
        else:
            deb = next(i for i in range(720) if bloque[i])
            cur = None
            for k in range(1, 721):
                j = (deb + k) % 720
                if not bloque[j] and cur is None:
                    cur = j
                if (bloque[j] or k == 720) and cur is not None:
                    fin = j if bloque[j] else deb
                    a0, a1 = cur / 2, fin / 2
                    if a1 <= a0:
                        a1 += 360
                    libres.append((a0, a1))
                    cur = None
        z = secteur_texte(cx, cy, rb, 90, u, ak)
        w = z["a1"] - z["a0"]
        pas = w + math.degrees(adv(ak) * 1.5 / rb)
        centres = []
        for a0, a1 in libres:
            place = a1 - a0
            if place >= 359.9:
                n = max(1, int(360 // pas))
                centres += [90 + j * 360 / n for j in range(n)]
                continue
            k = int((place - 2) // pas)
            for i in range(k):
                centres.append(a0 + 1 + pas / 2 + i * pas + (place - 2 - k * pas) / 2)
        return centres, rb

    def annotation_vide(self, c, cx, cy, rin, u, ak, suivant):
        """RT-04 : l'annotation seule, sans trait ; RG-17 : son mot répété jusqu'à remplir le tour ; RG-18 à RG-20 : la forme
        de l'anneau suivant peut croiser le cercle vide, entre ses mots ; ses mots ne tombent jamais le long d'un côté de forme,
        parallèles à lui (on les prendrait pour un trait annoté)."""
        m = self.m
        sc = suivant["cercle"] if (suivant is not None and suivant.get("cercle") is not None) else None
        centres, rb = self.centres_vide(c, cx, cy, rin, sc.val.spec if sc else None, suivant["rin"] if sc else None)
        obst = m.obstacles_structures()
        for x, y, r in self.disques_satellites(c):
            obst.append((x, y, r + 0.5))
        grp = f"vide:{c.id}"
        poses = 0
        for ce in centres:
            z = secteur_texte(cx, cy, rb, ce, u, ak)
            if zone_touche(z, obst, 0.5):
                continue
            svg, it = ecrire_cercle(cx, cy, rb, ce, u, ak, groupe=grp, quoi="cercle vide", id=c.id, mots=" · ".join(c.mots), vide=True)
            m.emit(svg, it)
            poses += 1
        if not poses:
            m.demandes.add(c.id)
            m.dire("RG-17, RG-18", f"« {c.id} » : les mots du cercle vide ne trouvent aucune place entre les côtés de la forme suivante")

    def peindre_satellites(self, c):
        m = self.m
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
        m.emit(f'<circle cx="{s.cx:.2f}" cy="{s.cy:.2f}" r="{papier:.2f}" class="paper-f"/>',
               {"t": "papier", "forme": "disque", "cx": s.cx, "cy": s.cy, "r": papier, "quoi": "satellite", "id": s.id})
        debut = len(m.geo)
        if s.val.spec:
            self.emettre_formes(s, s.cx, s.cy, r_in - 2.5)
        s.peindre_angles(s.cx, s.cy, r_in - 2.5, self.disques_satellites(s))
        self.annotation(s, s.cx, s.cy, r_in, r_out, m.geo[debut:])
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
        for info in s.liens_internes:
            m.peindre_lien(info)
        self.peindre_satellites(s)


# ======================================================================== la place des satellites (S-14, S-15, S-16, SY-24, RG-06, RG-07)
TABLE_S15 = {(1, 1): ([90], [270]), (4, 1): ([90], [135, 225, 315, 45]), (4, 2): ([90, 270], [135, 225, 315, 45]),
             (5, 1): ([90], [135, 225, 315, 45]), (2, 1): ([90], [225, 315]), (1, 2): ([225, 315], [90])}


def angles_satellites(c, rayons, couvert, m=None):
    """Les angles des satellites (dans l'ordre de c.satellites) puis des symboles (dans l'ordre de c.symboles).
    - deux satellites liés entre eux se font face de part et d'autre de l'axe vertical, à l'ouest et à l'est (RG-07, RG-04) ;
      les autres prennent le nord et le sud (un symbole au nord : proposition de Claude pour « vent », à confirmer) ;
    - un satellite bien plus gros que les autres (un satellite complexe) prend le nord ou le sud, et les autres se répartissent
      également de part et d'autre (RG-07) ;
    - avec des symboles, la table de la charte (S-15, SY-24) ;
    - sinon : un seul au nord ou au sud, du côté où il cache le moins de tracé (le nord à égalité, RG-06) ; une paire en
      nord-sud ou est-ouest selon ce qu'elle cache (deux Durées : nord et sud, S-16) ; trois et plus répartis depuis le nord."""
    autres = list(c.satellites)
    syms = list(c.symboles)
    n_a, n_s = len(autres), len(syms)
    n = n_a + n_s
    if n == 0:
        return []
    cv = couvert if couvert is not None else (lambda a, r: 0)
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
    # un satellite bien plus gros que les autres
    if n >= 2 and n_a >= 1:
        k_gros = max(range(n), key=lambda i: rs[i])
        autres_r = [rs[i] for i in range(n) if i != k_gros]
        if rs[k_gros] >= 1.6 * max(autres_r):
            base = 90 if cv(90, rs[k_gros]) <= cv(270, rs[k_gros]) else 270
            ang = [None] * n
            ang[k_gros] = base
            reste = [i for i in range(n) if i != k_gros]
            for j, i in enumerate(reste):
                ang[i] = (base + (j + 1) * 360 / n) % 360
            return ang
    if n == 1:
        return [90] if cv(90, rs[0]) <= cv(270, rs[0]) else [270]
    if n == 2:
        durees = n_a == 2 and all(isinstance(s, Cercle) and s.critere == "durée" for s in autres)
        if durees:
            return [90, 270]                                   # S-16 : deux Durées au nord et au sud
        cv_ns = cv(90, rs[0]) + cv(270, rs[1])
        cv_eo = cv(180, rs[0]) + cv(0, rs[1])
        return [90, 270] if cv_ns <= cv_eo else [180, 0]
    return [(90 + j * 360 / n) % 360 for j in range(n)]


def dessiner(g, tours=8):
    """(svg, constats, contrôle du dessin) d'un glyphe (dict). Un cercle dont l'annotation ne trouve pas sa place (un trait,
    un lien ou un satellite la prend) grandit, et on refait le dessin (RG-12 : « si le texte est long, on agrandit »)."""
    extra = {}
    for _ in range(tours):
        m = Moteur(g, extra)
        svg = m.dessiner()
        if not m.demandes:
            break
        for cid in m.demandes:
            extra[cid] = extra.get(cid, 0.0) + 10.0
    else:
        m.dire("RG-12", "le dessin a atteint le nombre de tours permis sans que toutes les annotations trouvent leur place")
    m.controle = CD.controler(m.geo)
    m.extra_final = extra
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
    print("→", sortie)
