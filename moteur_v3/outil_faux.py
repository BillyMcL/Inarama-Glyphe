# -*- coding: utf-8 -*-
"""Fabrique les glyphes faux de donnees_v3/faux/ à partir des exemples justes (une sorte de faute par glyphe).

    python -B moteur_v3/outil_faux.py
"""
import json, copy, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "donnees_v3")
def lire(n): return json.load(open(os.path.join(D, "exemples", n), encoding="utf-8"))
def ecrire(n, g, note):
    g = dict({"_faute": note}, **g)
    json.dump(g, open(os.path.join(D, "faux", n), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
def cercle(g, i):
    for e in g["etages"]:
        for c in e.get("cercles", []):
            if c.get("id") == i: return c
B = lire("blessure.json"); E = lire("ennemi_subconscient.json")

# 1. mots hors du lexique (et un mot provisoire de l'annexe B, admis mais listé)
g = copy.deepcopy(B); g["sort"] += " (faux : lexique)"
cercle(g, "impact")["mots"] = ["vampirisme"]
cercle(g, "localisation")["unite"] = "pieds"
cercle(g, "cible")["mots"] = ["humanoïde"]
ecrire("faux_1_lexique.json", g, "deux mots hors du lexique (« vampirisme », l'unité « pieds ») ; « humanoïde », absent mais admis par l'annexe B")

# 2. nombres mal tracés
g = copy.deepcopy(E); g["sort"] += " (faux : nombres)"
cercle(g, "ampleur")["valeur"]["formes"] = [9, 9, 9]
cercle(g, "blessure")["valeur"]["formes"] = [9, 5, 3, 2, 1, 1]
cercle(g, "localisation")["valeur"] = {"sorte": "nombre", "formes": [5, 1], "operation": "somme"}
cercle(g, "incantation")["valeur"] = {"sorte": "nombre", "formes": [7, 1], "operation": "somme"}
cercle(g, "effroi")["valeur"] = {"sorte": "degre", "forme": 6}
cercle(g, "duree")["valeur"]["formes"] = [1.5]
ecrire("faux_2_nombres.json", g, "trois fois la même forme ; six formes ; 6 tracé 5 + 1 ; 8 tracé 7 + 1 ; un degré 6 ; une virgule")

# 3. symboles
g = copy.deepcopy(B); g["sort"] += " (faux : symboles)"
cercle(g, "cible")["symboles"] = [{"element": "feu"}]
cercle(g, "impact")["symboles"] = [{"element": "glace"}, {"element": "feu"}]
ecrire("faux_3_symboles.json", g, "un symbole d'élément sur la Cible ; cinq symboles d'éléments sur l'Impact (Glace = 4, plus le feu)")

# 4. structures : satellite complexe à Noyau, sous-glyphe sans Noyau
g = copy.deepcopy(B); g["sort"] += " (faux : structures)"
cercle(g, "impact")["satellites"] = [{"type": "complexe", "id": "suite", "noyau": {"verbe": "créer"},
    "anneaux": [{"critere": "impact", "cercles": [{"id": "suite-impact", "valeur": {"sorte": "plein", "nature": "degre"}, "mots": ["vie"]}]}]}]
g["sous_glyphes"] = [{"id": "reserve", "lien": {"de": "impact", "mot": "réserve"},
    "glyphe": {"etages": [{"critere": "cible", "cercles": [{"id": "reserve-cible", "valeur": {"sorte": "barrieres", "formes": [2]}}]}]}}]
g["clauses"].append({"n": 9, "texte": "(essai) Une suite de l'Impact, et un sort tenu en réserve.", "devenir": "écrite", "cercles": ["suite", "suite-impact", "reserve", "reserve-cible"]})
ecrire("faux_4_structures.json", g, "un satellite complexe qui porte un Noyau ; un sous-glyphe sans Noyau")

# 5. lien vers rien
g = copy.deepcopy(B); g["sort"] += " (faux : liens)"
cercle(g, "impact")["satellites"] = [{"type": "simple", "id": "contre-qui", "critere": "cible", "valeur": {"sorte": "barrieres", "formes": [3]}, "mots": ["contre"]}]
g["liens"] = [{"de": "contre-qui", "vers": "fantome", "mot": "contre"}]
g["clauses"].append({"n": 9, "texte": "(essai) L'effet vaut envers un ennemi.", "devenir": "écrite", "cercles": ["contre-qui"]})
ecrire("faux_5_liens.json", g, "un lien dont le bout « vers » ne désigne aucun cercle")

# 6. clauses
g = copy.deepcopy(B); g["sort"] += " (faux : clauses)"
cl = g["clauses"]
cl[:] = [c for c in cl if c["n"] != 4]                      # la Durée n'est plus citée
for c in cl:
    if c["n"] == 8: del c["devenir"]; del c["regle"]          # clause sans devenir
    if c["n"] == 5: c["regle"] = "RN-01"                     # écrite ET non écrite
    if c["n"] == 6: del c["regle"]                           # non écrite sans numéro
ecrire("faux_6_clauses.json", g, "une clause sans devenir ; une clause à deux devenirs ; une clause non écrite sans numéro de règle ; un cercle (la Durée) qu'aucune clause ne cite")
print("ok")
