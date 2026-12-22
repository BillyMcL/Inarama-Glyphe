# -*- coding: utf-8 -*-
"""Tables fixes du nouveau moteur (refonte de l'écriture, 21 décembre 2026).

Les deux tables tirées de l'ancien moteur (VERBES, COMBOS) y sont RECOPIÉES sans changement, pour ne pas importer
`moteur/convert.py` (qui charge toutes les données des jeux à l'import). `essai_controle.py` vérifie qu'elles restent
identiques aux originaux. Le reste vient du document de règles (préfixe R) et de la charte v2 (sans préfixe).
"""
import json
import os
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)

# ---------------------------------------------------------------- écriture des mots
def norm(mot):
    """Même normalisation que l'ancien moteur (convert.norm) : majuscules, sans accents, sans apostrophe ni tiret."""
    return "".join(c for c in unicodedata.normalize("NFD", str(mot).upper())
                   if unicodedata.category(c) != "Mn").replace("'", "").replace("-", "")


# ---------------------------------------------------------------- le lexique fermé (RP-04, charte G-27)
LEXIQUE = frozenset(json.load(open(os.path.join(DEPOT, "donnees", "lexique_1001.json"), encoding="utf-8")))

# Annexe B du document de règles : mots ABSENTS du lexique, admis pour l'essai mais listés à part.
PROVISOIRES_ABSENTS = {norm(m): m for m in ("côté", "largeur", "humanoïde", "résolution", "tissu",
                                             "tout", "pure", "astrale", "ordinaire")}      # les quatre derniers : annexe F bis (23 décembre)
# Annexe B : mots AU LEXIQUE, mais dont l'emploi est un choix provisoire (« à choisir »), listés à part eux aussi.
PROVISOIRES_A_CHOISIR = {
    norm("sursaut"): "sursaut (le mot de la résistance, à choisir)",
    norm("réserve"): "réserve (le mot du lien d'un sort stocké, à choisir)",
}
# « sens · psyché » (le mot de l'ancrage d'un sens) : listé à part quand les deux mots sont sur le même cercle.
ANCRAGE_SENS = (norm("sens"), norm("psyché"))


# ---------------------------------------------------------------- les critères (charte G-13 : ordre canonique)
CRITERES = ["cible", "forme", "ampleur", "durée", "localisation", "condition", "impact", "quantité",
            "composante", "interaction", "cosmétique"]
CRITERE_DE = {norm(c): c for c in CRITERES}      # « duree », « DURÉE »… → « durée »


# ---------------------------------------------------------------- les formes premières (RF-01, RD-01)
FORMES_PREMIERES = (1, 2, 3, 4, 5, 7, 9)
NOMS_DES_FORMES = {1: "trait", 2: "croix", 3: "triangle", 4: "carré", 5: "pentagone", 7: "heptagone", 9: "nonagone"}


# ---------------------------------------------------------------- les mots à place fixe
MOTS_D_ANGLE = {norm(m): m for m in ("fois", "assuré", "imparable", "plafond", "plancher", "ajout")}   # RA-11 à RA-15, RF-10
MOTS_DE_LIEN = {norm(m): m for m in ("contre", "choix", "hasard")}                                    # RL-08 à RL-10
MESURES = {norm(m): m for m in ("diamètre", "côté", "longueur", "distance", "hauteur")}                        # RC-13, RC-15, RC-16
PLACES_D_INDICATION = ("nord", "sud", "est", "ouest", "diagonales", "agrandir")                        # Q22 (accepté)
FACES = {norm("lumineux"): "lumineux", norm("ténébreux"): "ténébreux"}                                # RX-05, RX-06


# ---------------------------------------------------------------- les verbes d'Arcane (recopié de moteur/convert.py, VERBS)
VERBES = {("existence", False): "Créer", ("existence", True): "Détruire", ("nature", False): "Transformer", ("nature", True): "Préserver",
          ("visibilite", False): "Révéler", ("visibilite", True): "Dissimuler", ("mouvement", False): "Déplacer", ("mouvement", True): "Ancrer",
          ("relation", False): "Lier", ("relation", True): "Séparer", ("intensite", False): "Amplifier", ("intensite", True): "Réduire",
          ("force", False): "Attirer", ("force", True): "Repousser", ("flux", False): "Absorber", ("flux", True): "Émettre",
          ("qualite", False): "Purifier", ("qualite", True): "Corrompre", ("identite", False): "Fusionner", ("identite", True): "Scinder",
          ("trame", False): "Invoquer", ("trame", True): "Bannir", ("ordre", False): "Stabiliser", ("ordre", True): "Déstabiliser"}
VERBE_DE = {norm(v): (cle, negatif) for (cle, negatif), v in VERBES.items()}       # « détruire » → ("existence", True)


def verbe(nom):
    """(clé du pictogramme, verbe négatif ?) ; None si le verbe n'est pas l'un des 24 verbes d'Arcane."""
    return VERBE_DE.get(norm(nom))


# ---------------------------------------------------------------- les combinaisons (recopié de moteur/combos.py, COMBOS)
COMBOS = {
 "Feu": (4,0,0,0), "Éclair": (3,1,0,0), "Magnétisme": (3,0,1,0), "Vapeur ardente": (3,0,0,1), "Foudre": (2,2,0,0),
 "Verre": (2,1,1,0), "Orage": (2,1,0,1), "Obsidienne": (2,0,2,0), "Bronze": (2,0,1,1), "Geyser": (2,0,0,2),
 "Plasma": (1,3,0,0), "Fumée noire": (1,2,1,0), "Ammoniac": (1,2,0,1), "Acier": (1,1,2,0), "Énergie pure": (1,1,1,1),
 "Acide sulfurique": (1,1,0,2), "Lave": (1,0,3,0), "Sel gemme": (1,0,2,1), "Sang": (1,0,1,2), "Eau thermale": (1,0,0,3),
 "Air": (0,4,0,0), "Poussière": (0,3,1,0), "Brume": (0,3,0,1), "Sable": (0,2,2,0), "Pollen": (0,2,1,1),
 "Tempête": (0,2,0,2), "Roche": (0,1,3,0), "Bois": (0,1,2,1), "Glace": (0,1,1,2), "Chlore gazeux": (0,1,0,3),
 "Terre": (0,0,4,0), "Boue": (0,0,3,1), "Plante": (0,0,2,2), "Mercure": (0,0,1,3), "Eau": (0,0,0,4),
}
ELEMENTS = ("feu", "air", "terre", "eau")


def symboles_primaires(element):
    """Liste des symboles primaires d'un élément ou d'une combinaison, dans l'ordre de l'ancien moteur (feu, air, terre,
    eau : charte SY-07). Le nom d'un des quatre éléments donne UN symbole (comme l'ancien moteur pour le mot seul) ;
    le nom d'une autre combinaison donne ses quatre symboles. None si le nom est inconnu."""
    n = norm(element)
    for e in ELEMENTS:
        if n == norm(e):
            return [e]
    for nom, (f, a, t, e) in COMBOS.items():
        if norm(nom) == n:
            return ["feu"] * f + ["air"] * a + ["terre"] * t + ["eau"] * e
    return None


# ---------------------------------------------------------------- les numéros de règles (pour les clauses « non écrite »)
_NUMEROS = os.path.join(ICI, "numeros_de_regles.json")
NUMEROS_DE_REGLES = json.load(open(_NUMEROS, encoding="utf-8")) if os.path.exists(_NUMEROS) else {"refonte": [], "charte": []}
