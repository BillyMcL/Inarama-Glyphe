# -*- coding: utf-8 -*-
"""Prépare les dossiers de lecture : clauses « aux niveaux supérieurs », dégâts et soins, exemples de degrés."""
from commun import *
os.makedirs(ICI + "/dossiers", exist_ok=True)
GL = collections.defaultdict(list)
for i, s, g in glyphes():
    GL[s].append((i, g))


def dossier(s):
    x = SRC[s]
    out = [f"## {s} — {GL[s][0][1]['sort']} — niveau {x['level']}", "SOURCE : " + GL[s][0][1]["source"]]
    for i, g in GL[s]:
        out.append(f"### fichier {i} (forme « {g['forme']} », Noyau {g['noyau']['verbe']})")
        for o in G.parcourir(g):
            if o.genre in ("cercle", "satellite"):
                p = o.porteur
                out.append(f"- {o.id} : {o.critere}{' sat. de ' + str(p.id) if p is not None else ''}"
                           f"{' dans ' + '/'.join(map(str, o.parents)) if o.parents else ''} = {decrire(o)}")
    return "\n".join(out)


DOS = {s: dossier(s) for s in GL}
up = [s for s in SRC if SRC[s].get("higher_level")]
dm = [s for s in SRC if re.search(r"\d+d\d+|damage|hit points?|regain", " ".join(SRC[s]["desc"]))]
print(len(up), len(dm))
print([s for s in dm if not SRC[s].get("damage") and not SRC[s].get("heal_at_slot_level")])
json.dump(dict(up=up, dm=dm), open(ICI + "/lectures/listes.json", "w"))


def ecrire(nom, t):
    open(f"{ICI}/dossiers/{nom}.md", "w", encoding="utf-8", newline="\n").write(t)


def lots(L, n, nom):
    B = [[] for _ in range(n)]
    for s in sorted(L, key=lambda s: -len(DOS[s])):
        min(B, key=lambda b: sum(len(DOS[q]) for q in b)).append(s)
    for k, b in enumerate(B):
        t = "\n\n".join(DOS[s] for s in b)
        ecrire(f"{nom}{k + 1}", t)
        print(nom, k + 1, len(b), len(t))


lots(up, 2, "clauses")
lots(dm, 3, "degats")

by = collections.defaultdict(list)
for s in GL:
    for i, g in GL[s]:
        for o in G.parcourir(g):
            if o.genre in ("cercle", "satellite") and o.critere == "impact" and o.donnees["valeur"]["sorte"] != "bornes" and est_degre(o.donnees["valeur"]):
                m = (o.donnees.get("mots") or ["(sans mot)"])[0]
                by[m].append((s, i, o, [c for c in g["clauses"] if o.id in (c.get("cercles") or [])], g))
L = []
for m in sorted(by):
    ch, vus, val = [], set(), collections.Counter()
    while len(ch) < 3:
        reste = [x for x in by[m] if x[0] not in vus]
        if not reste:
            break
        x = min(reste, key=lambda x: (val[str(nombre(x[2].donnees["valeur"]))], len(x[3]) or 99, x[1]))
        ch.append(x)
        vus.add(x[0])
        val[str(nombre(x[2].donnees["valeur"]))] += 1
    for s, i, o, cl, g in ch:
        L.append(dict(k=f"D{len(L) + 1}", mot=m, fichier=i, index=s, sort=g["sort"], cercle=o.id, dit=decrire(o),
                      clauses=[dict(n=c["n"], texte=c["texte"], jeu=c.get("jeu", "")) for c in cl]))
json.dump(L, open(ICI + "/lectures/degres_candidats.json", "w", encoding="utf-8"), ensure_ascii=False)
amb = [x for x in L if len(x["clauses"]) != 1]
print(len(by), "mots", len(L), "exemples ; sans clause", sum(not x["clauses"] for x in L), "; à choisir", len(amb))
h = len(amb) // 2
for k, b in enumerate((amb[:h], amb[h:])):
    t = "\n\n".join(f"## {x['k']} — {x['mot']} — {x['sort']} ({x['fichier']}), cercle {x['cercle']} = {x['dit']}\n"
                    + "\n".join(f"  {c['n']}. {c['texte']} || {c['jeu']}" for c in x["clauses"]) for x in b)
    ecrire(f"degres{k + 1}", t)
    print("degres", k + 1, len(b), len(t))
