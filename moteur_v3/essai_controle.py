# -*- coding: utf-8 -*-
"""Essai du contrôle : les exemples passent, chaque glyphe faux est refusé pour ses seules fautes.

    python -B moteur_v3/essai_controle.py

Vérifie aussi que les tables recopiées de l'ancien moteur (VERBES, COMBOS) n'ont pas bougé : elles sont relues
dans les sources de `moteur/` sans importer ces modules (convert.py charge toutes les données à l'import).
"""
import ast
import glob
import json
import os
import sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import tables as T                       # noqa: E402
from controle import controler, passe, REFUS   # noqa: E402

DONNEES = os.path.join(T.DEPOT, "donnees_v3")

# Pour chaque glyphe faux : les règles citées par ses REFUS, avec leur nombre (rien de plus, rien de moins).
ATTENDU = {
    "faux_1_lexique.json": {"charte G-27, RP-04": 2},
    "faux_2_nombres.json": {"charte NB-06 (RF-04 ter)": 2, "RF-03": 2, "RD-01": 1, "RF-11": 1},
    "faux_3_symboles.json": {"RX-04": 1, "charte SY-23": 1},
    "faux_4_structures.json": {"RC-03": 1, "RS-14": 1},
    "faux_5_liens.json": {"format 2.8, RL-04": 1},
    "faux_6_clauses.json": {"format 2.11": 3, "format 2.11 (Q24)": 1},
}


def table_du_moteur(fichier, nom):
    """La valeur littérale d'une affectation « nom = {...} » dans un fichier de l'ancien moteur, sans l'importer."""
    arbre = ast.parse(open(os.path.join(T.DEPOT, "moteur", fichier), encoding="utf-8").read())
    for n in arbre.body:
        if isinstance(n, ast.Assign) and any(isinstance(c, ast.Name) and c.id == nom for c in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(nom)


def main():
    echecs = []
    if table_du_moteur("convert.py", "VERBS") != T.VERBES:
        echecs.append("tables.VERBES diffère de moteur/convert.py VERBS")
    if table_du_moteur("combos.py", "COMBOS") != T.COMBOS:
        echecs.append("tables.COMBOS diffère de moteur/combos.py COMBOS")
    print("Tables recopiées identiques à l'ancien moteur :", "non" if echecs else "oui")

    for f in sorted(glob.glob(os.path.join(DONNEES, "exemples", "*.json"))):
        cs = controler(json.load(open(f, encoding="utf-8")))
        ok = passe(cs)
        print(f"exemple {os.path.basename(f):<40} {'passe' if ok else 'REFUSÉ'}  ({len(cs)} constats non bloquants)" if ok
              else f"exemple {os.path.basename(f):<40} REFUSÉ")
        if not ok:
            echecs.append(f"{os.path.basename(f)} devrait passer : " + " ; ".join(str(c) for c in cs if c.niveau == REFUS))

    vus = set()
    for f in sorted(glob.glob(os.path.join(DONNEES, "faux", "*.json"))):
        nom = os.path.basename(f)
        vus.add(nom)
        cs = controler(json.load(open(f, encoding="utf-8")))
        obtenu = Counter(c.regle for c in cs if c.niveau == REFUS)
        attendu = Counter(ATTENDU.get(nom, {}))
        bon = obtenu == attendu
        print(f"faux    {nom:<40} {'refusé comme prévu' if bon else 'ÉCART'}  {dict(obtenu)}")
        if not bon:
            echecs.append(f"{nom} : attendu {dict(attendu)}, obtenu {dict(obtenu)}")
    for nom in set(ATTENDU) - vus:
        echecs.append(f"{nom} : fichier absent")

    print()
    print("ÉCHECS :" if echecs else "Tout est conforme.")
    for e in echecs:
        print("  -", e)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
