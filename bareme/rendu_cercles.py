# -*- coding: utf-8 -*-
"""Rendu des parties 1 et 3 du relevé, en tableaux : renvoie des listes de lignes."""
from commun import *
R = json.load(open(SORTIE + "/releve_cercles.json", encoding="utf-8"))
ORDRE = {"vide": -1, "plein": 10**6, None: -2}
def cle(v): return ORDRE[v] if v in ORDRE else v if isinstance(v, int) else 10**5
def comptes(L, k="valeur"):
    c = collections.Counter(x[k] if x[k] is not None else "sans valeur" for x in L)
    return ", ".join(f"{v}" + (f" (×{n})" if n > 1 else "") for v, n in sorted(c.items(), key=lambda t: cle(t[0]) if t[0] != "sans valeur" else 10**7))
def niv(L):
    n = [x["niveau"] for x in L]; return f"{min(n)} | {max(n)}"
def sorts(L): return len({x["index"] for x in L})
def tab(tete, lignes): return ["| " + " | ".join(tete) + " |", "|" + "---|" * len(tete)] + ["| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in l) + " |" for l in lignes] + [""]
def ligne(nom, L): a, b = niv(L).split(" | "); return [nom, len(L), sorts(L), comptes(L), a, b]
CRIT = ["cible", "forme", "ampleur", "localisation", "durée", "condition", "composante", "impact", "quantité", "interaction", "cosmétique"]
def par_mot():
    out = []
    for c in CRIT:
        L = [x for x in R if x["critere"] == c]
        out += [f"### {c.capitalize()} : {len(L)} cercles, {sorts(L)} sorts", ""]
        W = collections.defaultdict(list)
        for x in L:
            for m in (x["mots"].split(" · ") if x["mots"] else ["(sans mot)"]): W[m].append(x)
        if c in ("durée", "localisation", "ampleur", "composante"):
            U = collections.defaultdict(list)
            for x in L: U[x["mesure"] + (" · " if x["mesure"] and x["unite"] else "") + x["unite"] or "(sans unité)"].append(x)
            out += ["Par unité (les valeurs ne se comparent qu'à unité égale) :", ""] + tab(["Unité", "Cercles", "Sorts", "Valeurs", "Niv. min", "Niv. max"], [ligne(u, U[u]) for u in sorted(U, key=lambda u: -len(U[u]))]) + ["Par mot :", ""]
            def v(L):
                q = collections.Counter((x["valeur"], x["unite"]) for x in L)
                return ", ".join(f"{a}{' ' + b if b else ''}" + (f" (×{n})" if n > 1 else "") for (a, b), n in sorted(q.items(), key=lambda t: (t[0][1], cle(t[0][0]))))
        else: v = comptes
        out += tab(["Mot", "Cercles", "Sorts", "Valeurs", "Niv. min", "Niv. max"], [[m, len(W[m]), sorts(W[m]), v(W[m]), *niv(W[m]).split(" | ")] for m in sorted(W, key=lambda m: (-len(W[m]), m))])
    return out
def degres():
    D = [x for x in R if x["compte"] == "degré"]
    W = collections.defaultdict(list)
    for x in D: W[x["mots"].split(" · ")[0] or "(sans mot)"].append(x)
    return D, W
def ro01():
    W = collections.defaultdict(lambda: ([], []))
    for x in R:
        if x["critere"] == "impact":
            for k, m in enumerate(x["mots"].split(" · ") if x["mots"] else ["(sans mot)"]): W[m][x["compte"] != "degré"].append((k, x))
    return {m: w for m, w in W.items() if w[0] and w[1]}
def familles():
    P = json.load(open(SORTIE + "/paires.json", encoding="utf-8")); GL = {i: (s, g) for i, s, g in glyphes()}
    out = []
    def cellule(o, prof=0):
        t = decrire(o) if o.genre in ("cercle", "satellite") else ("médaillon " + o.donnees["noyau"]["verbe"] if o.genre == "medaillon" else o.genre.replace("_", " "))
        return t
    def cases(i):
        g = GL[i][1]; c = collections.defaultdict(list)
        ob = [o for o in G.parcourir(g) if o.critere != "interaction"]
        for o in ob:
            if o.genre not in ("cercle", "satellite"): continue
            racine = o
            while racine.porteur is not None: racine = racine.porteur
            q = "Impact" if racine.parents else racine.critere.capitalize()
            if q in ("Forme", "Ampleur"): q = "Zone"
            pre = "" if o.porteur is None else (o.critere.capitalize() + " : ")
            c[q].append((racine.id, pre + decrire(o), o.porteur is not None))
        r = {}
        for q, L in c.items():
            s = ""
            for n, (_, t, sat) in enumerate(L): s += (("" if not n else " ; ") + t) if not sat else (" [" + t + "]")
            r[q] = s
        return r
    cols = ["Impact", "Cible", "Quantité", "Zone", "Localisation", "Durée", "Condition", "Composante", "Cosmétique"]
    for f in sorted(P["familles"], key=lambda f: (f["verbe"], f["mot"])):
        L = sorted(f["sorts"], key=lambda s: (s["niveau"], s["fichier"])); C_ = {s["fichier"]: cases(s["fichier"]) for s in L}
        ns = len({s["fichier"].split("__")[0] for s in L})
        out += [f"#### {f['verbe']} · {f['mot']} : {ns} sorts", ""]
        com = [q for q in cols if len({C_[s["fichier"]].get(q, "—") for s in L}) == 1]
        if any(C_[L[0]["fichier"]].get(q) for q in com): out += ["Partout pareil : " + " ; ".join(f"{q} {C_[L[0]['fichier']].get(q, 'absente')}" for q in com if C_[L[0]['fichier']].get(q)) + ".", ""]
        dif = [q for q in cols if q not in com]
        def nom(s): return s["nom"] + ("" if s["forme"] == "Forme arcane" else f" ({s['forme']})")
        # des formes d'un même sort identiques en tout point de vue de la famille : une seule ligne
        vus = {}
        for s in L: vus.setdefault((s["niveau"], s["nom"], tuple(C_[s["fichier"]].get(q, "—") for q in dif)), []).append(s)
        out += tab(["Niv.", "Sort"] + dif, [[k[0], nom(v[0]) if len(v) == 1 else f"{k[1]} ({len(v)} formes)"] + list(k[2]) for k, v in vus.items()])
    return P, out
if __name__ == "__main__":
    a = par_mot(); D, W = degres(); P, f = familles()
    print(len(a), sum(map(len, a)), len(D), len(W), len(ro01()), len(f), sum(map(len, f)))
    print("\n".join(a[:25])); print("\n".join(f[:40]))
