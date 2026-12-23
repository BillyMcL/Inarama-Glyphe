# -*- coding: utf-8 -*-
"""Les degrés en attente du barème : les lister, et poser un jour ceux du barème sans récrire aucun sort.

  python -B moteur_v3/outil_bareme.py lister donnees_v3/sorts/*.json
        la table : mot, valeur d'aujourd'hui, nombre de cercles, sorts
  python -B moteur_v3/outil_bareme.py nommer donnees_v3/sorts/*.json
        ajoute « mot » aux valeurs en attente qui ne le portent pas encore (le premier mot du cercle, ou « interaction »)
  python -B moteur_v3/outil_bareme.py appliquer bareme.json donnees_v3/sorts/*.json
        bareme.json : {"faiblesse": {"2": 3}, …} : le cercle en attente au mot « faiblesse », de valeur d'aujourd'hui 2, prend le degré 3.
        Un degré absent de la table reste en attente. Les valeurs déjà fixées ne sont jamais touchées.
"""
import collections
import glob
import json
import os
import sys

import tables as T


def cercles(x):
    """Tous les objets d'un glyphe qui portent une valeur."""
    if isinstance(x, dict):
        if isinstance(x.get("valeur"), dict):
            yield x
        for v in x.values():
            yield from cercles(v)
    elif isinstance(x, list):
        for v in x:
            yield from cercles(v)


def mot_de(c):
    return c["valeur"].get("mot") or ("interaction" if c.get("id", "").startswith("interaction") else (c.get("mots") or ["(sans mot)"])[0])


def grandeur(v):
    """La valeur d'aujourd'hui, en une chaîne : « 2 », « plein », « 3+3 », « — » s'il n'y en a pas."""
    if not isinstance(v, dict):
        return "—"
    if v.get("sorte") == "degre":
        return str(v["forme"])
    if v.get("sorte") == "nombre":
        return ("×" if v.get("operation") == "produit" else "+").join(map(str, v["formes"]))
    return v.get("sorte", "—")


def ecrire(chemin, g):
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, indent=1)
    os.replace(chemin + ".tmp", chemin)


def main(a):
    if not a or a[0] not in ("lister", "nommer", "appliquer"):
        print(__doc__)
        return 1
    table = json.load(open(a[1], encoding="utf-8")) if a[0] == "appliquer" else None
    table = {T.norm(m): d for m, d in table.items()} if table else {}
    fichiers = [f for motif in a[(2 if a[0] == "appliquer" else 1):] for f in sorted(glob.glob(motif))]
    vus, change = collections.defaultdict(list), 0
    for f in fichiers:
        g = json.load(open(f, encoding="utf-8"))
        touche = False
        for c in cercles([g.get("etages", []), g.get("sous_glyphes", [])]):
            v = c["valeur"]
            if v.get("sorte") != "attente":
                continue
            m, avant = mot_de(c), grandeur(v.get("ancienne"))
            if a[0] == "nommer" and "mot" not in v and m != "(sans mot)":
                v["mot"] = m
                touche = True
            if a[0] == "appliquer" and avant in table.get(T.norm(m), {}):
                n = table[T.norm(m)][avant]
                c["valeur"] = {"sorte": n, "nature": "degre"} if n in ("plein", "vide") else {"sorte": "degre", "forme": int(n)}
                touche = True
            else:
                vus[(m, avant)].append(os.path.basename(f)[:-5])
        if touche:
            change += 1
            ecrire(f, g)
    for (m, v), s in sorted(vus.items(), key=lambda x: (x[0][0] == "interaction", x[0])):
        print(f"{m:<16} {v:<8} {len(s):>4}  " + ", ".join(sorted(set(s)))[:150])
    print(f"{len(fichiers)} glyphes lus, {change} changés")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
