# -*- coding: utf-8 -*-
"""Les bases de disposition (RG-21 à RG-23, décision de Baptiste du 22 décembre 2026).

Tout ce qui se pose autour d'un cercle se pose sur les emplacements d'une base, jamais à un angle quelconque :
  - la base b divise le cercle en 2b emplacements, le premier au nord ; la base 4 en donne huit (points cardinaux et
    diagonales), la base 3 six, la base 5 dix, la base 7 quatorze ;
  - les emplacements d'une base forment deux couches de b emplacements chacune : la première a un sommet au nord (les
    points cardinaux pour la base 4), la seconde est décalée d'un demi-pas (les diagonales) ;
  - toutes les bases sont symétriques par rapport à l'axe vertical (RG-04).
Ce module ne fait que de la géométrie d'angles ; le choix lui-même (ce qu'on pose, dans quel ordre) est dans dessin.py.
Angles « math » : 90 = nord, 0 = est.
"""
import math

ORDRE_BASES = (4, 3, 6, 5, 7, 8, 9, 10, 12, 14, 18)     # de la plus simple à la plus fine
TOL = 0.75                                              # un angle « est » sur un emplacement à 0,75° près


def ecart(a, b):
    return abs((a - b + 180) % 360 - 180)


def norm(a):
    a = a % 360
    return 0.0 if abs(a - 360) < 1e-9 else a


def emplacements(b):
    """Les 2b emplacements de la base b, du nord, dans le sens direct."""
    return [norm(90 + k * 180 / b) for k in range(2 * b)]


def couches(b):
    """Les deux couches de la base b : la première a un sommet au nord, la seconde est décalée d'un demi-pas."""
    return ([norm(90 + k * 360 / b) for k in range(b)], [norm(90 + 180 / b + k * 360 / b) for k in range(b)])


def sur(a, ens, tol=TOL):
    return any(ecart(a, e) < tol for e in ens)


def accrocher(a, b):
    """L'emplacement de la base b le plus proche de l'angle a, et l'écart."""
    e = min(emplacements(b), key=lambda x: ecart(a, x))
    return e, ecart(a, e)


def miroir(a):
    """Le symétrique d'un angle par rapport à l'axe vertical (RG-04)."""
    return norm(180 - a)


def bases_possibles(angles, ordre=ORDRE_BASES):
    """Les bases dont les emplacements portent tous ces angles."""
    return [b for b in ordre if all(sur(a, emplacements(b)) for a in angles)]


def symetrique(ens):
    """La plus grande partie d'un ensemble d'angles qui est symétrique par rapport à l'axe vertical."""
    ens = [norm(a) for a in ens]
    return [a for a in ens if sur(miroir(a), ens)]


def equilibre(ens):
    """Le reste de la somme des directions (0 : les copies s'équilibrent autour du centre)."""
    if not ens:
        return 0.0
    x = sum(math.cos(math.radians(a)) for a in ens)
    y = sum(math.sin(math.radians(a)) for a in ens)
    return math.hypot(x, y) / len(ens)


def paires_complets(b, n, est_ouest_dabord=False):
    """Les ensembles de paires d'emplacements opposés que n angles complets peuvent prendre sur la base b, dans l'ordre de
    préférence (RA-08 : un, nord et sud ; deux, nord, sud, est, ouest ; trois, tous les 60° ; RA-18 : avec une exception,
    la paire passe à l'est et à l'ouest). Chaque ensemble est symétrique par rapport à l'axe vertical quand c'est possible :
    une paire nord-sud ou est-ouest l'est seule ; les autres vont par deux, en miroir l'une de l'autre."""
    E = emplacements(b)
    verticale = (90.0, 270.0)
    horizontale = (0.0, 180.0) if sur(0.0, E) else None
    unites = [[verticale]] + ([[horizontale]] if horizontale else [])
    if est_ouest_dabord and horizontale:
        unites = [[horizontale], [verticale]]
    vus = set()
    couples, seules = [], []
    for e in sorted(E, key=lambda a: (ecart(a, 90), a)):
        if e >= 180 or sur(e, (0.0, 90.0)):
            continue
        p = (e, norm(e + 180))
        q = (miroir(e), norm(miroir(e) + 180))
        cle = tuple(sorted((round(p[0], 3), round(q[0], 3))))
        if cle in vus:
            continue
        vus.add(cle)
        if ecart(p[0], q[0]) < TOL or ecart(p[0], q[1]) < TOL:
            seules.append([p])
        else:
            couples.append([p, q])
            seules += [[p], [q]]
    # toutes les façons de faire n paires avec des unités symétriques (nord-sud, est-ouest, couples en miroir), puis,
    # en dernier recours, avec des paires seules (non symétriques)
    sym = unites + couples
    out = []

    def combiner(reste, i, acc):
        if reste == 0:
            out.append([p for u in acc for p in u])
            return
        for j in range(i, len(sym)):
            if len(sym[j]) <= reste:
                combiner(reste - len(sym[j]), j + 1, acc + [sym[j]])
    combiner(n, 0, [])
    if not out:
        tout = [u[0] for u in unites] + [p for c in couples for p in c]
        if len(tout) >= n:
            out.append(tout[:n])
    for s in seules:                          # dernier recours : une paire seule, hors symétrie
        if n == 1:
            out.append(s)
    return out
