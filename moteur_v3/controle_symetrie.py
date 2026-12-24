# -*- coding: utf-8 -*-
"""Le contrôle de symétrie et de taille (demandé par l'utilisateur le 24 décembre 2026) : il mesure un glyphe déjà dessiné.

    python -B controle_symetrie.py glyphe.json…

Chaque orbite (RG-07, RG-10) : ses cercles sont tous à la même distance (à partir de trois), son polygone est régulier, les cercles
de taille semblable se font face en miroir, celui qui est seul de sa taille est sur l'axe vertical, une paire se fait face.
Chaque cercle (RG-28) : sa taille, ce qui l'a fixée, et sa part de vide : la part de sa surface qu'il perdrait s'il n'avait que la
taille que demandent ses formes, ses angles et ses mots.
Le centre des satellites (RS-06) est contrôlé par controle_dessin.py (contrôle 16), sur le dessin peint."""
import json, math, sys
import dessin as D

TOL_D, TOL_A = 0.5, 0.5
FAMILLES = [                 # (début de la raison, famille), dans l'ordre où on les cherche
    ("RS-06 : ses formes", "formes"), ("RG-28 : les pointes", "formes"), ("RA-05", "angles"), ("RG-12", "mots"), ("RG-25", "mots"),
    ("RG-13", "mots"), ("RS-06, RG-26", "mots et formes"), ("agrandi au dessin", "mots"), ("couronne", "couronne"), ("sans forme", "couronne"),
    ("cercle vide", "couronne"), ("taille de référence", "couronne"), ("RG-27", "mots"), ("RA-02", "angles"), ("RG-18", "mots"),
    ("ses côtés", "formes"), ("RG-24", "formes sous un satellite"), ("RL-04", "lien"), ("RG-07 : ses satellites", "satellites"),
    ("RG-04", "miroir"), ("RG-10", "miroir"), ("RS-02 bis", "satellites"), ("RG-03", "satellites"), ("RG-11", "satellites"),
    ("RS-06", "satellites"), ("RT-03 bis", "satellites"), ("RG-28", "satellites")]
HORS = ("satellites", "lien", "miroir")          # ni les formes ni les mots


def famille(raison):
    return next((f for d, f in FAMILLES if raison.startswith(d)), "autre")


def toutes(m):
    vues, out = set(), []
    def va(p):
        if id(p) in vues:
            return
        vues.add(id(p))
        out.append(p)
        for q in p.toutes_les_piles():
            va(q)
        for sg, q in p.sous_glyphes:
            va(q)
    va(m.pile)
    return out


def axe_pris(p, o, axe):
    """RG-09 bis : l'axe (0 : est-ouest, 90 : nord-sud) est-il pris pour la paire o ? Il l'est quand, à l'un de ses deux bouts, le cercle de la
    paire tomberait sur le trait d'une autre orbite (ou l'inverse), sur un sous-glyphe, ou sur l'arrivée du trait de la pile."""
    larg = max(math.degrees(math.asin(min(1.0, ((x.r_pile if isinstance(x, D.Pile) else x.r_formes + x.r_bande) + 6) / max(d, 1.0))))
               for x, d in zip(o["membres"], o["dists"]))
    autres = [(y, larg) for o2 in p.orbites if o2 is not o and "angles" in o2 for y in o2["angles"]]
    if p.sous_glyphes:
        autres.append((90, larg))
    if p.arrivee is not None:
        autres.append((p.arrivee, larg))
    return any(D.ecart(b, y) < l for b in (axe, axe + 180) for y, l in autres)


def orbites(m):
    """Les défauts d'orbite : (pile, étage, règle, texte)."""
    out = []
    for p in toutes(m):
        for o in p.orbites:
            if "angles" not in o:
                continue
            a, d, n = o["angles"], o["dists"], len(o["angles"])
            qui = [getattr(x, "id", "?") for x in o["membres"]]
            t = [x.r_pile if isinstance(x, D.Pile) else x.r_formes + x.r_bande for x in o["membres"]]
            dire = lambda r, s: out.append((p.id or "glyphe", o["critere"], r, s))
            if n == 2 and abs(D.ecart(a[0], a[1]) - 180) > TOL_A:
                # RG-09 bis (24 décembre) : une paire dont l'est-ouest et le nord-sud sont pris va sur les diagonales, en miroir
                if not (D.ecart(a[0], 180 - a[1]) < TOL_A and axe_pris(p, o, 0) and axe_pris(p, o, 90)):
                    dire("RG-07 paire", f"{qui[0]} et {qui[1]} ne se font pas face ({a[0]:.0f}° et {a[1]:.0f}°)")
            for o2 in p.orbites:
                # RG-09 bis (24 décembre) : deux orbites sur un même rayon : leurs traits vers l'ancrage se confondraient
                if o2 is not o and "angles" in o2 and p.orbites.index(o2) < p.orbites.index(o):
                    for i, x in enumerate(a):
                        if any(D.ecart(x, y) < 3 for y in o2["angles"]):
                            dire("RG-09 bis axe", f"{qui[i]} est sur le même axe que l'orbite {o2['critere']} ({x:.0f}°)")
            if n == 2 and D.ecart(a[0], 90) > 1 and D.ecart(a[0], 270) > 1 and abs(d[0] - d[1]) > TOL_D:
                dire("RG-10 distance", f"{qui} à {d[0]:.0f} et {d[1]:.0f}")
            if n >= 3:
                if max(d) - min(d) > TOL_D:
                    dire("RG-10 distance", f"de {min(d):.0f} à {max(d):.0f}")
                s = sorted(x % 360 for x in a)
                if any(abs((s[(i + 1) % n] - s[i]) % 360 - 360 / n) > TOL_A for i in range(n)):
                    dire("RG-10 polygone", "polygone irrégulier")
            if n >= 2:
                for i in range(n):
                    if D.ecart(a[i], 90) < 1 or D.ecart(a[i], 270) < 1:
                        continue
                    j = next((j for j in range(n) if j != i and D.ecart(a[j], 180 - a[i]) < 1), None)
                    if j is None and n >= 3:
                        dire("RG-07 miroir", f"{qui[i]} n'a pas de vis-à-vis")
                    elif j is not None and i < j and max(t[i], t[j]) > D.SEMBLABLE * min(t[i], t[j]) + 0.5:
                        dire("RG-07 tailles", f"{qui[i]} ({t[i]:.0f}) face à {qui[j]} ({t[j]:.0f})")
    return out


def cercles(m):
    """Pour chaque cercle : id, place, rayon intérieur, rayon que demandent ses formes et ses mots, part de vide, famille et raison."""
    out = []
    def besoin(c):
        if c.vide:
            return c.pile.rayon_pour_texte(c, 0.0)
        s = "satellite" if c.place == "satellite" else "orbite"
        r = max(c.rayon_formes_lisible(s), c.rayon_etoile(), c.rayon_angles()) + c.retrait()
        return max(r, c.pile.rayon_pour_texte(c, 0.0))
    def un(c, r, base):
        b = max(besoin(c), base)
        raison = c.tailles[-1][1] if c.tailles else "?"
        out.append({"id": c.id, "place": c.place, "r": round(r, 1), "besoin": round(min(b, r), 1),
                    "vide": round(max(0.0, 1 - (b / r) ** 2) if r > 0 else 0.0, 3), "famille": famille(raison), "raison": raison})
        for s in c.satellites:
            if not isinstance(s, D.Pile):
                un(s, s.r_base, 0.0)
    for p in toutes(m):
        prec = p.r0 or 0.0
        for a in p.anneaux:
            c = a.get("cercle")
            if c is None:
                continue
            gap = 8.0 if c.vide or (not c.val.spec and not c.etiquette) else (D.TR.GAP if p.principal or p.r0 == D.TR.R0 else D.GAP_SOUS)
            un(c, a["rin"], prec + gap if prec else 0.0)
            prec = max(a["rout"], a["rext_texte"])
        for o in p.orbites:
            for x in o["membres"]:
                if not isinstance(x, D.Pile):
                    un(x, x.r_formes, 0.0)
    return out


def mesurer(m):
    x0, y0, x1, y1 = m.boite
    return {"largeur": round(x1 - x0 + 24), "hauteur": round(y1 - y0 + 24), "orbites": orbites(m), "cercles": cercles(m)}


if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = mesurer(D.dessiner(json.load(open(f, encoding="utf-8")), avec_moteur=True)[3])
        print(f"== {f} : {r['largeur']} × {r['hauteur']}")
        for o in r["orbites"]:
            print("  orbite", *o, sep=" | ")
        for c in sorted(r["cercles"], key=lambda c: -c["r"]):
            print(f"  {c['r']:7.1f} (besoin {c['besoin']:6.1f}, vide {c['vide']:.0%}) {c['place']:9} {c['id']} : {c['raison'][:130]}")
