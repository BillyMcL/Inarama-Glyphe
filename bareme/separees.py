# -*- coding: utf-8 -*-
"""Met au propre les paires que l'écriture sépare (lues par un relecteur) et recompte leurs cercles différents."""
from paires import *
X = json.load(open(ICI + "/lectures/separees_lues.json", encoding="utf-8"))
GL = {i: (s, g, arbre(g)) for i, s, g in glyphes()}; NOM = {s: g["sort"] for s, g, _ in GL.values()}
M = {"5": "1,5 m", "10": "3 m", "20": "6 m", "60": "18 m", "120": "36 m", "150": "45 m"}
def propre(t):
    t = re.sub(r"(Formes homologues comparées par la fonction de comparer\.py( \([^)]*\))?\.|Total lu dans la commande ;[^.]*\.)\s*", "", t)
    for i in sorted(NOM, key=len, reverse=True): t = re.sub(r"(?<![\w-])" + re.escape(i) + r"(?:__[\w-]+)?(?![\w-])", NOM[i], t)
    t = re.sub(r"(\d+) pieds", lambda m: M[m[1]], t).replace("500 milles", "800 km").replace("Emprisonnement ajoute", "Emprisonnement ajoute")
    return t.strip()
def formes(k): return [i for i in GL if i == k or i.split("__")[0] == k]
out = []
for p in X:
    best = min(((apparier(GL[i][2], GL[j][2])[0], i, j) for i in formes(p["a"]) for j in formes(p["b"])), key=lambda t: t[0])
    if best[0] != p["ecart"]: print("écart", p["a"], p["b"], p["ecart"], best)
    a, b = GL[best[1]], GL[best[2]]
    n = lambda x: x[1]["noyau"]["verbe"] + " · " + principal(x[1])[0]
    if n(a) == n(b): print("même famille !", p["a"], p["b"], n(a)); 
    out.append(dict(a=best[1].split("__")[0], b=best[2].split("__")[0], forme_a=best[1], forme_b=best[2], tete_a=n(a), tete_b=n(b), meme_chose=propre(p["meme_chose"]), separe=propre(p["separe"]), ecart=best[0]))
json.dump(out, open(ICI + "/lectures/separees.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), sum(p["ecart"] <= 4 for p in out), sum(p["tete_a"].split(" · ")[0] != p["tete_b"].split(" · ")[0] for p in out), sum(p["tete_a"].split(" · ")[1] != p["tete_b"].split(" · ")[1] for p in out))
for p in out: print(p["separe"][:230])
