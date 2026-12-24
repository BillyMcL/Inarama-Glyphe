# -*- coding: utf-8 -*-
"""Réunit les lectures (clauses, dégâts et soins, exemples de degrés), contrôle les ids et ajoute ce que porte le glyphe."""
from commun import *
OB = {i: ({o.id: o for o in G.parcourir(g)}, g) for i, s, g in glyphes()}
def lire(n): return json.load(open(f"{ICI}/lectures/{n}.json", encoding="utf-8"))
def moyenne(t):
    """Moyenne des dés d'un texte « 8d6 », « 4d8 + 15 », « 6d6 + 5d8 » ; None si le texte porte autre chose que des dés et des nombres."""
    if not re.fullmatch(r"[\d\sd+×x]+(\+ ?modificateur.*)?", t): return None
    s = 0
    for p in re.split(r"\+", t.split("+ modificateur")[0].split("+modificateur")[0]):
        p = p.strip()
        if not p: continue
        m = re.fullmatch(r"(\d+)d(\d+)", p)
        if m: s += int(m[1]) * (int(m[2]) + 1) / 2
        elif p.isdigit(): s += int(p)
        else: return None
    return s
def tout():
    err = []; L = lire("listes")
    cl = lire("sortie_clauses1") + lire("sortie_clauses2"); dg = lire("sortie_degats1") + lire("sortie_degats2") + lire("sortie_degats3")
    for nom, X, att in (("clauses", cl, L["up"]), ("dégâts", dg, L["dm"])):
        if {x["sort"] for x in X} != set(att): err.append((nom, "couverture", set(att) ^ {x["sort"] for x in X}))
    for x in cl:
        x["niveau"] = SRC[x["sort"]]["level"]; x["nom"] = next(g["sort"] for i, (o, g) in OB.items() if i.split("__")[0] == x["sort"])
        for c in x["cercles"]:
            o = OB.get(c["fichier"], ({}, 0))[0].get(c["id"])
            if o is None: err.append(("clauses", c)); continue
            c["critere"] = o.critere; c["sat"] = o.porteur.critere if o.porteur is not None else ""; c["dit"] = decrire(o)
    for x in dg:
        x["niveau"] = SRC[x["sort"]]["level"]; x["nom"] = next(g["sort"] for i, (o, g) in OB.items() if i.split("__")[0] == x["sort"])
        if not x["concerne"]: continue
        ob, g = OB.get(x["fichier"], ({}, None))
        if g is None or x["fichier"].split("__")[0] != x["sort"]: err.append(("fichier", x)); continue
        x["forme"] = g["forme"]; x["verbe"] = g["noyau"]["verbe"]; x["moyenne"] = moyenne(x["des"])
        S = SRC[x["sort"]]; x["duree_source"] = S["duration"]; x["concentration"] = S["concentration"]
        if x["cercle"]:
            o = ob.get(x["cercle"])
            if o is None: err.append(("cercle", x["fichier"], x["cercle"])); continue
            x["montant"] = nombre(o.donnees["valeur"]); x["dit"] = decrire(o); x["critere_montant"] = o.critere; x["angles"] = angles(o.donnees)
        f = [o for o in ob.values() if o.critere == "forme" and o.place != "satellite" and o.genre == "cercle"]
        x["silhouette"] = str(nombre(f[0].donnees["valeur"])) if f else ""
        a = [o for o in ob.values() if o.critere == "ampleur" and o.genre == "cercle" and not o.parents]
        x["ampleur"] = decrire(a[0]) if a else ""
    return cl, dg, err
if __name__ == "__main__":
    cl, dg, err = tout(); print("erreurs", err)
    json.dump(cl, open(SORTIE + "/clauses_superieures.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    D = [x for x in dg if x["concerne"]]; json.dump(dg, open(SORTIE + "/degats_et_soins.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(cl), len(D), len({x["sort"] for x in D}), collections.Counter(x["genre"] for x in D), collections.Counter(x["éviter"] for x in D))
    print("ÉCARTS"); 
    for x in D:
        m, v = x["moyenne"], x.get("montant")
        if m is None or not isinstance(v, int) or abs(m - v) > 0.5: print(x["niveau"], x["fichier"], x["des"], m, "|", x.get("dit"), "|", x["note"][:130])
    print("ANGLES")
    for x in D:
        a = x.get("angles", "")
        if (x["éviter"] == "moitié") != ("assuré" in a) or (x["éviter"] == "rien") != ("imparable" in a) and x["genre"] == "blesse": print(x["fichier"], x["cercle"], x["éviter"], x["par"], a, "|", x["note"][:90])
    print("NON", [(x["sort"], x["pourquoi"][:60]) for x in dg if not x["concerne"]])
