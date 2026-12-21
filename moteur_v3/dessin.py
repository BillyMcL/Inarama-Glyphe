# -*- coding: utf-8 -*-
"""Le nouveau moteur de dessin : un glyphe au format « glyphe-essai-2 », en ÉCRITURE DÉCLARÉE (RT-09).

    python -B moteur_v3/dessin.py donnees_v3/exemples/blessure.json [sortie.svg]

Même technique de sortie que l'ancien moteur : un SVG en chaîne, ici avec ses styles, pour s'ouvrir sans outil.
Le moteur ne triche pas : quand une place ne se trouve pas (chevauchement, annotation illisible), il le dit dans ses constats.
Les tracés de base viennent de l'ancien moteur (traces.py) ; le reste est nouveau. Chaque règle tenue est citée en commentaire ;
l'état de chacune est dans Claude outputs/00_en_cours/refonte_moteur/regles_moteur.md.
"""
import json
import math
import os
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables as T                       # noqa: E402
import traces as TR                      # noqa: E402
import alde_v3 as AL                     # noqa: E402
from glyphe import nom_critere, est_complexe, est_medaillon, est_petite_pile, liste, exception_valide   # noqa: E402

ALW = 34                 # chasse d'une syllabe d'Alde (gen_glyphs.ALW)
AK_ANNEAU = 0.2          # taille de l'Alde dans un encart d'anneau (gen_glyphs.AK)
AK_SAT = 0.13            # dans l'encart d'un satellite (gen_glyphs.SAK)
AK_ANGLE = 0.085         # sur un arc d'angle (nouveau)
AK_TRAIT = 0.13          # sur un trait d'orbite ou un lien (nouveau)
GAP_SOUS = 16            # couronne d'une pile secondaire (médaillon, petite pile, satellite complexe) : taille de référence
R0_MEDAILLON = 20        # Noyau réduit d'un médaillon (RS-09)
LARGEUR_LIEN = 14        # bande double d'un lien (RL-01)
CARDINAUX = (90, 270, 0, 180)   # nord, sud, est, ouest (RG-12)

ORDRE = {c: i for i, c in enumerate(T.CRITERES)}      # l'ordre canonique de la charte G-13 (RS-01)


def adv(ak):
    return ALW * ak * 1.18


def norm_ang(a):
    return a % 360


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
    c, v, l = s
    return AL.dessin_syllabe(c, v, l)


def texte_cercle(cx, cy, rb, centre, u, ak):
    """Annotation le long d'un cercle, centrée sur l'angle « centre » (90 = nord), le haut des lettres vers l'extérieur
    (comme gen_glyphs.label_alde) ; rb est le rayon de la ligne de base."""
    pas = math.degrees(adv(ak) / rb)
    out = []
    for i, s in enumerate(u):
        if s is None:
            continue
        phi = -centre - (len(u) - 1) / 2 * pas + i * pas
        x, y = cx + rb * math.cos(math.radians(phi)), cy + rb * math.sin(math.radians(phi))
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({phi + 90:.2f}) scale({ak}) translate({-ALW / 2 + 4},0) skewX(-14)" class="alde">{_syll(s)}</g>')
    return "".join(out)


def texte_ligne(x1, y1, x2, y2, u, ak, a_cheval=True, debut=None):
    """Annotation le long d'un segment, écrite de (x1, y1) vers (x2, y2) (RL-03). Centrée, ou à partir de « debut » (0..1)."""
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    alpha = math.degrees(math.atan2(uy, ux))
    w = largeur(u, ak)
    s0 = (L - w) / 2 if debut is None else debut
    dy = 23 if a_cheval else 0
    out = []
    for i, s in enumerate(u):
        if s is None:
            continue
        d = s0 + (i + 0.5) * adv(ak)
        x, y = x1 + ux * d, y1 + uy * d
        out.append(f'<g transform="translate({x:.2f},{y:.2f}) rotate({alpha:.2f}) scale({ak}) translate({-ALW / 2 + 4},{dy}) skewX(-14)" class="alde">{_syll(s)}</g>')
    return "".join(out)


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
        bas, haut = Valeur_formes(v.get("plancher")), Valeur_formes(v.get("plafond"))
        formes = bas + haut
        arcs += [(i, "plancher") for i in range(len(bas))] + [(len(bas) + i, "plafond") for i in range(len(haut))]   # RA-19
    elif s == "attente":
        if isinstance(v.get("ancienne"), dict):
            return lire_valeur(v["ancienne"], pol, angles)._replace_sorte("attente")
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
    val = Valeur(formes, TR.spec_de(formes, pol), s or "", complets, arcs, dessinable, note)
    val.exception = exception
    return val


def Valeur_formes(b):
    if not isinstance(b, dict):
        return []
    if b.get("sorte") == "degre":
        return [b.get("forme")]
    if b.get("sorte") == "nombre":
        return list(b.get("formes") or [])
    return []


def _replace_sorte(self, s):
    self.sorte = s
    return self


Valeur._replace_sorte = _replace_sorte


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
    def __init__(self, g):
        self.g = g
        self.constats = []            # (règle, message)
        self.ancres = {}              # id → dict(x, y, r, genre, pile, niveau, porteur)
        self.disques = []             # pour les chevauchements
        self.couches = []             # morceaux de SVG, dans l'ordre de peinture
        self.boite = [0, 0, 0, 0]

    def dire(self, regle, message):
        if (regle, message) not in self.constats:
            self.constats.append((regle, message))

    def etendre(self, x, y, r=0):
        b = self.boite
        b[0], b[1], b[2], b[3] = min(b[0], x - r), min(b[1], y - r), max(b[2], x + r), max(b[3], y + r)

    # -------------------------------------------------------------- point d'entrée
    def dessiner(self):
        g = self.g
        v = T.verbe((g.get("noyau") or {}).get("verbe", ""))
        pile = Pile(self, g.get("etages"), v, TR.R0, "glyphe", principal=True, sous_glyphes=liste(g.get("sous_glyphes")))
        self.cercles = {}
        pile.recenser(self.cercles)
        for l in liste(g.get("liens")):
            if isinstance(l, dict) and l.get("egaux") is True:
                a, b = self.cercles.get(l.get("de")), self.cercles.get(l.get("vers"))
                if a is not None and b is not None and a.porteur is not None and a.porteur is b.porteur:
                    w = 2 * largeur(unites([l.get("mot", "")]), AK_TRAIT) + 10
                    a.porteur.liens_egaux = getattr(a.porteur, "liens_egaux", []) + [(a.id, b.id, w)]
        pile.mesurer()
        pile.placer(0.0, 0.0)
        self.liens(liste(g.get("liens")))
        for sg in liste(g.get("sous_glyphes")):
            if isinstance(sg, dict) and isinstance(sg.get("lien"), dict):
                self.lien_sous_glyphe(sg, pile)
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
    def liens(self, liens, sg=None):
        """Les liens se peignent avec l'étage de leur bout le plus intérieur (RL-04, Q7) : on les range dans la pile."""
        for l in liens:
            if not isinstance(l, dict):
                continue
            a, b = self.ancres.get(l.get("de")), self.ancres.get(l.get("vers"))
            if not a or not b:
                self.dire("RL-04", f"lien {l.get('de')} → {l.get('vers')} : un bout n'est pas dessiné, le lien ne l'est pas non plus")
                continue
            mot = l.get("mot", "")
            egaux = l.get("egaux") is True
            if a.get("porteur") is not None and a.get("porteur") == b.get("porteur"):
                cible = a["porteur_obj"]                  # deux satellites d'un même cercle : par-dessus le cercle (RL-05)
                cible.apres_satellites.append(lambda a=a, b=b, mot=mot, egaux=egaux: self.bande(a, b, mot, egaux))
                continue
            pile = a["pile"] if a["niveau"] <= b["niveau"] else b["pile"]
            niv = min(a["niveau"], b["niveau"])
            if a["pile"] is not b["pile"]:
                pile, niv = (a["pile"], a["niveau"]) if a["pile"].profondeur <= b["pile"].profondeur else (b["pile"], b["niveau"])
            pile.au_niveau(niv, lambda a=a, b=b, mot=mot, egaux=egaux: self.bande(a, b, mot, egaux))
            self.mots_ecrits = self.mots_ecrits + [mot]
            for bout, autre in ((a, b), (b, a)):
                if bout.get("genre") in ("anneau", "ancrage"):
                    ang = angle_de(autre["x"] - bout["cx"], autre["y"] - bout["cy"])
                    for k2, an in enumerate(bout["pile"].anneaux):
                        if k2 > bout["niveau"] and an.get("cercle") is not None:
                            an["cercle"].traits.append(ang)
            if (l.get("mot") in ("choix", "hasard")) and b.get("genre") == "ancrage":
                a.get("orbite_obj") and setattr(a["orbite_obj"], "sans_trait", True)   # RS-04 : le lien remplace le trait simple

    def lien_sous_glyphe(self, sg, pile):
        """RS-12, RL-06 : le sous-glyphe se rattache par une bande double qui part de l'Impact qui le tient en réserve."""
        a, b = self.ancres.get(sg["lien"].get("de")), self.ancres.get(sg.get("id"))
        if not a or not b:
            self.dire("RS-12", f"sous-glyphe « {sg.get('id')} » : son lien n'a pas de point de départ dessiné")
            return
        mot = sg["lien"].get("mot", "")
        self.mots_ecrits = self.mots_ecrits + [mot]
        a["pile"].au_niveau(a["niveau"], lambda a=a, b=b, mot=mot: self.bande(a, b, mot, False))
        ang = angle_de(b["x"] - a["cx"], b["y"] - a["cy"])
        for k2, an in enumerate(a["pile"].anneaux):
            if k2 > a["niveau"] and an.get("cercle") is not None:
                an["cercle"].traits.append(ang)

    def bord(self, a, vers):
        """Le point où un lien touche l'objet a, en direction du point vers."""
        x, y = a["x"], a["y"]
        if a.get("genre") in ("anneau", "ancrage"):
            ang = angle_de(vers[0] - a["cx"], vers[1] - a["cy"])
            px, py = TR.pt(a["rout"], ang)
            return a["cx"] + px, a["cy"] + py
        d = math.hypot(vers[0] - x, vers[1] - y) or 1
        return x + (vers[0] - x) / d * a["r"], y + (vers[1] - y) / d * a["r"]

    def bande(self, a, b, mot, egaux):
        """Un lien : une bande double fermée, son mot écrit de celui qui porte vers celui qui reçoit (RL-01 à RL-03, RL-07)."""
        ca = (a["x"], a["y"]) if a.get("genre") not in ("anneau", "ancrage") else (b["x"], b["y"])
        p = self.bord(a, (b["x"], b["y"]))
        q = self.bord(b, (a["x"], a["y"]) if a.get("genre") not in ("anneau", "ancrage") else p)
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        nx, ny = -(q[1] - p[1]) / L * LARGEUR_LIEN / 2, (q[0] - p[0]) / L * LARGEUR_LIEN / 2
        pts = [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]
        out = '<polygon points="%s" class="paper-f ink-s"/>' % " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        u = unites([mot])
        ak = AK_TRAIT
        if (2 * largeur(u, ak) + 6 if egaux else largeur(u, ak) + 4) > L:
            self.dire("RL-01", f"lien « {mot} » : la bande est trop courte pour son mot ({L:.0f} unités)")
        if egaux:      # le mot deux fois, de chaque bout vers le milieu (RL-07)
            out += texte_ligne(p[0], p[1], q[0], q[1], u, ak, debut=2)
            out += texte_ligne(q[0], q[1], p[0], p[1], u, ak, debut=2)
        else:
            out += texte_ligne(p[0], p[1], q[0], q[1], u, ak)
        self.etendre(p[0], p[1], LARGEUR_LIEN); self.etendre(q[0], q[1], LARGEUR_LIEN)
        return out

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

    mots_ecrits = []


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
        Moteur.mots_ecrits = Moteur.mots_ecrits + mots[1:]
        self.mots = mots
        self.etiquette = len(mots) == 1             # RT-03, RP-08 : le seul nom du critère → étiquette sur un trait simple
        self.vide = self.val.sorte == "vide"        # RT-04 : l'annotation seule, sans trait
        self.symboles = []                          # (nom, quoi) : un satellite par symbole primaire (charte SY-07)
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
                self.satellites.append(Pile(m, s.get("anneaux"), pile.verbe, None, f"satellite « {s.get('id')} »",
                                            id_=s.get("id"), complexe=True, parent=pile))
            else:
                crit = nom_critere(s.get("critere")) or "?"
                self.satellites.append(Cercle(m, s, crit, pol, pile, "satellite", porteur=self))
        self.apres_satellites = []
        self.angles_sat = []                        # angles des satellites et symboles posés
        self.rayons_sat = []
        self.traits = []                            # angles où un trait de structure ou un lien croise cet anneau
        self.bras_suivant = []                      # RG-19 : les bras d'un trait ou d'une croix de l'anneau suivant
        self.sans_trait = False

    # ---- tailles
    def nformes(self):
        return len(self.val.formes)

    def rayon_formes(self):
        """rayon de référence des formes d'un cercle seul (orbite) : comme un gros satellite (RG-01)"""
        n = self.nformes()
        return 16 + 6 * max(0, n - 1) + (8 if TR.dense(self.val.spec) else 0)

    def rayon_satellite(self):
        return TR.sat_radius(self.val.spec, {"crit": True})

    # ---- les annotations de valeur (section 6) sur un cercle de centre (cx, cy), formes au rayon r
    def angles_svg(self, cx, cy, r, interdits=()):
        """Arcs dans chaque angle d'une forme (RA-01 à RA-04) et satellites d'angle complet (RA-06 à RA-08)."""
        out = []
        ak = AK_ANGLE
        # RA-18 : avec une exception, la paire d'angle complet passe à l'est et à l'ouest, et l'exception garde l'axe nord-sud
        exception = getattr(self.val, "exception", False) and bool(self.val.complets)
        paires = self.places_complets(len(self.val.complets), interdits, est_ouest=exception) if self.val.complets else []
        interdits_arcs = tuple(interdits) + (tuple(e for p in paires for e in p) if exception else ())
        # arcs de forme
        for i, mot in self.val.arcs:
            if i >= len(self.val.spec):
                continue
            u = unites([mot])
            w = largeur(u, ak)
            for ang, ouverture, genre in sommets(self.val.spec[i], r):
                if any(ecart(ang, a) < 12 for a in interdits_arcs):
                    continue                                   # RG-16 : l'arc d'un angle pris par un satellite n'est pas tracé
                vx, vy = TR.pt(r, ang)
                vx, vy = cx + vx, cy + vy
                interieur = ang + 180
                if genre == "poly":
                    secteurs = [(interieur - ouverture / 2 * 0.86, interieur + ouverture / 2 * 0.86)]
                else:                                          # trait, croix : deux angles par bout, entre le trait et le cercle (RA-03, RA-04)
                    secteurs = [(interieur + 4, interieur + 80), (interieur - 80, interieur - 4)]
                for a1, a2 in secteurs:
                    ouv = math.radians(abs(a2 - a1))
                    rho = max(7.0, w / ouv * 1.1)
                    if rho > 0.45 * r:
                        self.m.dire("RA-05", f"« {self.id} » : l'arc « {mot} » est à l'étroit (le cercle devrait grandir)")
                    out.append(self._arc(vx, vy, rho, a1, a2))
                    out.append(texte_cercle(vx, vy, rho + 0.6, (a1 + a2) / 2, u, ak))
        # satellites d'angle complet : une paire d'emplacements opposés chacun (RA-08, RG-11)
        if self.val.complets:
            for mot, (e1, e2) in zip(self.val.complets, paires):
                u = unites([mot])
                w = largeur(u, ak)
                rho = max(8.0, w / math.radians(150) * 1.15)
                for e in (e1, e2):
                    px, py = TR.pt(r, e)
                    px, py = cx + px, cy + py
                    out.append(self._arc(px, py, rho, e + 180 - 80, e + 180 + 80, plein=True))
                    out.append(texte_cercle(px, py, rho + 0.6, e + 180, u, ak))
        return "".join(out)

    def places_complets(self, n, interdits, est_ouest=False):
        """Les satellites gardent leur place ; un angle complet prend la paire cardinale libre, sinon les diagonales,
        sinon il partage un emplacement et grandit (RG-11, RA-09)."""
        axes = [(90, 270), (0, 180), (135, 315), (45, 225)]
        if n == 3:
            axes = [(90 + 60 * k, 270 + 60 * k) for k in range(3)]
        if est_ouest:
            axes = [ax for ax in axes if ax != (90, 270)] + [(90, 270)]
        libres = [ax for ax in axes if not any(ecart(e, a) < 20 for e in ax for a in interdits)]
        pris = [ax for ax in axes if ax not in libres]
        if len(libres) < n:
            self.m.dire("RG-11, RA-09", f"« {self.id} » : pas assez de paires libres pour les angles complets : un emplacement est partagé")
        return (libres + pris)[:n]

    @staticmethod
    def _arc(cx, cy, rho, a1, a2, plein=False):
        x1, y1 = TR.pt(rho, a1)
        x2, y2 = TR.pt(rho, a2)
        grand = 1 if abs(a2 - a1) > 180 else 0
        d = f"M{cx + x1:.2f},{cy + y1:.2f} A{rho:.2f},{rho:.2f} 0 {grand} 0 {cx + x2:.2f},{cy + y2:.2f}"
        return f'<path d="{d}" class="ink-t"/>'


# ======================================================================== une pile (le glyphe, un médaillon, une petite pile, un satellite complexe, un sous-glyphe)
class Pile:
    def __init__(self, m, etages, verbe, r0, chemin, id_=None, principal=False, complexe=False, parent=None, sous_glyphes=()):
        self.m, self.verbe, self.r0, self.chemin, self.id = m, verbe, r0, chemin, id_
        self.principal, self.complexe, self.parent = principal, complexe, parent
        self.profondeur = 0 if parent is None else parent.profondeur + 1
        self.ascendants = () if parent is None else tuple(parent.ascendants) + ((parent.id,) if parent.id is not None else ())
        self.pol = "down" if (verbe and verbe[1]) else "up"
        self.anneaux = []          # dicts : cercle (Cercle) ou niveau (orbite sans ancrage)
        self.orbites = []          # dicts : etage, cercles (Cercle ou Pile), niveau, charge, ancrage
        self.niveaux = {}          # indice d'anneau → [fonctions qui rendent du SVG] (traits, liens)
        self.sous_glyphes = []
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
            if c is None:                         # le niveau d'une orbite sans ancrage : aucun trait d'anneau (RS-04)
                a["rin"] = a["rout"] = prec + 8
                prec = a["rout"]
                continue
            for s in c.satellites:
                if isinstance(s, Pile):
                    s.mesurer()
            bande = 0 if (c.etiquette or c.vide) else TR.BAND
            smax = max([self.rayon_sat(s) for s in c.satellites] + [10 if c.symboles else 0] + [0])
            if k > 0 and self.anneaux[k - 1].get("cercle") is not None:
                pc = self.anneaux[k - 1]["cercle"]
                ps = max([self.rayon_sat(s) for s in pc.satellites] + [10 if pc.symboles else 0] + [0])
                pmid = (self.anneaux[k - 1]["rin"] + self.anneaux[k - 1]["rout"]) / 2
                prec_sat = pmid + ps + 3
            else:
                prec_sat = 0
            if k == 0 and self.r0 is None:
                rin = max(12.0, 6.0 * len(c.val.formes) + 8)   # RS-07 : pas de disque au centre, le premier anneau est le centre
            else:
                rin = prec + gap
                rin = max(rin, prec + smax - bande / 2 + 3)        # un satellite ne passe pas sous l'anneau intérieur (RS-02 bis)
                rin = max(rin, prec_sat)                           # ni sur l'encart de l'anneau suivant (RG-03)
            # RG-18, RG-20 : un cercle vide tient dans le creux des formes de l'anneau suivant
            if k > 0 and self.anneaux[k - 1].get("cercle") is not None and self.anneaux[k - 1]["cercle"].vide:
                vide = self.anneaux[k - 1]["cercle"]
                rv = self.anneaux[k - 1]["rtexte"] + 0.8 + 14 * AK_ANNEAU + 60 * AK_ANNEAU + 2
                for kind, arg, rot in c.val.spec:
                    if kind == "poly":
                        rin = max(rin, rv / math.cos(math.pi / arg))
                    elif kind == "line":
                        vide.bras_suivant += [rot, rot + 180]
                    elif kind == "cross":
                        vide.bras_suivant += [rot + 90 * j for j in range(4)]
                rin = max(rin, rv + 4)
            # RA-05 : une annotation d'angle doit se lire : on agrandit le cercle
            rin = max(rin, self.rayon_min_angles(c))
            rin = max(rin, self.rmid_min(c) - bande / 2)
            # RG-12 : si le texte est long, on agrandit l'anneau
            rin = self.rayon_pour_texte(c, rin, bande)
            rin = self.rayon_texte(c, rin, (0.8 + 14 * AK_ANNEAU) if bande else -23 * AK_ANNEAU, AK_ANNEAU)
            # deux anneaux voisins dont les satellites tombent au même angle : on écarte (gen_glyphs.ring_geo)
            if k > 0 and self.anneaux[k - 1].get("cercle") is not None and c.satellites:
                pc = self.anneaux[k - 1]["cercle"]
                pa, ca = self.motif(pc), self.motif(c)
                prs = [self.rayon_sat(x) for x in pc.satellites] + [10] * len(pc.symboles)
                crs = [self.rayon_sat(x) for x in c.satellites] + [10] * len(c.symboles)
                pmid = (self.anneaux[k - 1]["rin"] + self.anneaux[k - 1]["rout"]) / 2
                for a1, r1 in zip(pa, prs):
                    for a2, r2 in zip(ca, crs):
                        if ecart(a1, a2) < 1:
                            rin = max(rin, pmid + r1 + r2 + 3 - bande / 2)
            a["rin"], a["rout"] = rin, rin + bande
            a["rtexte"] = rin
            if c.vide:
                a["rtexte"] = rin
            prec = a["rout"]
        self.r_pile = prec if self.anneaux else (self.r0 or 10)
        ext = self.r_pile
        for a in self.anneaux:
            c = a.get("cercle")
            if c:
                for s in c.satellites:
                    ext = max(ext, (a["rin"] + a["rout"]) / 2 + self.rayon_sat(s))
                if c.symboles:
                    ext = max(ext, (a["rin"] + a["rout"]) / 2 + 10)
        self.r_ext = ext
        # taille des cercles d'orbite
        for o in self.orbites:
            o["r"] = [self.rayon_orbite(x) for x in o["membres"]]
            o["r_tout"] = [x.r_total if isinstance(x, Pile) else x.r_tout for x in o["membres"]]
        self.r_total = self.r_ext + (max([max(o["r_tout"]) * 2 + 30 for o in self.orbites] + [0]))
        for sg, p in self.sous_glyphes:
            self.r_total = max(self.r_total, self.r_ext + 30 + 2 * p.r_total)
        return self.r_total

    def rayon_sat(self, s):
        if isinstance(s, Pile):
            if not hasattr(s, "r_total"):
                s.mesurer()
            return s.r_total
        r = s.rayon_satellite() + (0 if s.etiquette else TR.SBAND)
        if s.satellites or s.symboles:
            r = max(r, self.rmid_min(s) + (0 if s.etiquette else TR.SBAND) / 2)
        if s.satellites or s.symboles or len(unites(s.mots)) * adv(AK_SAT) > 2 * math.pi * r * 0.8:
            base = r - (0 if s.etiquette else TR.SBAND)
            base2 = self.rayon_texte(s, base, (0.8 + 14 * AK_SAT) if not s.etiquette else -23 * AK_SAT, AK_SAT)
            r += base2 - base                                 # RG-01 : on agrandit le satellite pour que son annotation se lise
        kids = max([self.rayon_sat(k) for k in s.satellites] + [10 if s.symboles else 0] + [0])
        return r + (kids if kids else 0)

    def rayon_orbite(self, x):
        if isinstance(x, Pile):
            return x.r_total
        r = x.rayon_formes()
        bande = 0 if (x.etiquette or x.vide) else TR.BAND
        u = unites(x.mots)
        while largeur(u, AK_ANNEAU) > 0.8 * 2 * math.pi * (r + 3):
            r += 2
        r = max(r, self.rayon_min_angles(x), self.rmid_min(x) - bande / 2)
        r = self.rayon_texte(x, r, (0.8 + 14 * AK_ANNEAU) if bande else -23 * AK_ANNEAU, AK_ANNEAU)
        x.r_formes = r
        x.r_bande = bande
        kids = max([self.rayon_sat(s) for s in x.satellites] + [10 if x.symboles else 0] + [0])
        x.r_tout = r + bande + kids
        return r + bande

    def motif(self, c):
        """Les angles où se poseront les satellites et les symboles de ce cercle (le côté nord ou sud se choisit au placement)."""
        n_a, n_s = len(c.satellites), len(c.symboles)
        table = {(1, 1): [90, 270], (4, 1): [90, 135, 225, 315, 45], (4, 2): [90, 270, 135, 225, 315, 45],
                 (5, 1): [90, 135, 225, 315, 45, 270], (2, 1): [90, 225, 315], (1, 2): [225, 315, 90]}
        if n_a and n_s and (n_s, n_a) in table:
            return table[(n_s, n_a)]
        n = n_a + n_s
        return [] if n == 0 else [90] if n == 1 else [90, 270] if n == 2 else [(90 + j * 360 / n) % 360 for j in range(n)]

    def rmid_min(self, c):
        """Le rayon où les satellites de ce cercle tiennent sans se toucher (et, pour un lien « égaux », avec la place de ses deux mots)."""
        angs = self.motif(c)
        rs = [self.rayon_sat(s) for s in c.satellites] + [10] * len(c.symboles)
        need = 0.0
        for i in range(len(angs)):
            for j in range(i + 1, len(angs)):
                d_ = ecart(angs[i], angs[j])
                if d_ > 0:
                    need = max(need, (rs[i] + rs[j] + 4) / (2 * math.sin(math.radians(d_) / 2)))
        ids = [s.id for s in c.satellites]
        for ia, ib, w in getattr(c, "liens_egaux", []):        # RL-07 : la place des deux mots entre les deux satellites
            if ia in ids and ib in ids and ids.index(ia) < len(angs) and ids.index(ib) < len(angs):
                i, j = ids.index(ia), ids.index(ib)
                d_ = max(ecart(angs[i], angs[j]), 1)
                need = max(need, (w + rs[i] + rs[j]) / (2 * math.sin(math.radians(d_) / 2)))
        return need

    def rayon_texte(self, c, r, decalage, ak, sat_rs=None):
        """Le plus petit rayon (à partir de r) où l'annotation de c tient à un point cardinal libre de satellites ;
        si tous les points cardinaux portent un satellite, à une diagonale (signalé au dessin). decalage : de r à la ligne de base."""
        u = unites(c.mots)
        if c.vide or not u:
            return r
        angs = self.motif(c)
        rs = sat_rs if sat_rs is not None else [self.rayon_sat(s) for s in c.satellites] + [10] * len(c.symboles)
        cardinaux_pris = all(any(ecart(ce, a) < 1 for a in angs) for ce in CARDINAUX)
        cands = (45, 135, 225, 315) if cardinaux_pris else CARDINAUX
        for _ in range(120):
            rb = r + decalage
            w = math.degrees(largeur(u, ak) / max(rb, 1))
            if w < 330:
                hw = [math.degrees(math.asin(min(1, (x + 2) / max(rb, x + 2)))) + 2 for x in rs]
                if any(all(ecart(ce, a) > w / 2 + h for a, h in zip(angs, hw)) for ce in cands):
                    return r
            r += 2
        return r

    def rayon_min_angles(self, c):
        need = 0.0
        for i, mot in c.val.arcs:
            if i < len(c.val.spec):
                w = largeur(unites([mot]), AK_ANGLE)
                ouv = min(o for _, o, _ in sommets(c.val.spec[i], 1)) * 0.86
                need = max(need, (w / math.radians(ouv) * 1.1) / 0.42)
        return need

    def rayon_pour_texte(self, c, rin, bande):
        """RG-12 : copies centrées sur les points cardinaux ; si aucun ne laisse passer le texte entre les satellites, on agrandit."""
        u = unites(c.mots)
        ak = AK_ANNEAU
        for _ in range(40):
            rb = rin + (0.8 + 14 * ak if bande else -23 * ak)
            w = math.degrees(largeur(u, ak) / max(rb, 1))
            if c.vide or w < 300:
                return rin
            rin += 4
        return rin

    # -------------------------------------------------------------- placement
    def placer(self, ox, oy, reserves=(), arrivee=None):
        """reserves : directions déjà prises par un lien qui arrive (RG-09 bis : les liens prennent leur axe d'abord).
        arrivee : la direction d'où arrive le trait d'orbite qui relie cette pile (médaillon, petite pile) à la sienne ;
        un satellite de l'anneau extérieur qui s'y poserait cacherait ce trait (C8 : on compte ce qu'il cache)."""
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
            rmid = (a["rin"] + a["rout"]) / 2
            m.ancres[c.id] = {"x": ox, "y": oy, "cx": ox, "cy": oy, "r": a["rout"], "rout": a["rout"], "genre": c.place if c.place == "ancrage" else "anneau",
                              "pile": self, "niveau": k}
            suivant = self.anneaux[k + 1]["cercle"] if k + 1 < len(self.anneaux) and self.anneaux[k + 1].get("cercle") else None
            rsuiv = self.anneaux[k + 1]["rin"] if suivant else None
            self.placer_satellites(c, ox, oy, a["rin"], rmid, a.get("rout"), k, suivant, rsuiv, prec=(self.anneaux[k - 1]["rout"] if k else self.r0 or 0),
                                   arrivee=self.arrivee if k == len(self.anneaux) - 1 else None)
        # 2. le sous-glyphe d'abord (RG-09 bis), sur l'axe nord-sud (RG-08)
        pris = [(a, 0, 1e6) for a in reserves]
        for sg, p in self.sous_glyphes:
            d = self.r_ext + 30 + p.r_total
            ang = 90
            p.placer(ox, oy - d, reserves=(270,))
            pris.append((ang, p.r_total, d))
            m.ancres[sg.get("id")] = {"x": ox, "y": oy - d, "r": p.r_pile, "genre": "sous_glyphe", "pile": self, "niveau": 0}
            m.disques.append(Disque(sg.get("id"), ox, oy - d, p.r_pile, "sous-glyphe", self.ascendants))
            self.sous_glyphe_angle = ang
        # 3. les orbites, par priorité : Impacts, puis Composantes, puis les autres (RG-09 bis)
        prio = sorted(self.orbites, key=lambda o: {"impact": 0, "composante": 1}.get(o["critere"], 2))
        for o in prio:
            self.placer_orbite(o, pris)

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
            if not o["charge"] or True:
                if cands[0] == [180, 0]:
                    rs = [max(rs)] * 2              # RG-10 : à l'est et à l'ouest, les deux cercles gardent la même taille
        else:
            pas = 360 / n
            cands = [[(90 + k * pas) % 360 for k in range(n)], [(90 + pas / 2 + k * pas) % 360 for k in range(n)]]
        choisi, dist = None, None
        tout = o["r_tout"]
        for c in cands:
            if n == 2 and c == [180, 0]:
                rr = [max(rs)] * 2
            else:
                rr = list(o["r"])
            d = self.r_ext + max(26, largeur(unites([o["critere"]]), AK_TRAIT) + 14) + max(tout)
            if n >= 3:     # des voisins qui ne se touchent pas, et un polygone (RS-04) qui passe hors de la pile
                d = max(d, (2 * max(tout) + 14) / (2 * math.sin(math.pi / n)), (self.r_ext + 10) / math.cos(math.pi / n))
            def libre(ang, t):
                for (aa, rr_, dd) in pris:
                    if math.hypot(*(a - b for a, b in zip(TR.pt(d, ang), TR.pt(dd, aa)))) < t + rr_ + 10:
                        return False
                    # un cercle ne se pose pas sur le trait d'une autre orbite (ni un trait sur un cercle) : même direction
                    if ecart(ang, aa) < max(math.degrees(math.asin(min(1, (t + 6) / d))), math.degrees(math.asin(min(1, (rr_ + 6) / dd)))):
                        return False
                return True
            if all(libre(ang, t) for ang, t in zip(c, tout)):
                choisi, dist, rs = c, d, rr
                break
        if choisi is None:
            choisi = cands[0]
            dist = self.r_ext + max(26, largeur(unites([o["critere"]]), AK_TRAIT) + 14) + max(o["r_tout"])
            m.dire("RG-09 bis", f"orbite {o['critere']} : aucune place libre, posée sur sa première place malgré un chevauchement")
        o["angles"], o["dist"], o["rs"] = choisi, dist, rs
        a_niv = self.anneaux[o["niveau"]]
        r_niveau = a_niv["rout"]
        for ang in choisi:                                    # le trait croise les anneaux extérieurs : obstacle des annotations
            for k2, an in enumerate(self.anneaux):
                if k2 > o["niveau"] and an.get("cercle") is not None:
                    an["cercle"].traits.append(ang)
        for x, ang, r, t in zip(o["membres"], choisi, rs, tout):
            px, py = TR.pt(dist, ang)
            cx, cy = ox + px, oy + py
            pris.append((ang, t, dist))
            if isinstance(x, Pile):
                x.placer(cx, cy, arrivee=(ang + 180) % 360)
                m.ancres[x.id] = {"x": cx, "y": cy, "r": x.r_pile, "genre": "orbite", "pile": self, "niveau": o["niveau"], "orbite_obj": x}
                m.disques.append(Disque(x.id, cx, cy, x.r_pile, "cercle d'orbite", self.ascendants + ((self.id,) if self.id else ())))
            else:
                x.cx, x.cy, x.r_place = cx, cy, r
                if r > x.r_formes + x.r_bande:              # RG-10 : même taille à l'est et à l'ouest
                    x.r_formes = r - x.r_bande
                m.ancres[x.id] = {"x": cx, "y": cy, "r": x.r_formes + x.r_bande, "genre": "orbite", "pile": self, "niveau": o["niveau"], "orbite_obj": x}
                m.disques.append(Disque(x.id, cx, cy, x.r_formes + x.r_bande, "cercle d'orbite", x.ascendants))
                self.placer_satellites(x, cx, cy, x.r_formes, x.r_formes + x.r_bande / 2, x.r_formes + x.r_bande, None, None, None, prec=0)
        o["r_niveau"] = r_niveau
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
        self.au_niveau(o["niveau"], lambda o=o: self.traits_orbite(o))

    def placer_satellites(self, c, cx, cy, rin, rmid, rout, k, suivant, rsuiv, prec=0, arrivee=None):
        """S-14, S-15, S-16, SY-24, RG-06, RG-07, RC-12 : un seul au nord ou au sud, du côté où il cache le moins de tracé
        (le nord à égalité) ; une paire en nord-sud ou est-ouest, selon ce qu'elle cache (deux Durées : nord et sud) ;
        trois et plus répartis également depuis le nord. Avec des symboles, la table de la charte (convert.PLACEMENT_SYMBOLES)."""
        m = self.m
        autres = list(c.satellites)
        syms = list(c.symboles)
        n_a, n_s = len(autres), len(syms)
        table = {(1, 1): ([90], [270]), (4, 1): ([90], [135, 225, 315, 45]), (4, 2): ([90, 270], [135, 225, 315, 45]),
                 (5, 1): ([90], [135, 225, 315, 45]), (2, 1): ([90], [225, 315]), (1, 2): ([225, 315], [90])}
        rayons = [self.rayon_sat(s) for s in autres] + [10] * n_s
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
            if arrivee is not None and ecart(ang, arrivee) < math.degrees(math.asin(min(1, (r + 2) / max(rmid, r + 2)))) + 1:
                tot += 1000                                   # il cacherait le trait qui arrive
            return tot

        angles = None
        if n_s and n_a and (n_s, n_a) in table:
            a_aut, a_sym = table[(n_s, n_a)]
            if (n_s, n_a) == (5, 1):
                faces = [i for i, s in enumerate(syms) if s in ("lumineux", "ténébreux")]
                if len(faces) == 1:
                    ordre = [i for i in range(n_s) if i != faces[0]]
                    a_sym2 = [None] * n_s
                    a_sym2[faces[0]] = 270
                    for i, a in zip(ordre, a_sym):
                        a_sym2[i] = a
                    a_sym = a_sym2
            angles = list(a_aut) + list(a_sym)
        else:
            n = len(tous)
            if n_s and n_a:
                m.dire("S-15, SY-24", f"« {c.id} » : {n_s} symbole(s) et {n_a} autre(s) satellite(s) : configuration absente de la table de la charte ; "
                                     f"répartis également depuis le nord (RG-07)")
            if n == 1:
                angles = [90] if couvert(90, rayons[0]) <= couvert(270, rayons[0]) else [270]
            elif n == 2:
                durees = all(isinstance(s, Cercle) and s.critere == "durée" for s in autres) and n_a == 2
                if durees:
                    angles = [90, 270]                                   # S-16 : deux Durées au nord et au sud
                else:
                    cv_ns = couvert(90, rayons[0]) + couvert(270, rayons[1])
                    cv_eo = couvert(180, rayons[0]) + couvert(0, rayons[1])
                    angles = [90, 270] if cv_ns <= cv_eo else [180, 0]
            elif n >= 3:
                angles = [(90 + j * 360 / n) % 360 for j in range(n)]
        c.angles_sat = list(angles or [])
        c.rayons_sat = list(rayons)
        for s, ang, r in zip(tous, angles or [], rayons):
            px, py = TR.pt(rmid, ang)
            sx, sy = cx + px, cy + py
            if isinstance(s, tuple):
                m.disques.append(Disque(f"symbole {s[1]} de {c.id}", sx, sy, 10, "symbole", c.ascendants + (c.id,)))
                c.__dict__.setdefault("pos_syms", []).append((s[1], sx, sy))
                continue
            if isinstance(s, Pile):
                s.placer(sx, sy)
                m.ancres[s.id] = {"x": sx, "y": sy, "r": s.r_total, "genre": "complexe", "pile": self, "niveau": k if k is not None else 0, "porteur": c.id}
                m.disques.append(Disque(s.id, sx, sy, s.r_pile, "satellite complexe", c.ascendants + (c.id,)))
                continue
            s.cx, s.cy, s.angle = sx, sy, ang
            base = s.rayon_satellite()
            s.r_base = max(base + max(0, r - base - (0 if s.etiquette else TR.SBAND) - max([self.rayon_sat(kk) for kk in s.satellites] + [0])),
                           self.rmid_min(s) - (0 if s.etiquette else TR.SBAND) / 2 if (s.satellites or s.symboles) else 0)
            s.r_base = self.rayon_texte(s, s.r_base, (0.8 + 14 * AK_SAT) if not s.etiquette else -23 * AK_SAT, AK_SAT)
            s.r_out = s.r_base + (0 if s.etiquette else TR.SBAND)
            m.ancres[s.id] = {"x": sx, "y": sy, "r": s.r_out, "genre": "satellite", "pile": self, "niveau": k if k is not None else 0,
                              "porteur": c.id, "porteur_obj": c}
            m.disques.append(Disque(s.id, sx, sy, s.r_out, "satellite", s.ascendants))
            self.placer_satellites(s, sx, sy, s.r_base, s.r_base + (0 if s.etiquette else TR.SBAND) / 2, s.r_out, None, None, None, prec=0)

    def au_niveau(self, k, f):
        self.niveaux.setdefault(k, []).append(f)

    # -------------------------------------------------------------- peinture : les couches (RS-02, RS-02 bis)
    def peindre(self):
        m = self.m
        ox, oy = self.ox, self.oy
        for k in reversed(range(len(self.anneaux))):         # du plus extérieur (le plus bas) au plus intérieur (le plus haut)
            a = self.anneaux[k]
            c = a.get("cercle")
            if c is not None:
                m.couches.append(self.peindre_anneau(c, a))
                m.couches.append(self.peindre_satellites(c))
            for fn in self.niveaux.get(k, []):
                m.couches.append(fn())
        if self.r0:
            m.couches.append(self.peindre_noyau(ox, oy, self.r0))
        m.etendre(ox, oy, self.r_pile)
        for o in self.orbites:
            for x in o["membres"]:
                if isinstance(x, Pile):
                    x.peindre()
                else:
                    m.couches.append(self.peindre_cercle_seul(x))
                    m.couches.append(self.peindre_satellites(x))
        for sg, p in self.sous_glyphes:
            p.peindre()

    def peindre_noyau(self, x, y, r):
        """Le Noyau : un cercle et le pictogramme du verbe, orienté selon sa polarité (build_picto.picto ; NY-03 amendé)."""
        if not self.verbe:
            self.m.dire("RC-01", f"{self.chemin} : verbe inconnu, Noyau vide")
            return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="paper-f ink-s"/>'
        k = r / 46
        return (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="paper-f ink-s"/>'
                f'<g class="pk pos" transform="translate({x:.2f},{y:.2f}) scale({k:.3f})">{TR.picto(*self.verbe)}</g>')

    def peindre_anneau(self, c, a):
        m, ox, oy = self.m, self.ox, self.oy
        rin, rout = a["rin"], a["rout"]
        out = [f'<circle cx="{ox:.2f}" cy="{oy:.2f}" r="{rout:.2f}" class="paper-f"/>']
        out.append(self.formes_svg(c, ox, oy, rin))
        interdits = c.angles_sat
        out.append(c.angles_svg(ox, oy, rin, interdits))
        out.append(self.annotation(c, ox, oy, rin, rout, interdits, anneau=True))
        m.etendre(ox, oy, rout)
        return "".join(out)

    def peindre_cercle_seul(self, x):
        m = self.m
        rin, rout = x.r_formes, x.r_formes + x.r_bande
        out = [f'<circle cx="{x.cx:.2f}" cy="{x.cy:.2f}" r="{rout:.2f}" class="paper-f"/>']
        out.append(self.formes_svg(x, x.cx, x.cy, rin))
        out.append(x.angles_svg(x.cx, x.cy, rin, x.angles_sat))
        out.append(self.annotation(x, x.cx, x.cy, rin, rout, x.angles_sat, anneau=False))
        m.etendre(x.cx, x.cy, rout)
        return "".join(out)

    def formes_svg(self, c, cx, cy, r):
        if not c.val.spec:
            return ""
        return f'<g transform="translate({cx:.2f},{cy:.2f})">{TR.value(r, c.val.spec)}</g>'

    def annotation(self, c, cx, cy, rin, rout, interdits, anneau, ak=AK_ANNEAU):
        """Le cercle annoté (RT-02), l'étiquette (RT-03, RG-14), le cercle vide (RT-04, RG-17, RG-19) ; RG-12, RG-13."""
        m = self.m
        u = unites(c.mots)
        out = []
        if c.vide:
            # RT-04 : l'annotation seule, sans trait ; RG-17 : son mot répété jusqu'à remplir le tour
            rb = rin + 0.8 + 14 * ak
            w = math.degrees((largeur(u, ak) + adv(ak) * 1.5) / rb)
            n = max(1, int(360 // w))
            centres = [90 + j * 360 / n for j in range(n)]
            if c.bras_suivant:
                bras = sorted(norm_ang(b) for b in c.bras_suivant)
                centres = []
                for j, b in enumerate(bras):                     # dans chaque secteur entre deux bras, autant de copies qu'il en tient
                    b2 = bras[(j + 1) % len(bras)] + (360 if j + 1 == len(bras) else 0)
                    place = b2 - b - 6
                    k = int(place // w)
                    for i in range(k):
                        centres.append(b + 3 + w / 2 + i * w + (place - k * w) / 2)
                if not centres:
                    m.dire("RG-19", f"« {c.id} » : les mots du cercle vide ne tiennent pas entre les bras de l'anneau suivant")
            for ce in centres:
                out.append(texte_cercle(cx, cy, rb, ce, u, ak))
            return "".join(out)
        if c.etiquette:
            out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rin:.2f}" class="ink-s"/>')
            rb = rin - 23 * ak                 # à cheval sur le trait (Q11)
        else:
            out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rin:.2f}" class="ink-s"/><circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rout:.2f}" class="ink-s"/>')
            rb = rin + 0.8 + 14 * ak
        w = math.degrees(largeur(u, ak) / rb)
        rs = list(getattr(c, "rayons_sat", [])) + [12] * max(0, len(interdits) - len(getattr(c, "rayons_sat", [])))
        dur = [(a, math.degrees(math.asin(min(1, (r_ + 2) / max(rb, r_ + 2)))) + 2) for a, r_ in zip(interdits, rs)]
        mou = [(a, 3) for a in getattr(c, "traits", [])]

        def choisir(obst):
            pl = []
            for ce in CARDINAUX:
                if all(ecart(ce, a) > w / 2 + demi for a, demi in obst) and all(ecart(ce, p_) >= w + 6 for p_ in pl):
                    pl.append(ce)
            return pl
        places = choisir(dur + mou)
        if not places:
            places = choisir(dur)
            if places:
                m.dire("RG-13", f"« {c.id} » : un trait de structure passe sur l'annotation « {' · '.join(c.mots)} »")
        if not places:
            diag = [ce for ce in (45, 135, 225, 315) if all(ecart(ce, a) > w / 2 + demi for a, demi in dur)]
            if diag:
                m.dire("RG-12", f"« {c.id} » : les quatre points cardinaux sont pris par des satellites ; l'annotation « {' · '.join(c.mots)} » est posée à 45°, contre RG-12 (aucune place permise)")
                places = diag[:1]
            else:
                m.dire("RG-12, RG-13", f"« {c.id} » : l'annotation « {' · '.join(c.mots)} » ne trouve aucune place libre : posée au nord, elle passe sous un satellite")
                places = [90]
        for ce in places:
            out.append(texte_cercle(cx, cy, rb, ce, u, ak))
        return "".join(out)

    def peindre_satellites(self, c):
        m = self.m
        out = []
        for nom, sx, sy in getattr(c, "pos_syms", []):
            out.append(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="12.5" class="paper-f"/><circle cx="{sx:.2f}" cy="{sy:.2f}" r="10" class="paper-f ink-s"/>')
            out.append(f'<g transform="translate({sx:.2f},{sy:.2f})">{TR.symbole(nom, 10)}</g>')
            m.etendre(sx, sy, 12.5)
        for s in c.satellites:
            if isinstance(s, Pile):
                s.peindre()
                continue
            if not hasattr(s, "cx"):
                continue
            r_in = s.r_base
            r_out = s.r_out
            out.append(f'<circle cx="{s.cx:.2f}" cy="{s.cy:.2f}" r="{r_out + 2.5:.2f}" class="paper-f"/>')
            out.append(f'<circle cx="{s.cx:.2f}" cy="{s.cy:.2f}" r="{r_out:.2f}" class="paper-f ink-s"/>' if not s.etiquette else "")
            if s.val.spec:
                out.append(f'<g transform="translate({s.cx:.2f},{s.cy:.2f})">{TR.value(r_in - 2.5 if not s.etiquette else r_in - 2.5, s.val.spec)}</g>')
            out.append(s.angles_svg(s.cx, s.cy, r_in - 2.5, s.angles_sat))
            out.append(self.annotation(s, s.cx, s.cy, r_in, r_out, s.angles_sat, anneau=False, ak=AK_SAT))
            m.etendre(s.cx, s.cy, r_out + 2.5)
            out.append(self.peindre_satellites(s))
        for f in getattr(c, "apres_satellites", []):
            out.append(f())
        return "".join(out)

    def traits_orbite(self, o):
        """RS-04 : chaque cercle d'orbite relié à la pile par un trait simple qui porte le nom de l'étage, du niveau de l'étage,
        par-dessus les anneaux extérieurs ; à partir de trois cercles, le polygone qui les joint, le nom sur chaque côté."""
        m, ox, oy = self.m, self.ox, self.oy
        out = []
        u = unites([o["critere"]])
        for x, ang, r in zip(o["membres"], o["angles"], o["rs"]):
            if getattr(x, "sans_trait", False):
                continue                                  # un lien « choix » ou « hasard » remplace le trait simple
            p1 = TR.pt(o["r_niveau"], ang)
            fin = o["dist"] - (x.r_pile if isinstance(x, Pile) else r)
            if isinstance(x, Pile) and x.anneaux and x.anneaux[-1].get("cercle") is not None:
                c_ext = x.anneaux[-1]["cercle"]
                rmid_x = (x.anneaux[-1]["rin"] + x.anneaux[-1]["rout"]) / 2
                for a_s, r_s in zip(getattr(c_ext, "angles_sat", []), getattr(c_ext, "rayons_sat", [])):
                    if ecart(a_s, (ang + 180) % 360) < math.degrees(math.asin(min(1, r_s / max(rmid_x, r_s)))):
                        fin = min(fin, o["dist"] - rmid_x - r_s)
                        m.dire("RS-04, S-15", f"orbite {o['critere']} : le trait vers « {x.id} » arrive sur un satellite de son anneau extérieur")
            p2 = TR.pt(fin, ang)
            x1, y1, x2, y2 = ox + p1[0], oy + p1[1], ox + p2[0], oy + p2[1]
            out.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" class="ink-s"/>')
            # l'étiquette sur la partie du trait hors de la pile
            q = TR.pt(max(self.r_ext + 2, o["r_niveau"]), ang)
            qx, qy = ox + q[0], oy + q[1]
            if math.hypot(x2 - qx, y2 - qy) > largeur(u, AK_TRAIT) + 4:
                gauche_droite = (x2 > qx + 0.5) or (abs(x2 - qx) <= 0.5 and y2 > qy)
                out.append(texte_ligne(qx, qy, x2, y2, u, AK_TRAIT) if gauche_droite else texte_ligne(x2, y2, qx, qy, u, AK_TRAIT))
            else:
                m.dire("RS-04", f"orbite {o['critere']} : le trait vers « {getattr(x, 'id', '?')} » est trop court pour porter le nom de l'étage")
        n = len(o["membres"])
        if n >= 3:
            pts = [(ox + TR.pt(o["dist"], a)[0], oy + TR.pt(o["dist"], a)[1]) for a in o["angles"]]
            for j in range(n):
                (ax, ay), (bx, by) = pts[j], pts[(j + 1) % n]
                ra, rb = o["rs"][j], o["rs"][(j + 1) % n]
                L = math.hypot(bx - ax, by - ay) or 1
                ux, uy = (bx - ax) / L, (by - ay) / L
                sx, sy, ex, ey = ax + ux * ra, ay + uy * ra, bx - ux * rb, by - uy * rb
                out.append(f'<line x1="{sx:.2f}" y1="{sy:.2f}" x2="{ex:.2f}" y2="{ey:.2f}" class="ink-s"/>')
                if math.hypot(ex - sx, ey - sy) > largeur(u, AK_TRAIT) + 4:
                    out.append(texte_ligne(sx, sy, ex, ey, u, AK_TRAIT) if ex >= sx else texte_ligne(ex, ey, sx, sy, u, AK_TRAIT))
        return "".join(out)


def dessiner(g):
    """(svg, constats) d'un glyphe (dict)."""
    Moteur.mots_ecrits = []
    m = Moteur(g)
    svg = m.dessiner()
    return svg, m.constats


if __name__ == "__main__":
    g = json.load(open(sys.argv[1], encoding="utf-8"))
    svg, cs = dessiner(g)
    sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(sys.argv[1])[0] + ".svg"
    open(sortie, "w", encoding="utf-8").write(svg)
    for r, msg in cs:
        print(f"[{r}] {msg}")
    print("→", sortie)
