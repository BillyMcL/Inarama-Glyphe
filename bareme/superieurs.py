# -*- coding: utf-8 -*-
"""Partie 2, fin : un sort lancé plus haut, à côté d'un sort natif de ce niveau. Aucune conclusion : la paire et les deux montants."""
from commun import *
import fusion
RX = re.compile(r"\+(\d+)d(\d+)\b(.*)")
def dire(d, mod): return " + ".join(f"{n}d{f}" if f else str(n) for f, n in d) + (" + modificateur" if mod else "")
def des(t):
    mod = "modificateur" in t; t = re.sub(r"\+ ?modificateur.*", "", t); r = []
    for p in t.split("+"):
        m = re.fullmatch(r"\s*(\d+)d(\d+)\s*", p)
        if m: r.append([int(m[2]), int(m[1])])
        elif p.strip().isdigit(): r.append([0, int(p)])
        else: return None, mod
    return r, mod
def moy(d): return sum(n * (f + 1) / 2 if f else n for f, n in d)
def genre_rep(t):
    """Deux répétitions ne se comparent que si elles viennent de la même façon."""
    return "non" if t == "non" else "action du lanceur" if "action" in t and "lanceur" in t and "finit" not in t else "zone" if re.search("entre|zone|finit", t) else "autre"
def coups(dg):
    """Par fichier : le montant total infligé (ou rendu) dès le lancement, d'un seul coup ou répété."""
    out = collections.defaultdict(list)
    for x in dg:
        if x["concerne"] and x["cercle"] and des(x["des"])[0] and x["genre"] in ("blesse", "soigne"): out[x["fichier"], x["genre"], x["repete"] == "non", x["portee_du_lancer"]].append(x)
    return out
def paires(cl, dg):
    CO = coups(dg); crois = {}
    for c in cl:
        if c["grandit"] not in ("dégâts", "soin"): continue
        m = RX.match(c["combien"]); q = re.match(r"\+(\d+) points", c["combien"])
        if not m and not q: continue
        pas = 2 if "deux niveaux" in c["combien"] else 1
        for k in c["cercles"]: crois[k["fichier"], k["id"]] = ((int(m[2]), int(m[1])) if m else (0, int(q[1])), pas, "au choix" in c["combien"])
    def total(L, plus=0):
        d, mod, choix = [], False, False
        for x in L:
            e, md = des(x["des"]); mod |= md; q = {}
            for f, n in e: q[f] = q.get(f, 0) + n
            e = list(q.items())      # « 3d10 + 1d10 » : un seul montant, qui ne grandit qu'une fois
            for f, n in e:
                k = crois.get((x["fichier"], x["cercle"]))
                if k and k[0][0] == f and plus and not (k[2] and choix):
                    n += k[0][1] * (plus // k[1]); choix = True
                d.append([f, n])
        g = collections.OrderedDict()
        for f, n in d: g[f] = g.get(f, 0) + n
        return list(g.items()), mod
    T_ = {}
    for (f, g, seul, tot), L in CO.items():
        # le tour d'attente (une quantité) et les morts ramenés à 1 point de vie ne sont ni des coups ni des soins
        L = [x for x in L if x["critere_montant"] == "impact" and moy(des(x["des"])[0]) > 1]
        if not L: continue
        if L[0]["sort"] == "prismatic-spray": L = L[:1]      # un seul rayon par être, tiré au hasard
        if len({(x["touche_type"], x["éviter"]) for x in L}) > 1: continue
        T_[f, g, seul, tot] = L
    out, vus = [], set()
    for ka, A in T_.items():
        if not any((x["fichier"], x["cercle"]) in crois for x in A): continue
        a = A[0]
        for n in range(a["niveau"] + 1, 10):
            da, ma = total(A, n - a["niveau"])
            for kb, B in T_.items():
                b = B[0]
                if b["niveau"] != n or ka[1:] != kb[1:] or a["sort"] == b["sort"]: continue
                if (a["touche_type"], a["éviter"], a["silhouette"]) != (b["touche_type"], b["éviter"], b["silhouette"]): continue
                if genre_rep(a["repete"]) != genre_rep(b["repete"]) or genre_rep(a["repete"]) == "autre": continue
                db, mb = total(B); r = dict(niveau=n, sort_a=a["nom"], natif_a=a["niveau"], des_a=dire(da, ma), moyenne_a=moy(da), touche_a=a["touche"], nature_a=", ".join(dict.fromkeys(x["nature"] for x in A if x["nature"])), sort_b=b["nom"], des_b=dire(db, mb), moyenne_b=moy(db), touche_b=b["touche"], nature_b=", ".join(dict.fromkeys(x["nature"] for x in B if x["nature"])), éviter=a["éviter"], par_a=a["par"], par_b=b["par"], repete_a=a["repete"], repete_b=b["repete"], genre=a["genre"], touche_type=a["touche_type"])
                k = (n, a["sort"], r["des_a"], b["sort"], r["des_b"], a["repete"], b["repete"])
                if k not in vus: vus.add(k); out.append(r)
    return sorted(out, key=lambda r: (r["genre"], r["touche_type"], r["niveau"], r["sort_b"], r["sort_a"]))
if __name__ == "__main__":
    cl, dg, e = fusion.tout(); P = paires(cl, dg)
    print(len(P), collections.Counter((r["genre"], r["touche_type"], r["éviter"], r["repete_a"] == "non") for r in P))
    for r in P: print(r["niveau"], r["genre"][:2], r["sort_a"], r["natif_a"], r["des_a"], r["moyenne_a"], "[" + r["touche_a"] + "]", "|", r["sort_b"], r["des_b"], r["moyenne_b"], "[" + r["touche_b"] + "]", r["éviter"], r["par_a"], r["par_b"], r["repete_a"], "/", r["repete_b"])
