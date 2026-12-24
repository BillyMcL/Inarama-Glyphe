# -*- coding: utf-8 -*-
"""Monte releve_1.md à partir des relevés. Les textes de tête, de l'outil et des mesures sont dans textes.py."""
from commun import *
import rendu_cercles as RC, fusion, superieurs, textes
from rendu_cercles import tab, comptes, niv, sorts, cle, R
fr = lambda x: ("%g" % x).replace(".", ",") if isinstance(x, (int, float)) else str(x)
cl, dg, err = fusion.tout(); assert not err, err
json.dump(cl, open(SORTIE + "/clauses_superieures.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(dg, open(SORTIE + "/degats_et_soins.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
SUP = superieurs.paires(cl, dg); json.dump(SUP, open(SORTIE + "/lances_plus_haut.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
D, W = RC.degres(); RO = RC.ro01(); P, FAM = RC.familles()
NOM = {s: g["sort"] for i, s, g in glyphes()}
out = []; O = out.append
def nf(n, f): return n + ("" if f == "Forme arcane" else f" ({f})")
# ------------------------------------------------ 1
O("## 1. Les cercles qui portent une valeur"); O("")
O("### 1.1 Ce que comptent les valeurs"); O("")
C = collections.defaultdict(list)
for x in R: C[x["compte"]].append(x)
out += tab(["Ce que la valeur compte", "Cercles", "Sorts", "Dans quel cercle"], [[k, len(L), sorts(L), ", ".join(f"{c} ({n})" for c, n in collections.Counter(x["critere"] for x in L).most_common())] for k, L in sorted(C.items(), key=lambda t: -len(t[1]))])
PL = collections.Counter(x["place"].replace(" (sous-glyphe)", "") for x in R)
O("Où ils sont : " + " ; ".join(f"{k} {n}" for k, n in PL.most_common()) + "."); O("")
O("### 1.2 Les mots qui portent un degré (RD-12)"); O("")
O("Le mot qui porte le degré est le premier du cercle (RC-35 : le mot de l'échelle d'abord). « En attente » : le cercle est marqué provisoire dans les données. Les combinaisons de mots, une par une, sont dans `releve_cercles.csv`."); O("")
inter = {m: L for m, L in W.items() if {x["valeur"] for x in L} != {"plein"} or any(x["en_attente"] for x in L)}
def lig(m, L): return [f"**{m}**", len(L), sorts(L), comptes(L), sum(bool(x["en_attente"]) for x in L) or "—", *niv(L).split(" | ")]
T7 = ["Mot", "Cercles", "Sorts", "Degrés employés", "En attente", "Niv. min", "Niv. max"]
O(f"**Les {len(inter)} mots employés à un autre degré que le plein** :"); O("")
out += tab(T7, [lig(m, L) for m, L in sorted(inter.items(), key=lambda t: (-len(t[1]), t[0]))])
pl = {m: L for m, L in W.items() if m not in inter}
O(f"**Les {len(pl)} mots employés seulement au plein** (binaires au sens de RC-36, ou jamais gradués jusqu'ici : le relevé ne tranche pas) :"); O("")
out += tab(["Mot", "Cercles", "Sorts", "Niv. min", "Niv. max"], [[m, len(L), sorts(L), *niv(L).split(" | ")] for m, L in sorted(pl.items(), key=lambda t: (-len(t[1]), t[0]))])
# ------------------------------------------------ provisoires
O("### 1.3 Les valeurs provisoires ou en attente"); O("")
A = [x for x in R if x["en_attente"]]; Ai = [x for x in A if x["critere"] == "interaction"]; Ad = [x for x in A if x["critere"] != "interaction"]
O(f"{len(A)} cercles portent la marque « en attente » : {len(Ad)} degrés d'Impact et {len(Ai)} Interactions."); O("")
O("**Les degrés d'Impact en attente :**"); O("")
G2 = collections.defaultdict(list)
for x in Ad: G2[x["mots"].split(" · ")[0], x["valeur"]].append(x)
def noms(L, n=6):
    q = list(dict.fromkeys(x["sort"] for x in L)); return ", ".join(q[:n]) + (f" et {len(q) - n} autres" if len(q) > n else "")
out += tab(["Mot", "Valeur provisoire", "Cercles", "Sorts", "Lesquels"], [[m, v if v is not None else "aucune", len(L), sorts(L), noms(L)] for (m, v), L in sorted(G2.items(), key=lambda t: (t[0][0], cle(t[0][1])))])
O("**Les Interactions, toutes en attente :**"); O("")
G3 = collections.defaultdict(list)
for x in Ai: G3[x["niveau"], "pile" if x["place"].startswith("pile") else "satellite (un seuil ou un rang de sort)", str(x["valeur"]), x["trace"]].append(x)
out += tab(["Niveau du sort", "Place", "Valeur", "Tracé", "Cercles", "Sorts"], [[*k, len(L), sorts(L) if len(L) > 3 else noms(L)] for k, L in sorted(G3.items(), key=lambda t: (t[0][1] != "pile", t[0][0]))])
O("**L'annexe C, écriture par écriture, et ce que portent les glyphes aujourd'hui :**"); O("")
out += tab(["Annexe C", "Degré posé là-bas", "Sur les glyphes"], textes.ANNEXE_C)
# ------------------------------------------------ RO-01
O("### 1.4 Le même mot, tantôt degré, tantôt nombre (RO-01)"); O("")
O("D'abord les mots qui sont eux-mêmes en tête du cercle des deux côtés ; ensuite ceux qui ne font que passer (en second, ils précisent un autre mot)."); O("")
def cas(L):
    q = collections.Counter(("« " + x["mots"] + " »" if x["mots"] else "sans mot :") + " " + str(x["valeur"]) for _, x in L); return " ; ".join(k + (f" (×{n})" if n > 1 else "") for k, n in q.most_common(5)) + (" ; …" if len(q) > 5 else "")
tete = {m: w for m, w in RO.items() if any(k == 0 for k, _ in w[0]) and any(k == 0 for k, _ in w[1])}
for t, S in (("En tête des deux côtés", tete), ("Les autres", {m: w for m, w in RO.items() if m not in tete})):
    O(f"**{t} : {len(S)} mots**"); O("")
    out += tab(["Mot", "Degré : cercles (sorts)", "Exemples", "Nombre : cercles (sorts)", "Exemples"], [[m, f"{len(a)} ({len({x['index'] for _, x in a})})", cas(a), f"{len(b)} ({len({x['index'] for _, x in b})})", cas(b)] for m, (a, b) in sorted(S.items(), key=lambda t: -len(t[1][0]) - len(t[1][1]))])
# ------------------------------------------------ 2
O("## 2. Les clauses « aux niveaux supérieurs »"); O("")
nup = len({x["sort"] for x in cl})
O(f"{nup} sorts sur 319 ont une telle clause ; {len(cl)} lignes, parce que certains font grandir deux choses. Rappel de ta consigne : ce sont des planchers, pas des prix."); O("")
CG = collections.defaultdict(list)
for x in cl: CG[x["grandit"]].append(x)
ORD = sorted(CG, key=lambda g: -len(CG[g]))
out += tab(["Ce qui grandit", "Lignes", "Dont régulier (pareil à chaque niveau)", "Dont le cercle manque sur le glyphe"], [[g, len(CG[g]), sum(x["regulier"] for x in CG[g]), sum("satellite Quantité" in x["note"] for x in CG[g]) or "—"] for g in ORD])
def cercles(x):
    q = list(dict.fromkeys(c["critere"].capitalize() + (f", satellite de {c['sat'].capitalize()}" if c["sat"] else "") for c in x["cercles"])); return " ; ".join(q) or "aucun"
def dits(x):
    q = list(dict.fromkeys(c["dit"] for c in x["cercles"])); return " ; ".join(q[:3]) + (f" ; … ({len(q)} valeurs)" if len(q) > 3 else "")
for g in ORD:
    O(f"### 2.{ORD.index(g) + 1} {g[0].upper() + g[1:]}"); O("")
    out += tab(["Niv.", "Sort", "Clause", "De combien", "Cercle touché", "Ce qu'il porte aujourd'hui", "À noter"], [[x["niveau"], x["nom"], x["clause"], x["combien"], cercles(x), dits(x), x["note"] or "—"] for x in sorted(CG[g], key=lambda x: (x["niveau"], x["nom"]))])
k = len(ORD) + 1
O(f"### 2.{k} Les tours de magie"); O("")
O("Ils n'ont pas de clause « aux niveaux supérieurs », mais la source les fait grandir avec le niveau du personnage (5e, 11e et 17e). Ils ne sont pas comptés ci-dessus."); O("")
TM = []
for s, x in SRC.items():
    t = " ".join(x["desc"]); m = re.search(r"\((\d+d\d+)\), 11th level \((\d+d\d+)\),? and 17th level \((\d+d\d+)\)", t); b = re.search(r"\d+d\d+", t)
    if x["level"] == 0 and re.search(r"11th level", t): TM.append([NOM[s], b[0] if m else "1 rayon de " + b[0], *(m.groups() if m else ("2 rayons", "3 rayons", "4 rayons"))])
out += tab(["Tour de magie", "Au départ", "Au 5e niveau du personnage", "Au 11e", "Au 17e"], TM)
O(f"### 2.{k + 1} Un sort lancé plus haut, à côté d'un sort natif de ce niveau"); O("")
O("Sans conclusion. La paire est retenue quand les deux sorts ont le même genre (blesser ou soigner), la même sorte de cible, la même silhouette de zone (sphère, cône, mur…), la même part évitée, et se répètent de la même façon. Les zones n'ont pas toujours la même taille : elle est écrite. La moyenne est celle des dés ; un « modificateur » n'y est pas compté."); O("")
def mt(d, m): return f"{d} ({fr(m)})" if "d" in d else d
for t, f in (("Un seul coup, dans une zone", lambda r: r["genre"] == "blesse" and r["touche_type"] == "zone" and r["repete_a"] == "non"), ("Un seul coup, sur un être", lambda r: r["genre"] == "blesse" and r["touche_type"] != "zone" and r["repete_a"] == "non"), ("Un coup qui se répète", lambda r: r["genre"] == "blesse" and r["repete_a"] != "non"), ("Les soins", lambda r: r["genre"] == "soigne")):
    L = [r for r in SUP if f(r)]
    O(f"**{t} : {len(L)} paires**"); O("")
    out += tab(["Niv.", "Lancé plus haut (son niveau)", "Montant", "Touche", "Natif de ce niveau", "Montant", "Touche", "Ce qu'on évite"], [[r["niveau"], f"{r['sort_a']} ({r['natif_a']})", mt(r["des_a"], r["moyenne_a"]), r["touche_a"], r["sort_b"], mt(r["des_b"], r["moyenne_b"]), r["touche_b"], r["éviter"]] for r in L])
O("**Le même effet, sur plus d'êtres ou plus longtemps** (relevé à la main dans les deux textes) :"); O("")
out += tab(["Niv.", "Lancé plus haut (son niveau)", "Ce qu'il donne", "Natif de ce niveau", "Ce qu'il donne"], textes.MEME_EFFET)
# ------------------------------------------------ 3
O("## 3. Les paires de sorts natifs"); O("")
PA = [p for f in P["familles"] for p in f["paires"]]
O(f"Une famille : même verbe au Noyau, même premier mot sur le premier Impact. {len(P['familles'])} familles, {len({s['fichier'].split('__')[0] for f in P['familles'] for s in f['sorts']})} sorts, {len({tuple(sorted((p['a'].split('__')[0], p['b'].split('__')[0]))) for p in PA})} paires de sorts. Quand un sort a plusieurs formes, la paire est celle des deux formes les plus proches. Chaque cercle et chaque satellite compte pour un ; un satellite absent avec ce qu'il porte compte tous ses cercles. **L'Interaction n'est pas comparée** : elle est en attente et recopie le niveau."); O("")
O("### 3.1 Un seul cercle de différence : les plus sûres"); O("")
def dif(p): return " ; ".join(f"**{d['ou']}** : {d['a']} / {d['b']}" for d in p["differences"])
def rang(p):
    a = (p["niveau_a"], nf(p["nom_a"], p["forme_a"])); b = (p["niveau_b"], nf(p["nom_b"], p["forme_b"]))
    return p if a[0] <= b[0] else dict(p, nom_a=p["nom_b"], nom_b=p["nom_a"], forme_a=p["forme_b"], forme_b=p["forme_a"], niveau_a=p["niveau_b"], niveau_b=p["niveau_a"], differences=[dict(d, a=d["b"], b=d["a"]) for d in p["differences"]])
def lp(p): p = rang(p); return [f"{nf(p['nom_a'], p['forme_a'])}", p["niveau_a"], f"{nf(p['nom_b'], p['forme_b'])}", p["niveau_b"], dif(p)]
TP = ["Sort A", "Niv.", "Sort B", "Niv.", "Ce qui diffère (A / B)"]
out += tab(TP, [lp(p) for p in PA if p["ecart"] == 1])
O("Et une paire où le seul cercle qui change est l'Impact principal lui-même (donc hors famille) :"); O("")
out += tab(TP, [lp(p) for p in P["autre_mot"]])
O("### 3.2 Deux à quatre cercles de différence"); O("")
for n in (2, 3, 4):
    L = [p for p in PA if p["ecart"] == n]; O(f"**{n} cercles : {len(L)} paires**"); O(""); out += tab(TP, [lp(p) for p in sorted(L, key=lambda p: (rang(p)["niveau_a"], p["nom_a"]))])
O("La suite, de 5 à 55 cercles, est dans `paires.json`, cercle par cercle."); O("")
O("### 3.3 Les paires qui se contredisent"); O("")
out += textes.CONTRADICTIONS + [""]
O("### 3.4 Les sorts qui se ressemblent dans la 5e, mais que l'écriture sépare"); O("")
O("Le verbe ou le mot principal n'est pas le même : le relevé automatique ne les voit pas comme une famille. Cherchés à la lecture des textes, puis comparés cercle par cercle."); O("")
try: SEP = json.load(open(ICI + "/lectures/separees.json", encoding="utf-8"))
except OSError: SEP = []
out += tab(["Sort A", "Niv.", "Sort B", "Niv.", "Ce qu'ils font de pareil", "Ce que l'écriture change", "Cercles différents"], [[NOM[p["a"]], SRC[p["a"]]["level"], NOM[p["b"]], SRC[p["b"]]["level"], p["meme_chose"], p["separe"], p["ecart"]] for p in sorted(SEP, key=lambda p: p["ecart"])])
O("Les 64 familles, une par une, sont en annexe B (`releve_1_annexes.md`)."); O("")
# ------------------------------------------------ 4
O("## 4. Les dégâts et les soins"); O("")
CO = [x for x in dg if x["concerne"]]
O(f"{len({x['sort'] for x in CO})} sorts, {len(CO)} montants (les formes d'un même sort qui portent le même montant sont réunies sur une ligne). « Évité » : ce qu'une sauvegarde réussie ou une attaque ratée épargne : **tout**, la **moitié**, ou **rien** (rien ne permet d'y échapper). Le montant du glyphe est un nombre moyen ; quand la source ajoute un « modificateur », il le compte."); O("")
DU = {"Instantaneous": "instantané", "Until dispelled": "jusqu'à dissipation", "Special": "spéciale", "Until dispelled or triggered": "jusqu'à dissipation ou déclenchement"}
def duree(x):
    t = x["duree_source"]
    if t in DU: return DU[t]
    m = re.match(r"(Up to )?(\d+) (\w+?)s?$", t); u = {"round": "round", "minute": "minute", "hour": "heure", "day": "jour"}
    return (f"{m[2]} {u[m[3]]}" + ("s" if int(m[2]) > 1 else "") if m and m[3] in u else t) + (" (concentration)" if x["concentration"] else "")
GEN = [("blesse", "4.1 Les blessures"), ("soigne", "4.2 Les soins"), ("vie temporaire", "4.3 La vie temporaire"), ("vie maximale", "4.4 Le maximum de vie")]
nligne = 0
for g, t in GEN:
    O("### " + t); O("")
    q = collections.OrderedDict()
    for x in sorted((x for x in CO if x["genre"] == g), key=lambda x: (x["niveau"], x["nom"])):
        k_ = (x["niveau"], x["nom"], x["des"] + (f" ({fr(x['moyenne'])})" if x["moyenne"] is not None and "d" in x["des"] else ""), x.get("dit", "aucun cercle"), x["nature"] or "—", x["touche"], x["éviter"], x["par"], x["repete"], duree(x)); q.setdefault(k_, []).append(x)
    L = []
    for k_, v in q.items():
        n = [x["forme"] for x in v]; s = k_[1] if n == ["Forme arcane"] else f"{k_[1]} ({n[0]})" if len(n) == 1 else f"{k_[1]} ({len(n)} formes)"
        note = v[0]["note"]; L.append([k_[0], s, k_[2], k_[3], k_[4], k_[5]] + ([] if g != "blesse" else [k_[6], k_[7]]) + [k_[8], k_[9], note or "—"])
    nligne += len(L)
    out += tab(["Niv.", "Sort", "Source (moyenne des dés)", "Sur le glyphe", "Nature", "Cible ou zone"] + ([] if g != "blesse" else ["Évité", "Par"]) + ["Répété", "Durée du sort", "À noter"], L)
O("### 4.5 Pour mémoire : le tableau du Guide du maître"); O("")
out += textes.GUIDE + [""]
out += textes.OUTIL.split("\n") + [""]
# ------------------------------------------------ annexes
CORPS = len(out)
O("## Annexe A. Trois exemples par mot à degré, avec la clause de la source"); O("")
O("Un exemple par ligne ; les exemples montrent d'abord des degrés différents. Quand le texte anglais est suivi d'une règle (DG, RD, M…), c'est elle que l'écriture du sort avait notée."); O("")
DC = json.load(open(ICI + "/lectures/degres_candidats.json", encoding="utf-8")); CH = {x["k"]: x for x in json.load(open(ICI + "/lectures/sortie_degres.json", encoding="utf-8"))}
NIV = lambda s: SRC[s]["level"]; ex = []; flou = 0
for x in DC:
    c = CH.get(x["k"])
    if c: t = c["extrait"]; j = next(q["jeu"] for q in x["clauses"] if q["n"] == c["n"]); assert re.sub(r"\W+", " ", t).strip()[:25] in re.sub(r"\W+", " ", j), (x["k"], t, j)
    else: j = x["clauses"][0]["jeu"]; t = re.split(r" \((?=[^)]*(?:[A-Z]{1,2}-\d|[éèàêùç]|«))", j)[0].strip(" «»;")
    t = re.split(r"\s*(?:» ; |» \(|\([A-Z]{1,3}\d+|\(\d+ :|; [A-Z]{1,2}-?\d|; seuil|; le corps)", t)[0].strip(" «»;")
    rg = re.findall(r"\b(?:DG|RD|RC|RE|M|EV|I)-?\d+[a-z]*\b", j)
    if c and not c["sur"]: t += " (la source ne gradue pas)"; flou += 1
    ex.append(dict(mot=x["mot"], sort=x["sort"], fichier=x["fichier"], cercle=x["cercle"], dit=x["dit"], extrait=t, clause_entiere=j)); x["l"] = [x["mot"], x["dit"], f"{x['sort']} ({NIV(x['index'])})", t if len(t) < 260 else t[:255].rsplit(" ", 1)[0] + " …", ", ".join(dict.fromkeys(rg)) or "—"]
json.dump(ex, open(SORTIE + "/exemples_de_degres.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
out += tab(["Mot", "Le cercle", "Sort (niveau)", "Clause de la source", "Règle notée"], [x["l"] for x in DC])
O("## Annexe B. Les 64 familles, cercle par cercle"); O("")
O("Entre crochets : les satellites. « — » : le cercle n'y est pas. Les zones réunissent la Forme et l'Ampleur."); O(""); out += FAM
O("## Annexe C. Tous les mots, critère par critère"); O("")
O("Un cercle qui porte trois mots compte dans trois lignes."); O(""); out += RC.par_mot()
FAITS = dict(cercles=len(R), degres=len(D), mots=len(W), inter=len(inter), plein=len(pl), attente=len(A), attente_d=len(Ad), attente_i=len(Ai), ro=len(RO), ro_tete=len(tete), up=nup, lignes_up=len(cl), sup=len(SUP), familles=len(P["familles"]), paires=len(PA), blessants=len({x["sort"] for x in CO}), montants=len(CO), lignes_dg=nligne, sep=len(SEP), flou=flou, manque=sum("satellite Quantité" in x["note"] for x in cl))
if __name__ == "__main__":
    t = "\n".join(textes.tete(FAITS) + [""] + out[:CORPS] + textes.MESURES(FAITS)); t = re.sub(r"\n{3,}", "\n\n", t)
    open(SORTIE + "/releve_1.md", "w", encoding="utf-8", newline="\n").write(t + "\n")
    a = re.sub(r"\n{3,}", "\n\n", "\n".join(["# Barème, étape 1 : les annexes du relevé (24 décembre 2026)", "", "Le rapport est dans `releve_1.md`.", ""] + out[CORPS:]))
    open(SORTIE + "/releve_1_annexes.md", "w", encoding="utf-8", newline="\n").write(a + "\n")
    print(FAITS, len(t), t.count("\n"), len(a), a.count("\n"))
    s = [r for r in SUP if r["genre"] == "blesse"]; print("lancé plus haut : moyenne au-dessus", sum(r["moyenne_a"] > r["moyenne_b"] for r in s), "égale", sum(r["moyenne_a"] == r["moyenne_b"] for r in s), "au-dessous", sum(r["moyenne_a"] < r["moyenne_b"] for r in s))
