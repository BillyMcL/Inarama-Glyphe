# -*- coding: utf-8 -*-
"""Relève les numéros de règles existants, pour que le contrôle refuse un numéro inventé dans une clause « non écrite ».

    python -B moteur_v3/outil_numeros.py <regles_ecriture_en_vigueur.md> <charte_v2.md>

Écrit moteur_v3/numeros_de_regles.json : {"refonte": [...], "charte": [...], "sources": [...]}.
Les deux documents sont hors du dépôt (Claude outputs) : le fichier produit en est l'instantané daté.
"""
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
SUFFIXE = r"(?: (?:bis|ter))?"


def numeros_refonte(texte):
    # « **RG-11 [V]** », « | **RN-01 [V]** | », « **RF-04 bis [V]** »
    return sorted(set(m.group(1) for m in re.finditer(r"\*\*(R[A-Z]{1,2}-\d{2}" + SUFFIXE + r")\s*\[", texte)))


def numeros_charte(texte):
    nums = set(m.group(1) for m in re.finditer(r"^### ([A-Z]{1,3}-\d{2,3}" + SUFFIXE + r") ·", texte, re.M))
    nums |= {f"principe {m.group(1)}" for m in re.finditer(r"^### Principe (\d+) ·", texte, re.M)}
    return sorted(nums)


if __name__ == "__main__":
    regles, charte = sys.argv[1], sys.argv[2]
    out = {"refonte": numeros_refonte(open(regles, encoding="utf-8").read()),
           "charte": numeros_charte(open(charte, encoding="utf-8").read()),
           "sources": [os.path.basename(regles), os.path.basename(charte)]}
    json.dump(out, open(os.path.join(ICI, "numeros_de_regles.json"), "w", encoding="utf-8", newline="\n"),
              ensure_ascii=False, indent=0)
    print(len(out["refonte"]), "numéros de la refonte,", len(out["charte"]), "de la charte")
