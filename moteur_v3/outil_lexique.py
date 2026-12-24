# -*- coding: utf-8 -*-
"""Les mots qui attendent la refonte du lexique : les lister, puis poser le mot exact sans récrire aucun sort (RC-30, charte LX-08).

  python -B moteur_v3/outil_lexique.py lister donnees_v3/sorts/*.json [--json]
        les mots approchés (mot exact attendu, mot écrit en attendant), les mots absents des clauses en « manque »,
        les Conditions qui ne valent qu'au lancement (RC-25), avec les sorts de chacun
  python -B moteur_v3/outil_lexique.py remplacer table.json donnees_v3/sorts/*.json
        table.json : {"soufre": "SOUFRE", "cire d'abeille": ["CIRE", "ABEILLE"], …} : partout où un mot approché attend « soufre »,
        les mots écrits en attendant laissent la place au mot du nouveau lexique. Un mot absent de la table ne change rien.
        Un mot approché marqué « reste » demeure à côté du mot exact (« graine », pour une graine de légumineuse).
        Les mots des clauses en « manque » ne sont que listés : leur cercle reste à écrire.
"""
import collections
import glob
import json
import os
import sys

import tables as T


def cercles(x):
    if isinstance(x, dict):
        if isinstance(x.get("valeur"), dict):
            yield x
        for v in x.values():
            yield from cercles(v)
    elif isinstance(x, list):
        for v in x:
            yield from cercles(v)


def ecrire(chemin, g):
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, indent=1)
    os.replace(chemin + ".tmp", chemin)


def relever(fichiers):
    """{"approches": {(exact, mots): [glyphes]}, "absents": {mot: [glyphes]}, "au_lancement": {mots: [glyphes]}}"""
    r = {k: collections.defaultdict(list) for k in ("approches", "absents", "au_lancement")}
    for f in fichiers:
        g, nom = json.load(open(f, encoding="utf-8")), os.path.basename(f)[:-5]
        for c in cercles([g.get("etages", []), g.get("sous_glyphes", [])]):
            for a in c.get("approches", []):
                r["approches"][(a["exact"], " · ".join(a["mots"]))].append(nom)
            if c.get("au_lancement"):
                r["au_lancement"][" · ".join(c["au_lancement"])].append(nom)
        for c in g.get("clauses", []):
            for m in c.get("absents", []):
                r["absents"][m].append(nom)
    return r


def remplacer(g, table):
    n = 0
    for c in cercles([g.get("etages", []), g.get("sous_glyphes", [])]):
        approches = c.get("approches", [])
        poses = [(a, table[T.norm(a["exact"])]) for a in approches if T.norm(a["exact"]) in table]
        if not poses:
            continue
        # un mot écrit reste s'il est encore vrai à côté du mot exact, ou s'il sert aussi à une chose qui attend toujours son mot
        gardes = {m for a, _ in poses if a.get("reste") for m in a["mots"]} | {m for a in approches if T.norm(a["exact"]) not in table for m in a["mots"]}
        partent = {m for a, _ in poses for m in a["mots"]} - gardes
        mots = []
        for m in c["mots"]:                       # chaque mot exact prend la place du premier mot qui le disait ; plusieurs peuvent venir d'un seul
            neufs = [x for a, neuf in poses if min(a["mots"], key=c["mots"].index) == m for x in neuf]
            mots += [x for x in ([] if m in partent else [m]) + neufs if x not in mots]
        c["mots"] = mots
        n += len(poses)
        c["approches"] = [a for a in approches if T.norm(a["exact"]) not in table]
        if not c["approches"]:
            del c["approches"]
    return n


def main(a):
    if not a or a[0] not in ("lister", "remplacer"):
        print(__doc__)
        return 1
    fichiers = [f for motif in a[(2 if a[0] == "remplacer" else 1):] if motif != "--json" for f in sorted(glob.glob(motif))]
    if a[0] == "lister":
        r = relever(fichiers)
        if "--json" in a:
            print(json.dumps({k: [[*(x if isinstance(x, tuple) else (x,)), sorted(set(s))] for x, s in sorted(v.items())] for k, v in r.items()}, ensure_ascii=False, indent=1))
            return 0
        for titre, k in (("Mots approchés (mot exact <- mot écrit)", "approches"), ("Mots absents (clauses en manque)", "absents"), ("Conditions au lancement seulement", "au_lancement")):
            print(f"== {titre} : {len(r[k])}")
            for x, s in sorted(r[k].items()):
                sorts = sorted({y.split("__")[0] for y in s})
                print(f"  {' <- '.join(x) if isinstance(x, tuple) else x:<48} {len(sorts):>3}  {', '.join(sorts)[:140]}")
        print(f"{len(fichiers)} glyphes lus")
        return 0
    table = {T.norm(m): (v if isinstance(v, list) else [v]) for m, v in json.load(open(a[1], encoding="utf-8")).items()}
    change = 0
    for f in fichiers:
        g = json.load(open(f, encoding="utf-8"))
        n = remplacer(g, table)
        if n:
            change += 1
            ecrire(f, g)
    print(f"{len(fichiers)} glyphes lus, {change} changés")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
