# -*- coding: utf-8 -*-
"""Le contrôle du dessin : il MESURE le dessin produit (les tracés et les textes que le moteur a peints, dans leur ordre de
peinture), il ne relit pas le code. Demandé par l'utilisateur le 21 décembre 2026 à 21 h 04.

Pour chaque glyphe, il liste :
  1. tout texte traversé ou touché par un trait (cercle, forme, trait d'orbite, lien, arc) qui ne le porte pas (RT-03 bis, RG-13) ;
  2. tout texte qui sort de sa bande, de son arc ou de son trait, ou que son propre trait touche (RG-13, RT-03 bis) ;
  3. tout chevauchement de deux textes (ce qui comprend un mot d'arc sur une annotation d'anneau) (RG-13) ;
  4. tout texte caché, même en partie, sous un papier peint après lui (un satellite, un anneau, un lien) (RG-13) ;
  5. tout lien qui ne touche pas ses deux cercles, et tout lien peint au-dessus d'un satellite ou d'un Noyau (RL-04) ;
  6. tout texte plus petit que le seuil de lisibilité (SEUIL_AK), et tout mot écrit en cercle qui s'enroule (plus de 24°
     par syllabe autour du centre de son cercle) ;
  7. toute annotation posée en diagonale, avec sa raison (RG-12) ;
  8. tout mot de cercle vide qui court le long du tracé d'une forme, parallèle à lui (RG-18), sauf une lettre seule ;
  9. toutes formes trop serrées dans leur cercle (une tache noire) (RS-06) ; et tout trait d'orbite peint sur un satellite ;
 10. toute forme cachée en partie sous la pièce de papier d'une étiquette de son propre cercle (RT-03 bis) ;
 11. toute pointe de polygone cachée : ses deux côtés ne se voient pas sur 8 unités depuis le sommet (RG-24, demandé par
     l'utilisateur le 22 décembre : « tout sommet de forme caché par un satellite ») ; elle est expliquée quand elle se devine
     (ses deux côtés se voient, sur la moitié au moins de leur longueur), quand la forme se reconnaît encore (la moitié au moins
     de ses pointes se voient ou se devinent, RG-24 précisée) ou quand un angle complet la recouvre (RA-08) ;
 12. toute copie d'annotation hors des emplacements de sa base (RG-21), et tout groupe de copies qui n'est pas symétrique
     par rapport à l'axe vertical (RG-23).
 13. tout 1 ou tout 2 rendu illisible par un trait d'orbite ou un lien qui suit un de ses bras et le recouvre (RL-04, règle de
     l'utilisateur du 23 décembre) : la forme passe au-dessus, et le trait d'orbite prend le tracé d'un lien. Une forme que le
     lien ne fait que couper se lit encore : elle ne compte pas.
 14. tout cercle d'orbite posé sur un trait ou un côté d'une autre orbite : on croirait qu'il en fait partie (RG-29, correction de
     l'utilisateur du 23 décembre, Rayon astral).
 15. tout tracé de bande qui se voit encore dans la paroi d'un anneau qui passe au-dessus d'elle : dans un croisement, seul celui du dessus
     garde son tracé (RL-04, correction de l'utilisateur du 23 décembre, Vague tonnante).
 16. tout satellite dont le centre n'est pas exactement sur le tracé du cercle qu'il qualifie (RS-06, règle de l'utilisateur du 24 décembre) :
     le milieu des deux cercles de la bande, le trait de l'étiquette, le milieu des mots d'un cercle vide.
 18. tout côté d'un polygone d'orbite qui passe par le centre d'un cercle d'une autre orbite, ou d'un satellite qui en dépasse, ou tout près
     (moins de 0,6 rayon), qui longe son bord, ou qui ressort de sous lui au pied de son trait (RG-29, précision de l'utilisateur du 24 décembre).
 17. deux satellites qui se recouvrent sans que l'un porte l'autre (RG-11 bis).
Un objet du dessin peut porter une explication pour un contrôle (« expl ») : c'est un conflit réel entre deux règles, que le
moteur a dû trancher en le disant ; la ligne est alors donnée avec son explication.

Un point n'entre en compte que s'il se voit : rien de peint après lui ne le recouvre.
"""
import math
from collections import defaultdict

import geometrie as G
import bases as B

SEUIL_AK = 0.15        # taille d'écriture minimale : 75 % de celle des anneaux (0,2) ; une syllabe y fait 13,4 unités de haut, marques comprises
CELLULE = 8.0
CENTRE_COTE = 0.59     # RG-29 : un côté passe au moins à 0,6 rayon du centre d'un cercle d'une autre orbite (choix de Claude, révocable)
BORD_COTE = 13.0       # RG-29 : dehors, à 13 au moins de son bord (le moteur en prend 14)
SOUS_COTE = 9.0        # RG-29 : dessous, à 9 au moins de son bord (le moteur en prend 10)
SAT_COTE = 5.0         # RG-29 : et à 5 au moins du bord d'un satellite qui dépasse (le moteur en prend 6)
ATTACHE_COTE = 11.0    # RG-29 : et à 11 au moins du pied du trait de ce cercle (le moteur en prend 12)
TOL_TOUCHE = 0.3       # un trait à moins de 0,3 unité (au-delà de sa demi-épaisseur) d'une zone de texte la touche
TOL_LIEN = 1.0         # un lien « touche » son cercle si son bout est à moins d'une unité du bord
PENETRATION = 1.0      # un lien est « au-dessus » d'un satellite s'il entre de plus d'une unité dans son disque
TOL_CENTRE = 0.1       # RS-06 : le centre d'un satellite sur son tracé, à un dixième d'unité près (l'arrondi du dessin)
PART_COTE = 0.5        # RG-24 : un côté de forme se voit quand la moitié au moins de sa longueur se voit (lecture de Claude)
DENSITE_MAX = 0.25     # formes : au plus 0,25 unité de trait par unité de surface (un nonagone seul de rayon 20 : 0,10)


def _cellules(x0, y0, x1, y1):
    for i in range(int(math.floor(x0 / CELLULE)), int(math.floor(x1 / CELLULE)) + 1):
        for j in range(int(math.floor(y0 / CELLULE)), int(math.floor(y1 / CELLULE)) + 1):
            yield i, j


class Visibilite:
    """Un point peint à l'ordre o se voit si aucun papier peint après lui ne le couvre."""
    def __init__(self, geo):
        self.papiers = [p for p in geo if p["t"] == "papier"]
        self.grille = defaultdict(list)
        for p in self.papiers:
            if p["forme"] == "disque":
                bb = (p["cx"] - p["r"], p["cy"] - p["r"], p["cx"] + p["r"], p["cy"] + p["r"])
            else:
                xs, ys = [q[0] for q in p["pts"]], [q[1] for q in p["pts"]]
                bb = (min(xs), min(ys), max(xs), max(ys))
            for c in _cellules(*bb):
                self.grille[c].append(p)

    def recouvert_par(self, x, y, ordre, marge=0.2, sauf=None):
        for p in self.grille.get((int(math.floor(x / CELLULE)), int(math.floor(y / CELLULE))), ()):
            if p["ordre"] > ordre and p.get("quoi") != sauf and G.couvre(p, x, y, marge):
                return p
        return None

    def visible(self, x, y, ordre):
        return self.recouvert_par(x, y, ordre) is None


def _nom(it):
    q = it.get("quoi", it["t"])
    i = it.get("id")
    return f"{q} « {i} »" if i not in (None, "") else q


def _texte(t):
    return f"« {t.get('mots', '?')} » ({_nom(t)})"


def controler(geo):
    """Liste de (contrôle, règle, message, explication ou None)."""
    vis = Visibilite(geo)
    lignes = []
    textes = [it for it in geo if it["t"] == "texte"]
    traces = [it for it in geo if it["t"] in ("trait", "tache")]

    # grille des points de tracé
    grille = defaultdict(list)
    for it in traces:
        for x, y, rad in G.echantillons(it, 0.8):
            grille[(int(math.floor(x / CELLULE)), int(math.floor(y / CELLULE)))].append((x, y, rad, it))

    def ajouter(ctl, regle, msg, it=None, cle=None):
        expl = (it or {}).get("expl", {}).get(cle or ctl)
        lignes.append((ctl, regle, msg, expl))

    # 1 et 2 : textes et tracés
    for t in textes:
        z = t["hull"]
        x0, y0, x1, y1 = G.boite_zone(z)
        vus = {}
        for c in _cellules(x0 - 4, y0 - 4, x1 + 4, y1 + 4):
            for x, y, rad, it in grille.get(c, ()):
                if id(it) in vus:
                    continue
                if G.dist_zone(z, x, y) < rad + TOL_TOUCHE:
                    if vis.visible(x, y, it["ordre"]) and vis.visible(x, y, t["ordre"]) if G.dist_zone(z, x, y) == 0 else vis.visible(x, y, it["ordre"]):
                        vus[id(it)] = it
        for it in vus.values():
            if it.get("groupe") is not None and it.get("groupe") == t.get("groupe"):
                ajouter("sortie", "RG-13, RT-03 bis", f"{_texte(t)} : sort de sa bande ou touche son propre trait ({_nom(it)})", t)
            else:
                ajouter("traverse", "RT-03 bis, RG-13", f"{_texte(t)} : traversé ou touché par {_nom(it)}", t)
        # 4 : caché sous un papier peint après lui
        cache = None
        for x, y in G.points_zone(z, 2.0):
            p = vis.recouvert_par(x, y, t["ordre"], marge=0.3)
            if p is not None:
                cache = p
                break
        if cache is not None:
            ajouter("cache", "RG-13", f"{_texte(t)} : caché en partie sous {_nom(cache)}, peint après lui", t)
        # 6 bis : un mot écrit en cercle qui s'enroule (une syllabe tourne de plus de 24° autour de son centre)
        if z["forme"] == "secteur":
            pas = math.degrees(t["ak"] * 34 * 1.18 / max(z["r0"], 0.1))
            if pas > 24.0 + 1e-6:
                ajouter("taille", "RG-12, RS-06", f"{_texte(t)} : écrit sur un cercle trop petit, il s'enroule ({pas:.0f}° par syllabe, au plus 24°)", t)
        # 6 : lisibilité
        if t["ak"] < SEUIL_AK - 1e-9:
            ajouter("taille", "RS-06, RA-05", f"{_texte(t)} : taille d'écriture {t['ak']} sous le seuil {SEUIL_AK}", t)
        # 7 : diagonale
        if t.get("annotation") and t.get("centre") is not None:
            e = min(abs((t["centre"] - c + 180) % 360 - 180) for c in (0, 90, 180, 270))
            if e > 22.5:
                deja = (t.get("expl") or {}).get("diagonale")
                ajouter("diagonale", "RG-12", f"{_texte(t)} : posée à {t['centre'] % 360:.0f}°, hors des points cardinaux"
                        + ("" if deja else (f" — raison donnée par le moteur : {t['raison']}" if t.get("raison") else " — sans raison donnée")), t)

    # 3 : deux textes qui se chevauchent (visibles tous les deux)
    boites = [(G.boite_zone(t["hull"]), t) for t in textes]
    grille_t = defaultdict(list)
    for k, (bb, t) in enumerate(boites):
        for c in _cellules(*bb):
            grille_t[c].append(k)
    deja = set()
    for k, (bb, t) in enumerate(boites):
        voisins = set()
        for c in _cellules(*bb):
            voisins.update(grille_t[c])
        for j in voisins:
            if j <= k or (k, j) in deja:
                continue
            bb2, u = boites[j]
            if bb[2] < bb2[0] or bb2[2] < bb[0] or bb[3] < bb2[1] or bb2[3] < bb[1]:
                continue
            for x, y in G.points_zone(t["hull"], 1.2):
                if G.dist_zone(u["hull"], x, y) < 0.2 and vis.visible(x, y, t["ordre"]) and vis.visible(x, y, u["ordre"]):
                    deja.add((k, j))
                    ajouter("chevauchement", "RG-13", f"{_texte(t)} et {_texte(u)} se chevauchent", t)
                    break

    # 5 : les liens
    for L in [it for it in geo if it["t"] == "lien"]:
        for bout, (cx, cy, r, nom) in (("de", L["bout_de"]), ("vers", L["bout_vers"])):
            p = L["p"] if bout == "de" else L["q"]
            d = abs(math.hypot(p[0] - cx, p[1] - cy) - r)
            if d > TOL_LIEN:
                ajouter("lien", "RL-04", f"lien « {L.get('mot')} » ({L['de']} → {L['vers']}) : son bout ne touche pas {nom} (écart {d:.1f})", L)
        poly = L["pts"]
        for p in [q for q in geo if q["t"] == "papier" and q["ordre"] < L["ordre"] and q.get("quoi") in ("satellite", "symbole", "satellite complexe", "Noyau")]:
            if p["forme"] != "disque":
                continue
            if L.get("porteur") and p.get("id") == L["porteur"]:
                continue                       # RL-05 : un lien entre deux satellites d'un même satellite passe droit, par-dessus ce cercle
            d = G.dist_point_poly(p["cx"], p["cy"], poly)
            if p["r"] - d > PENETRATION:
                ajouter("lien", "RL-04", f"lien « {L.get('mot')} » ({L['de']} → {L['vers']}) : peint au-dessus de {_nom(p)}", L)

    # 5 bis : un trait d'orbite (ou un côté de polygone) peint au-dessus d'un satellite
    for tr in [it for it in geo if it["t"] == "trait" and it.get("quoi") in ("trait d'orbite", "côté de polygone")]:
        for p in [q for q in geo if q["t"] == "papier" and q["ordre"] < tr["ordre"] and q.get("quoi") in ("satellite", "symbole", "satellite complexe")]:
            if p["forme"] != "disque":
                continue
            d = G.dist_point_segment(p["cx"], p["cy"], tr["x1"], tr["y1"], tr["x2"], tr["y2"])
            if p["r"] - d > PENETRATION:
                ajouter("lien", "RS-04, RS-02 bis", f"{_nom(tr)} « {tr.get('id')} » : peint au-dessus de {_nom(p)}", tr)

    # 9 : formes trop serrées dans leur cercle (une tache noire, capture 17) : longueur de trait par unité de surface
    par_cercle = defaultdict(list)
    for it in geo:
        if it["t"] == "trait" and it.get("quoi") == "forme" and it.get("cercle"):
            par_cercle[(it.get("id"), tuple(round(v, 1) for v in it["cercle"]))].append(it)
    for (cid, (cx, cy, r)), segs in par_cercle.items():
        longueur = sum(math.hypot(s["x2"] - s["x1"], s["y2"] - s["y1"]) for s in segs)
        densite = longueur / (math.pi * r * r) if r > 0 else 99
        if densite > DENSITE_MAX:
            ajouter("formes", "RS-06, RA-05", f"formes de « {cid} » trop serrées dans leur cercle (rayon {r:.0f}, {densite:.2f} unité de trait par unité de surface, au plus {DENSITE_MAX})")

    # 10 : une pièce de papier sous une étiquette qui cache une forme de son propre cercle (la forme paraît coupée)
    for p in [q for q in geo if q["t"] == "papier" and q.get("sous_texte")]:
        for f in [it for it in geo if it["t"] == "trait" and it.get("quoi") == "forme" and it.get("id") == p.get("id") and it["ordre"] < p["ordre"]]:
            if any(G.dans_poly(x, y, p["pts"]) for x, y, _ in G.echantillons(f, 1.0)):
                quoi = "l'angle complet" if p.get("quoi") == "angle complet" else "la pièce de papier sous l'étiquette"
                ajouter("masque", "RA-06" if p.get("quoi") == "angle complet" else "RT-03 bis, RS-06",
                        f"{quoi} de « {p.get('id')} » cache une partie de ses formes", p)
                break

    # 11 : RG-24 : la pointe d'un polygone se voit (ses deux côtés, sur 8 unités depuis le sommet) ; RG-24 précisée : une pointe
    # cachée se devine quand ses deux côtés se voient ; elle est expliquée tant que sa forme se reconnaît (la moitié au moins de ses
    # pointes se voient ou se devinent) ; RA-08 : un angle complet peut recouvrir des sommets
    repeints = [it for it in geo if it["t"] == "trait" and it.get("dessus") and it["forme"] == "seg"]

    def recouvert(x, y, s):                     # RL-04 : ce qui est repeint au-dessus d'un lien se voit
        p = vis.recouvert_par(x, y, s["ordre"], marge=0.0)
        if p is not None and p.get("quoi") in ("lien", "trait d'orbite") and any(
                r["id"] == s["id"] and G.dist_point_segment(x, y, r["x1"], r["y1"], r["x2"], r["y2"]) < 0.8 for r in repeints):
            return None
        return p
    for s in [it for it in geo if it["t"] == "sommets"]:
        formes = s.get("formes") or [(0, len(s["pts"]))] * len(s["pts"])
        constats = []

        def cote_se_voit(vx, vy, wx, wy):       # comme le moteur : un angle complet peut recouvrir un côté, c'est voulu (RA-08)
            pts_ = [(vx + (wx - vx) * (j + 0.5) / 24, vy + (wy - vy) * (j + 0.5) / 24) for j in range(24)]
            return sum(1 for x, y in pts_ if vis.recouvert_par(x, y, s["ordre"], marge=0.0, sauf="bandeau d'angle complet") is None) >= PART_COTE * 24
        for (a, vx, vy, d1, d2), (fi, fn), cotes in zip(s["pts"], formes, s.get("cotes") or [()] * len(s["pts"])):
            couv, caches = None, 0
            for dx, dy in (d1, d2):
                vu = 0
                for k in range(9):
                    x, y = vx + dx * k, vy + dy * k
                    p = recouvert(x, y, s)
                    if p is None:
                        vu += 1
                    elif couv is None:
                        couv = p
                if vu < 3:
                    caches += 1
            p0 = recouvert(vx, vy, s)
            if p0 is not None:                       # le sommet lui-même est couvert : la pointe ne se lit plus
                caches, couv = 2, p0
            if caches == 2 and couv is not None:
                devine = bool(cotes) and all(cote_se_voit(vx, vy, wx, wy) for wx, wy in cotes)
                constats.append((a, fi, fn, couv, (len(cotes) if devine else 0)))       # un trait ou une croix n'a qu'une branche
        # par forme : les pointes cachées par autre chose qu'un angle complet, et celles qui se devinent par leurs côtés
        cachees, devinees, sous_bandeau = defaultdict(int), defaultdict(int), defaultdict(int)
        for a, fi, fn, couv, devine in constats:
            if couv.get("quoi") in ("lien", "trait d'orbite"):
                continue                             # RG-24 : un lien qui passe sur une pointe n'est pas un défaut
            if couv.get("quoi") != "bandeau d'angle complet":
                cachees[fi] += 1
                devinees[fi] += 1 if devine else 0
            else:
                sous_bandeau[fi] += 1
        for a, fi, fn, couv, devine in constats:
            q = couv.get("quoi")
            expl = None
            vues = fn - cachees[fi]
            n_vues = vues - sous_bandeau[fi]
            compte = (f"{n_vues} pointe{'s' if n_vues > 1 else ''} sur {fn} se voi{'en' if n_vues > 1 else ''}t"
                      + (f", {sous_bandeau[fi]} sous un angle complet, ce qui est voulu (RA-08)" if sous_bandeau[fi] else "")
                      + (f", {devinees[fi]} de plus se devine{'nt' if devinees[fi] > 1 else ''}" if devinees[fi] else ""))
            if q == "bandeau d'angle complet":
                expl = ("RA-08 : un angle complet peut recouvrir les sommets des formes, c'est voulu ; RA-06 : les formes s'arrêtent "
                        "au bord de son bandeau")
            elif q in ("lien", "trait d'orbite"):
                expl = ("RL-04, RS-02 bis : le lien passe par-dessus les étages plus bas que le sien ; il tient son axe (RG-08) et la "
                        "forme ne tourne pas (RG-15)")
            elif devine:
                expl = f"RG-24 précisée : {'ses deux côtés se voient' if devine > 1 else 'sa branche se voit'}, on la devine ({compte})"
            elif vues + devinees[fi] >= (fn + 1) // 2:
                expl = (f"RG-24 précisée : un satellite cache toujours plus ou moins un sommet ; la forme se reconnaît encore "
                        f"({compte})")
            elif any(abs((a - x + 180) % 360 - 180) < 1.0 for x in s.get("inevitables", ())):
                expl = s.get("raison_inevitables")
            ajouter("sommet", "RG-24", f"la pointe à {a:.0f}° de « {s['id']} » est cachée par {_nom(couv)}",
                    {"expl": {"sommet": expl}} if expl else None)

    # 12 : RG-21, RG-23 : chaque copie sur un emplacement de sa base ; les copies d'un groupe symétriques par rapport à l'axe vertical
    groupes = defaultdict(list)
    for t in textes:
        if t.get("base") is None:
            continue
        e = t["emplacement"]
        hors = min(abs((e - x + 180) % 360 - 180) for x in B.emplacements(t["base"])) > 0.5
        if hors or abs((t["centre"] - e + 180) % 360 - 180) > 0.5:
            ajouter("base", "RG-21", f"{_texte(t)} : posée à {t['centre']:.0f}°, hors des emplacements de sa base {t['base']}", t)
        groupes[t.get("groupe")].append(t)
    for gr, ts in groupes.items():
        angs = [t["emplacement"] for t in ts]
        if len(B.symetrique(angs)) != len(angs):
            ajouter("symetrie", "RG-23", f"{_texte(ts[0])} : ses copies ({', '.join(f'{x:.0f}°' for x in sorted(angs))}) ne sont pas "
                    "symétriques par rapport à l'axe vertical", ts[0])

    # 13 : RL-04 : un trait de 1 ou un bras de 2 que recouvre un trait d'orbite, un côté de polygone ou un lien, alors que rien d'autre
    # ne le cache et qu'il n'est pas repeint au-dessus
    bandes = [p for p in geo if p["t"] == "papier" and p.get("quoi") in ("lien", "trait d'orbite")]
    simples = [it for it in geo if it["t"] == "trait" and it.get("quoi") == "forme" and it.get("simple") and not it.get("dessus")]
    droits = [it for it in geo if it["t"] == "trait" and it["forme"] == "seg" and it.get("quoi") in ("trait d'orbite", "côté de polygone", "lien")]
    for f in simples:
        L = math.hypot(f["x2"] - f["x1"], f["y2"] - f["y1"])
        n = max(8, int(L))
        paralleles = [o for o in droits if abs((f["x2"] - f["x1"]) * (o["y2"] - o["y1"]) - (f["y2"] - f["y1"]) * (o["x2"] - o["x1"]))
                      < 0.03 * L * (math.hypot(o["x2"] - o["x1"], o["y2"] - o["y1"]) or 1)]
        siens = [r for r in repeints if r["id"] == f["id"]]
        cache, par, vue, suivi = 0, None, 0, 0
        axe = [p for p in bandes if abs((f["x2"] - f["x1"]) * (p["pts"][1][1] - p["pts"][0][1]) - (f["y2"] - f["y1"]) * (p["pts"][1][0] - p["pts"][0][0]))
               < 0.05 * L * math.dist(p["pts"][0], p["pts"][1])]
        for k in range(n + 1):
            x, y = f["x1"] + (f["x2"] - f["x1"]) * k / n, f["y1"] + (f["y2"] - f["y1"]) * k / n
            dessus = [p for p in bandes if p["ordre"] > f["ordre"] and G.couvre(p, x, y, 0.3)]
            droit = [o for o in paralleles if o["ordre"] > f["ordre"] and G.dist_point_segment(x, y, o["x1"], o["y1"], o["x2"], o["y2"]) < 1.2]
            if any(p["ordre"] > f["ordre"] and p.get("quoi") not in ("lien", "trait d'orbite") and G.couvre(p, x, y)
                   for p in vis.grille.get((int(math.floor(x / CELLULE)), int(math.floor(y / CELLULE))), ())):
                continue
            vue += 1
            if not dessus and not droit:
                continue
            if dessus and not droit and any(G.dist_point_segment(x, y, r["x1"], r["y1"], r["x2"], r["y2"]) < 0.8 for r in siens):
                continue
            cache += 1
            suivi += 1 if droit or any(p in axe for p in dessus) else 0
            par = (dessus or droit)[0]
        if suivi * L / n >= 6 or (cache * L / n >= 6 and cache >= 0.6 * vue):
            ajouter("cache-forme", "RL-04", f"le trait de « {f['id']} » (un 1 ou un 2) est caché sur {cache * L / n:.0f} unités par {_nom(par)}")

    # 14 : RG-29 : un cercle d'orbite posé sur un trait ou un côté d'une autre orbite
    for pl in (it for it in geo if it["t"] == "place"):
        vus_ = set()
        for s in droits:
            cle = str(s.get("groupe") or s.get("id") or "").split(":")
            if s.get("quoi") == "lien" or not any(c_.isdigit() and len(c_) > 6 for c_ in cle) or pl["orbite"] in cle:
                continue
            e = G.dist_point_segment(pl["cx"], pl["cy"], s["x1"], s["y1"], s["x2"], s["y2"])
            if s.get("quoi") == "côté de polygone" and not pl.get("vide"):
                continue                                  # contrôle 18
            if e < pl["r"] + 2 and _nom(s) not in vus_:
                vus_.add(_nom(s))
                ajouter("aligné", "RG-29", f"le cercle d'orbite « {pl['id']} » ({pl['critere']}) est posé sur un {_nom(s)} d'une autre orbite")
    # 18 : RG-29 (24 décembre) : un côté peut passer sous un cercle d'une autre orbite, mais ni par son centre (ou tout près), ni au ras de son bord ;
    # de même pour les satellites qui dépassent de ce cercle. On mesure la droite entière du côté, peinte ou cachée.
    lieux = [it for it in geo if it["t"] == "place" and not it.get("vide")]
    cotes_ = {}
    for s in (it for it in droits if it.get("quoi") == "côté de polygone"):
        cotes_.setdefault(str(s.get("groupe") or s.get("id")), []).append(s)
    for pl in lieux:
        cercles_ = [(pl["id"], pl["cx"], pl["cy"], pl["r"])]
        cercles_ += [(it["id"], it["cx"], it["cy"], it["r"]) for it in geo if it["t"] == "pose" and pl["id"] in it["dans"]
                     and math.hypot(it["cx"] - pl["cx"], it["cy"] - pl["cy"]) + it["r"] > pl["r"] + 1]
        for cle, morceaux in cotes_.items():
            if pl["orbite"] in cle.split(":"):
                continue
            bouts = [(s_["x1"], s_["y1"]) for s_ in morceaux] + [(s_["x2"], s_["y2"]) for s_ in morceaux]
            a_, b_ = max(((u, v) for u in bouts for v in bouts), key=lambda uv: math.hypot(uv[0][0] - uv[1][0], uv[0][1] - uv[1][1]))
            for i_, x_, y_, r_ in cercles_:
                e = G.dist_point_segment(x_, y_, *a_, *b_)
                if e < CENTRE_COTE * r_:
                    ajouter("centre", "RG-29", f"un côté d'une autre orbite passe à {e:.0f} du centre de « {i_} » (rayon {r_:.0f}) : il en semble un sommet")
                elif r_ - (SOUS_COTE if i_ == pl["id"] else SAT_COTE) < e < r_ + (BORD_COTE if i_ == pl["id"] else SAT_COTE):
                    ajouter("tangent", "RG-29", f"un côté d'une autre orbite passe à {abs(e - r_):.0f} du bord de « {i_} » : il semble tangent")
                elif e < r_ and i_ == pl["id"]:
                    pieds = [(x1, y1) for s_ in droits if s_.get("quoi") == "trait d'orbite" for x1, y1 in ((s_["x1"], s_["y1"]), (s_["x2"], s_["y2"]))
                             if abs(math.hypot(x1 - x_, y1 - y_) - r_) < 1.5]
                    if any(G.dist_point_segment(x1, y1, *a_, *b_) < ATTACHE_COTE for x1, y1 in pieds):
                        ajouter("sommet", "RG-29", f"un côté d'une autre orbite ressort de « {i_} » au pied de son trait : il en semble un sommet")
    # 15 : RL-04 : les deux traits d'une bande dans la paroi d'un anneau qui passe au-dessus d'elle
    anneaux_ = defaultdict(list)
    for it in geo:
        if it["t"] == "trait" and it["forme"] == "cercle" and it.get("quoi") == "bande" and not it.get("dessus"):
            anneaux_[it["id"]].append(it)
    for p in bandes:
        for i_ in {r["id"] for r in repeints if r.get("quoi") == "forme" and r["ordre"] > p["ordre"] and G.couvre(p, (r["x1"] + r["x2"]) / 2, (r["y1"] + r["y2"]) / 2, 0.0)}:
            if len(anneaux_.get(i_, ())) != 2:
                continue
            a_, b_ = sorted(anneaux_[i_], key=lambda c_: c_["r"])
            n_ = 0
            for s in droits:
                if s.get("id") != p["id"] or s["ordre"] < p["ordre"]:
                    continue
                for x, y, _ in G.echantillons(s, 1.0):
                    if a_["r"] + 2 < math.hypot(x - a_["cx"], y - a_["cy"]) < b_["r"] - 2 and vis.visible(x, y, s["ordre"]):
                        n_ += 1
            if n_ >= 3:
                ajouter("croisement", "RL-04", f"le tracé de la bande « {p['id']} » se voit encore dans la paroi de l'anneau « {i_} », qui passe au-dessus d'elle")

    # 16 : le centre d'un satellite est exactement sur le tracé de son cercle ; on mesure le tracé peint, pas le code du moteur
    traces_, mots_ = defaultdict(list), defaultdict(list)
    for it in geo:
        if it["t"] == "trait" and it["forme"] == "cercle" and it.get("quoi") in ("bande", "trait de l'étiquette"):
            traces_[it["id"]].append((it["cx"], it["cy"], it["r"]))
    for x in textes:
        if (x.get("quoi") == "annotation" or x.get("vide")) and x["hull"].get("forme") == "secteur":
            z = x["hull"]
            mots_[x["id"]].append((z["cx"], z["cy"], (z["r0"] + z["r1"]) / 2))
    poses = [it for it in geo if it["t"] == "pose"]
    for p in poses:
        tr_ = traces_.get(p["porteur"]) or mots_.get(p["porteur"])
        if not tr_:
            continue
        cx_, cy_ = tr_[0][0], tr_[0][1]
        rayon = (min(x[2] for x in tr_) + max(x[2] for x in tr_)) / 2
        e = abs(math.hypot(p["cx"] - cx_, p["cy"] - cy_) - rayon)
        if e > TOL_CENTRE:
            ajouter("décentré", "RS-06", f"le centre du satellite « {p['id']} » est à {e:.1f} du tracé de « {p['porteur']} »")
    # 17 : deux satellites qui se recouvrent
    for i, p in enumerate(poses):
        for q in poses[i + 1:]:
            if p["id"] in q["dans"] or q["id"] in p["dans"] or (p["porteur"] == q["porteur"] and p["id"] == q["id"]):
                continue
            e = p["r"] + q["r"] - math.hypot(p["cx"] - q["cx"], p["cy"] - q["cy"])
            if e > 1.0:
                ajouter("satellites", "RG-11 bis", f"les satellites « {p['id']} » et « {q['id']} » se recouvrent de {e:.0f}")

    # 8 : mots de cercle vide le long d'une forme
    formes = [it for it in geo if it["t"] == "trait" and it.get("quoi") == "forme" and it["forme"] == "seg"]
    for t in textes:
        if not t.get("vide") or len(t["boites"]) == 1:     # RG-18 vise des mots, pris pour un trait annoté : une lettre seule (RG-17) ne dessine pas de ligne
            continue
        z = t["hull"]
        a_mid = math.radians((z["a0"] + z["a1"]) / 2)
        tang = (math.sin(a_mid), math.cos(a_mid))           # direction tangente (repère SVG, y vers le bas)
        haut = z["r1"] - z["r0"]
        for s in formes:
            dx, dy = s["x2"] - s["x1"], s["y2"] - s["y1"]
            L = math.hypot(dx, dy) or 1
            cosang = abs((dx * tang[0] + dy * tang[1]) / L)
            if cosang < math.cos(math.radians(25)):
                continue
            pts = G.echantillons(s, 1.0)
            proches = [(x, y) for x, y, _ in pts if G.dist_zone(z, x, y) < haut]
            if len(proches) >= 3 and any(vis.visible(x, y, s["ordre"]) for x, y in proches):
                ajouter("parallele", "RG-18", f"{_texte(t)} : court le long d'un côté de forme, parallèle à lui ({_nom(s)})", t)
                break
    return lignes


def resume(lignes):
    """Les lignes sans explication, et celles qui en ont une."""
    sans = [l for l in lignes if not l[3]]
    avec = [l for l in lignes if l[3]]
    return sans, avec
