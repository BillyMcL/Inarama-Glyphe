# -*- coding: utf-8 -*-
"""Les tracés de base du nouveau moteur, repris de l'ancien SANS CHANGEMENT (étape 0, partie 3).

Recopiés (pour ne pas importer des modules qui construisent des glyphes ou lisent toutes les données à l'import) :
  form            ← moteur/spells.py, form()          le 1, le 2, les polygones, selon la polarité ; une copie s'inverse
  pt, poly, line  ← moteur/gen_glyphs.py
  strokes         ← moteur/gen_glyphs.py, strokes()   pour mesurer le tracé qu'un satellite cache (S-14, S-16)
  sat_radius      ← moteur/gen_glyphs.py, sat_radius()
  CSS             ← moteur/site.py (classes des glyphes), mis dans chaque image pour qu'elle s'ouvre sans outil
Appelés tels quels :
  symbol, element ← moteur/gen_glyphs.py              symboles d'élément et de face
  picto           ← moteur/build_picto.py              le pictogramme d'un verbe, orienté selon sa polarité
"""
import math
import os
import sys

import tables as T

sys.path.insert(0, os.path.join(T.DEPOT, "moteur"))
import build_picto as BP              # noqa: E402  (construit une page en mémoire à l'import, sans rien écrire)
import gen_glyphs as GG               # noqa: E402  (construit ses glyphes de démonstration à l'import, sans rien écrire)

R0, GAP, BAND, SBAND = 34, 24, 16, 10      # rayon du Noyau, couronne, encart double paroi, encart d'un satellite (gen_glyphs)


# ---------------- recopié de moteur/gen_glyphs.py ----------------
def pt(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), -r * math.sin(a))


def f(x):
    return f"{x:.2f}"


def poly(r, n, rot):
    pts = [pt(r, rot + 360 * k / n) for k in range(n)]
    return '<polygon points="%s" class="ink-s"/>' % " ".join(f"{f(x)},{f(y)}" for x, y in pts)


def line(r, rot):
    (x1, y1), (x2, y2) = pt(r, rot), pt(r, rot + 180)
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" class="ink-s"/>'


def value(r, spec):
    """recopié de gen_glyphs.value, sans le cas « sym » (les symboles sont des satellites ici)"""
    out = []
    for kind, arg, rot in spec:
        if kind == "line":
            out.append(line(r, rot))
        elif kind == "cross":
            out.append(line(r, rot)); out.append(line(r, rot + 90))
        elif kind == "poly":
            out.append(poly(r, arg, rot))
        elif kind == "full":
            pass                                   # plein : le cercle tracé, sans forme
    return "".join(out)


def strokes(r, spec):
    """segments d'une valeur tracée au rayon r"""
    segs = []
    for kind, arg, rot in spec:
        if kind == "line": segs.append((pt(r, rot), pt(r, rot + 180)))
        elif kind == "cross":
            segs += [(pt(r, rot), pt(r, rot + 180)), (pt(r, rot + 90), pt(r, rot + 270))]
        elif kind == "poly":
            P = [pt(r, rot + 360 * k / arg) for k in range(arg)]
            segs += [(P[k], P[(k + 1) % arg]) for k in range(arg)]
    return segs


def dense(spec):
    return len([t for t in spec if t[0] == "poly" and t[1] >= 7]) >= 2


def sat_radius(spec, opts=None):
    r = min(28, 10 + 7 * max(0, len([t for t in spec if t[0] != "full"]) - 1) + (10 if dense(spec) else 0))
    if opts and opts.get("crit"): r = max(r, 13)
    if opts and opts.get("kids"): r = max(r, 19)
    return r


# ---------------- recopié de moteur/spells.py ----------------
PRIM = {1: "line", 2: "cross", 3: 3, 4: 4, 5: 5, 7: 7, 9: 9}
POS = {"up": True, "down": False}
def form(p, pol, k=0):
    """p : valeur primitive ; pol : "up" (Hodolin, positif) ou "down" (Galombar, négatif) ; k : indice de copie"""
    pos = POS[pol] ^ (k % 2 == 1)          # une seconde copie prend l'orientation opposée
    if p == 1: return ("line", 0, 90 if pos else 0)          # vertical / horizontal
    if p == 2: return ("cross", 0, 0 if pos else 45)         # + / ×
    if p == 4: return ("poly", 4, 45 if pos else 0)          # carré / losange
    return ("poly", p, 90 if pos else 270)                   # pointe en haut / en bas


def spec_de(formes, pol):
    """Les formes écrites par l'auteur, dans son ordre ; l'indice de copie compte les formes déjà tracées (comme spells.val)."""
    spec, vus = [], {}
    for p in formes:
        spec.append(form(p, pol, vus.get(p, 0)))
        vus[p] = vus.get(p, 0) + 1
    return spec


# ---------------- appelés ----------------
def symbole(nom, r):
    """élément (feu, air, terre, eau) ou face (lumineux, tenebreux) : gen_glyphs.symbol"""
    return GG.symbol({"ténébreux": "tenebreux"}.get(nom, nom), r)


def picto(cle, negatif):
    return BP.picto(cle, negatif)


CSS = """
:root { --paper:#F3F5F2; --ink:#1D2327; }
.ink-s { fill:none; stroke:var(--ink); stroke-width:1.4; } .ink-f { fill:var(--ink); stroke:none; } .paper-f { fill:var(--paper); }
.el { fill:none; stroke:var(--ink); stroke-width:1.7; stroke-linecap:round; stroke-linejoin:round; }
.pk .p { fill:none; stroke:var(--ink); stroke-width:5; stroke-linecap:round; stroke-linejoin:round; } .pk .pf { fill:var(--ink); }
.alde .s { fill:none; stroke:var(--ink); stroke-width:6.125; stroke-linecap:round; stroke-linejoin:round; } .alde .f { fill:var(--ink); }
.ink-t { fill:none; stroke:var(--ink); stroke-width:0.9; }
"""
