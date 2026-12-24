# -*- coding: utf-8 -*-
"""Partie 3 : les paires de sorts natifs (même verbe, même mot d'Impact principal), cercle par cercle.
L'Interaction n'est pas comparée : elle porte la valeur d'aujourd'hui, tirée du niveau."""
from commun import *
import itertools
class N:
    def __init__(s, o):
        s.o, s.c, s.f = o, o.critere or o.genre, []
        # l'incantation ne se compare qu'à une incantation, la matière qu'à une matière (RC-29)
        s.k = s.c + (" (incantation)" if s.c == "composante" and "incantation" in (o.donnees.get("mots") or []) else "")
def arbre(g):
    """Racines (cercles de la pile et des orbites) ; enfants : satellites et contenu des conteneurs."""
    ob = [o for o in G.parcourir(g) if o.critere != "interaction"]
    n = {id(o.donnees): N(o) for o in ob}; par = {o.id: n[id(o.donnees)] for o in ob}; r = []
    for o in ob:
        x = n[id(o.donnees)]
        if o.parents and o.parents[-1] in par and par[o.parents[-1]] is not x and not (o.place == "satellite" and o.porteur is not None and o.porteur.genre != "complexe"): p = par[o.parents[-1]]
        elif o.porteur is not None: p = n[id(o.porteur.donnees)]
        else: p = None
        (p.f if p else r).append(x)
    return r
def sig(x):
    o = x.o; d = o.donnees
    if o.genre in ("cercle", "satellite"):
        v = d["valeur"]
        return (str(nombre(v)), est_degre(v) if o.critere == "impact" and v["sorte"] != "bornes" else "", tuple(sorted(d.get("mots") or [])), d.get("unite"), d.get("mesure"), symboles(d), angles(d))
    return (o.genre, (d.get("noyau") or {}).get("verbe"))
def taille(x): return (1 if x.o.genre in ("cercle", "satellite") else 0) + sum(map(taille, x.f))
memo = {}
def ecart(a, b):
    k = (id(a), id(b))
    if k not in memo:
        c, l = apparier(a.f, b.f)
        if sig(a) != sig(b): c, l = c + 1, [(a, b)] + l
        memo[k] = (c, l)
    return memo[k]
def apparier(A, B):
    tot, l = 0, []
    for c in dict.fromkeys(x.k for x in A + B):
        a, b = [x for x in A if x.k == c], [x for x in B if x.k == c]
        inv = len(a) > len(b)
        if inv: a, b = b, a
        @__import__("functools").lru_cache(None)
        def f(i, pris):
            if i == len(a): return sum(taille(y) for j, y in enumerate(b) if not pris >> j & 1), ()
            m = f(i + 1, pris); best = (m[0] + taille(a[i]), ((i, None),) + m[1])
            for j in range(len(b)):
                if not pris >> j & 1:
                    e = ecart(b[j], a[i])[0] if inv else ecart(a[i], b[j])[0]
                    m = f(i + 1, pris | 1 << j)
                    if e + m[0] <= best[0]: best = (e + m[0], ((i, j),) + m[1])
            return best
        t, ch = f(0, 0); tot += t; vus = set()
        for i, j in ch:
            if j is None: l.append((None, a[i]) if inv else (a[i], None)); continue
            vus.add(j); l += ecart(b[j], a[i])[1] if inv else ecart(a[i], b[j])[1]
        for j, y in enumerate(b):
            if j not in vus: l.append((y, None) if inv else (None, y))
    return tot, l
def principal(g):
    for o in G.parcourir(g):
        if o.critere == "impact" and o.genre == "cercle" and o.sous_glyphe is None:
            m = o.donnees.get("mots") or []
            return m[0] if m else "(sans mot)", o
    return None, None
def dire(x):
    if x is None: return "—"
    o = x.o
    t = decrire(o) if o.genre in ("cercle", "satellite") else o.genre.replace("_", " ")
    return t + (f" (avec {taille(x) - (o.genre in ('cercle', 'satellite'))} cercle(s) attaché(s))" if x.f else "")
def ou(x):
    o = x.o; p = o.porteur
    if p is not None and p.genre == "complexe": p = p.porteur
    return x.c.capitalize() + (f", satellite de {p.critere.capitalize()}" if p is not None else "")
def ligne(p):
    a, b = p
    # un cercle propre différent : ses satellites sont comparés à part ; un cercle absent : tout ce qu'il porte manque aussi
    if a is not None and b is not None:
        return dict(ou=ou(a), critere=a.c, id_a=a.o.id, id_b=b.o.id, a=decrire(a.o) if a.o.genre in ("cercle", "satellite") else a.o.donnees.get("noyau", {}).get("verbe", ""), b=decrire(b.o) if b.o.genre in ("cercle", "satellite") else b.o.donnees.get("noyau", {}).get("verbe", ""), n=1)
    x = a or b
    return dict(ou=ou(x), critere=x.c, id_a=a.o.id if a else None, id_b=b.o.id if b else None, a=dire(a), b=dire(b), n=max(1, taille(x)))
if __name__ == "__main__":
    fam = collections.defaultdict(list); tous = collections.defaultdict(list)
    for i, s, g in glyphes():
        m, o = principal(g); x = (i, s, g, arbre(g), m)
        tous[g["noyau"]["verbe"]].append(x)
        if m: fam[g["noyau"]["verbe"], m].append(x)
    def comparer(L, garde):
        best = {}
        for x, y in itertools.combinations(L, 2):
            if x[1] == y[1] or not garde(x, y): continue
            c, l = apparier(x[3], y[3])
            k = tuple(sorted((x[1], y[1])))
            d = [ligne(p) for p in l]
            li = len(x[2].get("liens") or []) != len(y[2].get("liens") or [])
            r = dict(a=x[0], b=y[0], nom_a=x[2]["sort"], nom_b=y[2]["sort"], forme_a=x[2]["forme"], forme_b=y[2]["forme"], niveau_a=SRC[x[1]]["level"], niveau_b=SRC[y[1]]["level"],
                     ecart=c, ecart_hors_apparence=sum(q["n"] for q in d if q["critere"] != "cosmétique" and not (q["critere"] == "composante" and "incantation" not in q["a"] + q["b"])), liens_differents=li, differences=d)
            best.setdefault(k, []).append(r)
        return best
    out = []
    for (v, m), L in sorted(fam.items()):
        b = comparer(L, lambda x, y: True)
        if len({x[1] for x in L}) > 1:
            out.append(dict(verbe=v, mot=m, sorts=[dict(fichier=x[0], nom=x[2]["sort"], forme=x[2]["forme"], niveau=SRC[x[1]]["level"], cercles={}) for x in L], paires=[min(r, key=lambda q: (q["ecart"], q["ecart_hors_apparence"])) for r in b.values()]))
    autres = []
    for v, L in tous.items():
        for r in comparer(L, lambda x, y: x[4] != y[4]).values(): autres += [q for q in r if q["ecart"] == 1]
    json.dump(dict(familles=out, autre_mot=autres), open(SORTIE + "/paires.json", "w", encoding="utf-8"), ensure_ascii=False)
    P = [p for f in out for p in f["paires"]]
    print(len(out), "familles,", len({x["fichier"].split("__")[0] for f in out for x in f["sorts"]}), "sorts,", len(P), "paires de sorts")
    print("écarts", sorted(collections.Counter(p["ecart"] for p in P).items())); print("hors apparence", sorted(collections.Counter(p["ecart_hors_apparence"] for p in P).items())[:8])
    for p in P:
        if p["ecart"] <= 1 or p["ecart_hors_apparence"] <= 1: print(p["a"], p["niveau_a"], p["b"], p["niveau_b"], p["ecart"], p["ecart_hors_apparence"], p["liens_differents"], [(d["ou"], d["a"], d["b"]) for d in p["differences"]])
    print("autre mot"); 
    for p in autres: print(p["a"], p["niveau_a"], p["b"], p["niveau_b"], [(d["ou"], d["a"], d["b"]) for d in p["differences"]])
