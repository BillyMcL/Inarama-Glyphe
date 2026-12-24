# -*- coding: utf-8 -*-
"""Lecture des glyphes et de la source pour le relevé du barème (étape 1). Ne modifie aucun sort.
Le dépôt se donne par la variable DEPOT, sinon c'est le dossier au-dessus de celui des scripts."""
import sys, os, json, glob, collections, re
ICI = os.path.dirname(os.path.abspath(__file__))
C = os.environ.get("DEPOT") or os.path.dirname(ICI)
sys.path.insert(0, C + "/moteur_v3"); sys.dont_write_bytecode = True
import glyphe as G, tables as T
SRC = {s["index"]: s for s in json.load(open(C + "/donnees/srd/spells.json", encoding="utf-8"))}
SORTIE = os.environ.get("SORTIE") or ICI + "/sorties"

def glyphes():
    for f in sorted(glob.glob(C + "/donnees_v3/sorts/*.json")):
        i = os.path.basename(f)[:-5]
        yield i, i.split("__")[0], json.load(open(f, encoding="utf-8"))

def nombre(v):
    """La valeur : un entier, « plein », « vide », « 3 à 9 » pour des bornes, None si rien n'est écrit."""
    if not v: return None
    s = v["sorte"]
    if s in ("plein", "vide"): return s
    if s in ("degre", "silhouette"): return v["forme"]
    if s == "nombre": return G.valeur_d_un_nombre(v)
    if s == "barrieres": return v["formes"] if isinstance(v["formes"], str) else sum(v["formes"])
    if s == "bornes": return f"{nombre(v['plancher'])} à {nombre(v['plafond'])}"
    if s == "attente": return nombre(v.get("ancienne"))
    return s

def trace(v):
    """Le tracé : « 7 + 5 », « 9 × 5 », « 7 × 3 + 2 »…"""
    if not v: return ""
    s = v["sorte"]
    if s == "attente": return trace(v.get("ancienne"))
    if s == "bornes": return trace(v["plancher"]) + " à " + trace(v["plafond"])
    if s in ("nombre", "barrieres") and isinstance(v["formes"], list):
        f = list(v["formes"]); op = " × " if v.get("operation") == "produit" else " + "
        e = v.get("exception")
        if e:
            f.remove(e["forme"])
            c = op.join(map(str, f))
            return f"{c} + {e['forme']}" if T.norm(e["mot"]) == "AJOUT" else f"({c}) × {e['forme']}"
        return op.join(map(str, f))
    return str(nombre(v))

def symboles(d):
    return " ".join("[" + (s.get("face") or s["element"]) + (" · " + s["maniere"] if s.get("maniere") else "") + "]" for s in d.get("symboles") or [])

def angles(d):
    return ", ".join(a["mot"] for a in d.get("angles") or [])

def est_degre(v):
    if v["sorte"] == "attente":
        return est_degre(v["ancienne"]) if v.get("ancienne") else True
    return v["sorte"] == "degre" or v.get("nature") == "degre"

UN = {"secondes", "minutes", "heures", "jours", "semaines", "mois", "ans", "années", "siècles", "instants", "heure", "jour"}
def compte(o):
    """Ce que la valeur compte, quand le format le dit."""
    d, c, v = o.donnees, o.critere, o.donnees["valeur"]
    u = d.get("unite")
    if c == "cible": return "barrières franchies"
    if v["sorte"] == "silhouette": return "silhouette"
    if c == "interaction": return "Interaction (en attente)" if v["sorte"] == "attente" else "Interaction"
    if c == "impact" and v["sorte"] != "bornes" and est_degre(v): return "degré"
    if c == "durée": return "durée"
    if c == "localisation": return "distance"
    if c == "ampleur": return "mesure : " + d["mesure"] if d.get("mesure") else "étendue"
    if c == "quantité": return "quantité"
    if c == "condition": return "nombre de conditions"
    if c == "forme": return "proportion"
    if c == "composante": return "durée d'incantation" if "incantation" in (d.get("mots") or []) else "prix ou quantité de matière"
    if c == "cosmétique": return "nombre d'apparences"
    if c == "impact": return "mesure en " + u if u else "nombre (le format ne dit pas : montant ou quantité)"
    return "non dit"

def decrire(o):
    """Un cercle en une ligne."""
    d = o.donnees; v = d.get("valeur") or {}
    m = " · ".join((d.get("mots") or []) + ([d["mesure"]] if d.get("mesure") else []) + ([d["unite"]] if d.get("unite") else []))
    t = str(nombre(v)); tr = trace(v)
    return " ".join(x for x in [t if t == tr else f"{t} ({tr})", "« " + m + " »" if m else "", symboles(d), "(" + angles(d) + ")" if d.get("angles") else ""] if x)
