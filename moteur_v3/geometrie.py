# -*- coding: utf-8 -*-
"""La géométrie de l'écriture et des tracés, pour placer sans chevauchement et pour le contrôle du dessin.

L'encombrement d'une syllabe d'Alde se lit sur son vrai tracé (alde.a1_syll de l'ancien moteur, appelé) : on échantillonne
ses chemins, on ajoute la demi-épaisseur du trait, on applique le biais de l'écriture (skewX(-14)). Le résultat est une boîte
dans le repère du texte (x le long de la ligne, y vers le bas ; la ligne de base est y = 0, le haut des lettres est en y < 0),
avant la mise à l'échelle par la taille d'écriture « ak ».
"""
import math
import re
from functools import lru_cache

import alde_v3 as AL

ALW = 34
BIAIS = math.tan(math.radians(-14))      # skewX(-14) : x' = x + tan(-14°) · y
DECALE_X = -ALW / 2 + 4                   # translate(-ALW/2 + 4, ·) avant le biais (comme gen_glyphs.label_alde)
DEMI_TRAIT = 3.5                          # .alde .s : stroke-width 7

_NOMBRE = r"-?\d+(?:\.\d+)?"


def _points_chemin(d):
    """Points d'un chemin SVG (M, L, C, Q absolus), échantillonnés."""
    jetons = re.findall(r"[MLCQ]|" + _NOMBRE, d)
    pts, i, cur, cmd = [], 0, (0.0, 0.0), None
    while i < len(jetons):
        t = jetons[i]
        if t in "MLCQ":
            cmd = t
            i += 1
            continue
        if cmd in ("M", "L"):
            p = (float(jetons[i]), float(jetons[i + 1]))
            i += 2
            if cmd == "L":
                for k in range(1, 9):
                    pts.append((cur[0] + (p[0] - cur[0]) * k / 8, cur[1] + (p[1] - cur[1]) * k / 8))
            else:
                pts.append(p)
            cur = p
        elif cmd == "C":
            c1 = (float(jetons[i]), float(jetons[i + 1])); c2 = (float(jetons[i + 2]), float(jetons[i + 3]))
            p = (float(jetons[i + 4]), float(jetons[i + 5])); i += 6
            for k in range(1, 17):
                s = k / 16
                pts.append(tuple((1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * b + 3 * (1 - s) * s ** 2 * c + s ** 3 * e
                                 for a, b, c, e in zip(cur, c1, c2, p)))
            cur = p
        elif cmd == "Q":
            c1 = (float(jetons[i]), float(jetons[i + 1])); p = (float(jetons[i + 2]), float(jetons[i + 3])); i += 4
            for k in range(1, 13):
                s = k / 12
                pts.append(tuple((1 - s) ** 2 * a + 2 * (1 - s) * s * b + s ** 2 * e for a, b, e in zip(cur, c1, p)))
            cur = p
        else:
            i += 1
    return pts


def points_syllabe_brut(svg):
    """(points du trait, rayon autour de chaque point) d'un dessin de syllabe, dans le repère local de l'alphabet."""
    out = []
    # les groupes déplacés : <g transform="translate(a,b)"> … </g>
    pos = 0
    pile = [(0.0, 0.0)]
    for m in re.finditer(r'<g transform="translate\((' + _NOMBRE + r'),(' + _NOMBRE + r')\)">|</g>|<path d="([^"]+)"|<circle cx="(' + _NOMBRE + r')" cy="(' + _NOMBRE + r')" r="(' + _NOMBRE + r')"', svg):
        if m.group(0).startswith("<g"):
            dx, dy = float(m.group(1)), float(m.group(2))
            pile.append((pile[-1][0] + dx, pile[-1][1] + dy))
        elif m.group(0) == "</g>":
            pile.pop()
        elif m.group(3):
            ox, oy = pile[-1]
            out += [((x + ox, y + oy), DEMI_TRAIT) for x, y in _points_chemin(m.group(3))]
        else:
            ox, oy = pile[-1]
            out.append(((float(m.group(4)) + ox, float(m.group(5)) + oy), float(m.group(6))))
    return out


def biaiser(x, y, dy=0.0):
    """Du repère de l'alphabet au repère du texte (avant l'échelle) : translate(DECALE_X, dy) puis skewX(-14)."""
    # l'ordre SVG « translate(...) skewX(...) » applique d'abord le biais au point, puis la translation
    return x + BIAIS * y + DECALE_X, y + dy


@lru_cache(maxsize=None)
def boite_syllabe(cons, voy, longue):
    """Boîte (x0, y0, x1, y1) d'une syllabe dans le repère du texte, avant l'échelle, demi-épaisseur comprise."""
    pts = points_syllabe_brut(AL.dessin_syllabe(cons, voy, longue))
    xs, ys = [], []
    for (x, y), r in pts:
        X, Y = biaiser(x, y)
        xs += [X - r, X + r]; ys += [Y - r, Y + r]
    return min(xs), min(ys), max(xs), max(ys)


@lru_cache(maxsize=None)
def points_syllabe(cons, voy, longue):
    """Points du tracé d'une syllabe dans le repère du texte (avant l'échelle), avec leur rayon (demi-épaisseur)."""
    return tuple((biaiser(x, y), r) for (x, y), r in points_syllabe_brut(AL.dessin_syllabe(cons, voy, longue)))


def toutes_les_syllabes():
    cons = [None] + list("pbfvmtdnkglrsyw") + ["kh", "dh", "gh", "ng"]
    voys = [None] + list("aeiou")
    out = []
    for c in cons:
        for v in voys:
            if c is None and v is None:
                continue
            for lg in ((False, True) if v == "e" else (False,)):
                out.append((c, v, lg))
    return out


@lru_cache(maxsize=None)
def hauteur_ecriture():
    """(haut, bas) de l'écriture : le y le plus haut (négatif) et le plus bas de tous les signes, marques comprises (RG-13)."""
    hs = [boite_syllabe(*s) for s in toutes_les_syllabes()]
    return min(h[1] for h in hs), max(h[3] for h in hs)


@lru_cache(maxsize=None)
def largeur_max():
    hs = [boite_syllabe(*s) for s in toutes_les_syllabes()]
    return min(h[0] for h in hs), max(h[2] for h in hs)


# ======================================================================== géométrie plane
def rot(px, py, deg):
    a = math.radians(deg)
    return px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)


def boite_monde(x0, y0, x1, y1, tx, ty, deg, ak, dy=0.0):
    """Les quatre coins d'une boîte du repère du texte (déplacée de dy), mise à l'échelle ak, tournée de deg, posée en (tx, ty)."""
    out = []
    for X, Y in ((x0, y0 + dy), (x1, y0 + dy), (x1, y1 + dy), (x0, y1 + dy)):
        rx, ry = rot(X * ak, Y * ak, deg)
        out.append((tx + rx, ty + ry))
    return out


def dans_poly(px, py, poly):
    """Le point est-il dans le polygone convexe ou non (règle du pair-impair) ?"""
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / ((y2 - y1) or 1e-12) + x1:
            c = not c
    return c


def dist_point_segment(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def dist_point_poly(px, py, poly):
    """Distance d'un point au bord d'un polygone (0 s'il est dedans)."""
    if dans_poly(px, py, poly):
        return 0.0
    return min(dist_point_segment(px, py, *poly[i], *poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def polys_se_touchent(a, b, marge=0.0):
    """Deux polygones convexes se touchent-ils (à la marge près) ? Axes séparateurs, puis distance des sommets."""
    for poly in (a, b):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            L = math.hypot(nx, ny) or 1
            nx, ny = nx / L, ny / L
            pa = [px * nx + py * ny for px, py in a]
            pb = [px * nx + py * ny for px, py in b]
            if max(pa) + marge < min(pb) or max(pb) + marge < min(pa):
                return False
    return True


if __name__ == "__main__":
    h = hauteur_ecriture()
    print("hauteur de l'écriture (repère du texte, avant l'échelle) :", h, "soit", h[1] - h[0])
    print("largeur :", largeur_max())
    for s in [("p", "a", False), ("kh", "e", True), (None, "i", False), ("s", None, False)]:
        print(s, boite_syllabe(*s))


# ======================================================================== zones et échantillons (placement et contrôle du dessin)
def pt_math(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def dist_secteur(sec, x, y):
    """Distance d'un point à une couronne angulaire {cx, cy, r0, r1, a0, a1} (angles « math », a1 > a0) ; 0 dedans."""
    cx, cy, r0, r1, a0, a1 = sec["cx"], sec["cy"], sec["r0"], sec["r1"], sec["a0"], sec["a1"]
    dx, dy = x - cx, cy - y
    rho = math.hypot(dx, dy)
    th = math.degrees(math.atan2(dy, dx))
    t = a0 + ((th - a0) % 360)
    if t <= a1 or a1 - a0 >= 360:
        return max(0.0, r0 - rho, rho - r1)
    p0, q0 = pt_math(cx, cy, r0, a0), pt_math(cx, cy, r1, a0)
    p1, q1 = pt_math(cx, cy, r0, a1), pt_math(cx, cy, r1, a1)
    return min(dist_point_segment(x, y, *p0, *q0), dist_point_segment(x, y, *p1, *q1))


def dist_zone(z, x, y):
    """Distance d'un point à une zone : couronne angulaire, polygone, disque."""
    if z["forme"] == "secteur":
        return dist_secteur(z, x, y)
    if z["forme"] == "poly":
        return dist_point_poly(x, y, z["pts"])
    if z["forme"] == "disque":
        return max(0.0, math.hypot(x - z["cx"], y - z["cy"]) - z["r"])
    raise ValueError(z["forme"])


def boite_zone(z):
    """(x0, y0, x1, y1) d'une zone."""
    if z["forme"] == "secteur":
        pts = [pt_math(z["cx"], z["cy"], r, a) for r in (z["r0"], z["r1"])
               for a in [z["a0"] + (z["a1"] - z["a0"]) * k / 8 for k in range(9)]]
    elif z["forme"] == "poly":
        pts = z["pts"]
    else:
        return z["cx"] - z["r"], z["cy"] - z["r"], z["cx"] + z["r"], z["cy"] + z["r"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def points_zone(z, pas=1.5):
    """Points qui couvrent une zone (bord et intérieur)."""
    out = []
    if z["forme"] == "secteur":
        cx, cy, r0, r1, a0, a1 = z["cx"], z["cy"], z["r0"], z["r1"], z["a0"], z["a1"]
        nr = max(1, int((r1 - r0) / pas) + 1)
        for i in range(nr + 1):
            r = r0 + (r1 - r0) * i / nr
            na = max(1, int(max(r, 1) * math.radians(a1 - a0) / pas) + 1)
            for j in range(na + 1):
                out.append(pt_math(cx, cy, r, a0 + (a1 - a0) * j / na))
        return out
    if z["forme"] == "disque":
        cx, cy, r = z["cx"], z["cy"], z["r"]
        n = max(8, int(2 * math.pi * r / pas))
        out = [pt_math(cx, cy, r, 360 * k / n) for k in range(n)]
        k = pas
        while k < r:
            n = max(6, int(2 * math.pi * k / pas))
            out += [pt_math(cx, cy, k, 360 * j / n) for j in range(n)]
            k += pas
        out.append((cx, cy))
        return out
    pts = z["pts"]
    for i in range(len(pts)):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % len(pts)]
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / pas))
        out += [(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n) for k in range(n)]
    x0, y0, x1, y1 = boite_zone(z)
    y = y0 + pas
    while y < y1:
        x = x0 + pas
        while x < x1:
            if dans_poly(x, y, pts):
                out.append((x, y))
            x += pas
        y += pas
    return out


def dans_trous(a, trous):
    a = a % 360
    return any(t0 <= a <= t1 or t0 <= a + 360 <= t1 for t0, t1 in trous)


def echantillons(it, pas=1.0):
    """Points (x, y, rayon) d'un objet du dessin : un tracé (avec sa demi-épaisseur), une tache, une zone de texte, un papier."""
    f = it.get("forme")
    ep = it.get("ep", 0.0)
    out = []
    if it["t"] in ("trait",):
        if f == "seg":
            x1, y1, x2, y2 = it["x1"], it["y1"], it["x2"], it["y2"]
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) / pas))
            return [(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n, ep) for k in range(n + 1)]
        if f in ("cercle", "arc"):
            cx, cy, r = it["cx"], it["cy"], it["r"]
            a0, a1 = (0.0, 360.0) if f == "cercle" else (it["a0"], it["a1"])
            n = max(4, int(r * math.radians(a1 - a0) / pas))
            trous = it.get("trous", ())
            for k in range(n + 1):
                a = a0 + (a1 - a0) * k / n
                if trous and dans_trous(a, trous):
                    continue
                x, y = pt_math(cx, cy, r, a)
                out.append((x, y, ep))
            return out
    if it["t"] == "tache":
        return [(it["cx"], it["cy"], it["r"])]
    if it["t"] == "texte":
        return [(x, y, 0.0) for x, y in points_zone(it["hull"], pas)]
    if it["t"] == "papier":
        if f == "disque":
            return [(it["cx"], it["cy"], it["r"])]
        return [(x, y, 0.0) for x, y in points_zone({"forme": "poly", "pts": it["pts"]}, pas)]
    return out


def couvre(p, x, y, marge=0.0):
    """Le papier p couvre-t-il le point (x, y) ? (marge > 0 : il faut être dedans d'au moins la marge)"""
    if p["forme"] == "disque":
        return math.hypot(x - p["cx"], y - p["cy"]) <= p["r"] - marge
    if not dans_poly(x, y, p["pts"]):
        return False
    return marge <= 0 or dist_point_poly_bord(x, y, p["pts"]) >= marge


def dist_point_poly_bord(px, py, poly):
    return min(dist_point_segment(px, py, *poly[i], *poly[(i + 1) % len(poly)]) for i in range(len(poly)))
