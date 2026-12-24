# -*- coding: utf-8 -*-
"""Partie 1 : chaque cercle qui porte une valeur, une ligne. Sorties : releve_cercles.csv (point-virgule) et .json."""
from commun import *
import csv
def lignes():
    out = []
    for i, s, g in glyphes():
        noy = {}
        for o in G.parcourir(g):
            if o.genre == "medaillon": noy[o.id] = o.donnees["noyau"]["verbe"]
            if o.genre == "sous_glyphe": noy[o.id] = o.donnees["glyphe"]["noyau"]["verbe"]
            if o.genre not in ("cercle", "satellite"): continue
            d, v = o.donnees, o.donnees["valeur"]
            vb = [noy[p] for p in o.parents if p in noy]
            place = {"anneau": "pile", "ancrage": "pile (ancrage)", "orbite": "orbite", "satellite": "satellite", "anneau_complexe": "anneau de satellite complexe"}[o.place]
            if o.place == "anneau" and o.parents: place = "pile d'un médaillon ou d'une petite pile"
            if o.sous_glyphe: place += " (sous-glyphe)"
            p = o.porteur
            de = ""
            if p is not None:
                q = p.porteur if p.genre == "complexe" and p.porteur is not None else p
                de = f"{q.critere} « {q.id} »"
            out.append(dict(sort=g["sort"], forme=g["forme"], fichier=i, index=s, niveau=SRC[s]["level"], verbe=g["noyau"]["verbe"],
                verbe_du_medaillon=vb[-1] if vb else "", critere=o.critere, place=place, satellite_de=de, cercle=o.id,
                valeur=nombre(v), trace=trace(v), sorte=v["sorte"], nature="degré" if o.critere in ("impact", "interaction") and v["sorte"] != "bornes" and est_degre(v) else v.get("nature", "nombre" if v["sorte"] in ("nombre", "bornes") else ""),
                mots=" · ".join(d.get("mots") or []), unite=d.get("unite") or "", mesure=d.get("mesure") or "", symboles=symboles(d), angles=angles(d),
                compte=compte(o), en_attente="oui" if v["sorte"] == "attente" else ""))
    return out
if __name__ == "__main__":
    L = lignes()
    open(SORTIE + "/releve_cercles.json", "w", encoding="utf-8", newline="\n").write("[" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in L) + "]\n")
    with open(SORTIE + "/releve_cercles.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(L[0]), delimiter=";"); w.writeheader(); w.writerows(L)
    print(len(L), "cercles à valeur,", len({x["fichier"] for x in L}), "glyphes,", len({x["index"] for x in L}), "sorts")
    print(collections.Counter(x["compte"] for x in L)); print(collections.Counter(x["place"] for x in L)); print(collections.Counter(x["unite"] for x in L))
