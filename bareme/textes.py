# -*- coding: utf-8 -*-
"""Les textes écrits à la main du rapport ; chaque fait vient des relevés ou d'un fichier nommé."""
ANNEXE_C = [
    ["vigueur (Aide, Amélioration des facultés)", "2", "« vigueur » 2, en attente : 31 cercles, 22 sorts"],
    ["vigueur (« avantagé »)", "non fixé", "le même « vigueur » 2 : rien ne le distingue de la ligne d'avant"],
    ["attaque gênée (Cercle magique)", "3", "« faiblesse » **2**, en attente, sur les dix formes"],
    ["protection · armure (Armure de mage)", "2", "« **seuil** » 2, en attente"],
    ["barrière · attaque (Bouclier)", "3", "« **protection** » 3, en attente"],
    ["cage (Contrôle de l'eau)", "5", "« cage » 5, en attente"],
    ["renversement (Contrôle de l'eau)", "2", "« renversement » 2, en attente ; 5 dans les six autres cercles"],
    ["peur (Sanctification)", "à voir avec l'échelle", "« peur · charme · conduite » au plein, et « effroi » 5 dans la forme de la peur : **aucun n'est marqué en attente**"],
    ["toutes les Interactions", "valeur d'aujourd'hui", "547 cercles, tous en attente"],
]
MEME_EFFET = [
    [3, "Mot de guérison (1)", "1 être, 3d4 + modificateur", "Mot de guérison de groupe", "6 êtres, 1d4 + modificateur chacun"],
    [4, "Invisibilité (2)", "3 êtres, 1 heure ; finit pour celui qui attaque ou lance un sort", "Invisibilité supérieure", "1 être, 1 minute ; l'attaque ne la rompt pas"],
    [5, "Soins (1)", "1 être au contact, 5d8 + modificateur", "Soins de groupe", "6 êtres au plus, à 18 m, 3d8 + modificateur chacun"],
    [5, "Immobilisation de personne (2)", "4 humanoïdes, à 18 m", "Immobilisation de monstre", "1 être quelconque sauf un mort-vivant, à 27 m"],
    [8, "Domination de personne (5)", "1 humanoïde, 8 heures", "Domination de monstre", "1 être quelconque, 1 heure"],
    [8, "Domination de bête (4)", "1 bête, 1 minute (la source ne prévoit un gain qu'au 9e)", "Domination de monstre", "1 être quelconque, 1 heure"],
    [9, "Guérison (6)", "1 être, 100", "Guérison de groupe", "700 à répartir entre autant d'êtres que voulu"],
]
CONTRADICTIONS = [
    "Je les montre sans trancher. Presque toutes ont plus d'un cercle de différence : l'écart peut venir d'un autre cercle.", "",
    "| Ce qui change | D'un côté | De l'autre |", "|---|---|---|",
    "| La durée, de 1 minute à 1 heure | Domination de personne (5) → de monstre (8) : +3 niveaux, avec la limite aux humanoïdes levée | Invisibilité supérieure (4) → Invisibilité (2) : −2 niveaux, avec un degré qui baisse du plein à 9 |",
    "| Six êtres au lieu d'un | Mot de guérison (1) → de groupe (3) : +2 niveaux, rien d'autre ne change | Mot de guérison (1) → Prière de guérison (2) : +1 niveau, et le soin double (6 → 12), mais l'incantation passe à 10 minutes et la portée de 18 à 9 m |",
    "| Le soin double (6 → 12, six êtres dans les deux cas) | Mot de guérison de groupe est au niveau 3 | Prière de guérison est au niveau 2 : elle soigne deux fois plus, en 10 minutes et à 9 m |",
    "| Une seule sorte d'êtres change | Domination de bête (4) → de personne (5) : +1 niveau | Invocation d'élémentaires mineurs (4) et d'êtres sylvestres (4) : même niveau, mais l'incantation, la portée et la matière changent aussi |",
    "| La portée, de 3 m à 9 m | Prestidigitation (0) → Druidisme (0) : même niveau, pour allumer comme pour éteindre | pas d'autre paire où elle change seule |",
    "| Un seul mal levé, tout le reste pareil | Restauration partielle (2) : cécité, surdité, paralysie ou poison | Délivrance des malédictions (3) : une malédiction |"]
GUIDE = [
    "Le livre n'est pas dans les sources du projet. Je n'en ai trouvé qu'une copie, faite le 22 novembre dans un ancien document (`90_archives\\bareme_essais\\bareme_regles_2026-11-22.md`, partie 8, qui cite les pages 283 et 284). Je la recopie telle quelle, **sans avoir pu la vérifier**. Deux cases me paraissent douteuses, parce que la progression y casse : « une cible, niveau 5 » (7d10, puis 10d10 au niveau suivant) et « plusieurs cibles, niveau 2 » (3d6, puis 6d6). À contrôler dans le livre avant de s'en servir.", "",
    "| Niveau | Une cible | Moyenne | Plusieurs cibles | Moyenne |", "|---|---|---|---|---|"] + [
    f"| {n} | {a} | {b} | {c} | {d} |" for n, a, b, c, d in [("tour de magie", "1d10", "5,5", "1d6", "3,5"), (1, "2d10", "11", "2d6", "7"), (2, "3d10", "16,5", "3d6 (?)", "10,5"), (3, "5d10", "27,5", "6d6", "21"), (4, "6d10", "33", "7d6", "24,5"), (5, "7d10 (?)", "38,5", "8d6", "28"), (6, "10d10", "55", "11d6", "38,5"), (7, "11d10", "60,5", "12d6", "42"), (8, "12d10", "66", "13d6", "45,5"), (9, "15d10", "82,5", "14d6", "49")]] + ["", "D'après ce même document, ce sont des dégâts pour une action, instantanés, avec une sauvegarde qui en épargne la moitié."]
OUTIL = """## 5. L'outil `moteur_v3/outil_bareme.py`

Je ne l'ai pas modifié. Je l'ai essayé sur quatre copies de sorts, hors du dépôt.

### 5.1 Ce qu'il sait faire

| Commande | Entrée | Sortie | Ce qu'il change dans les sorts |
|---|---|---|---|
| `lister` | des fichiers de glyphes | la table des valeurs en attente : mot, valeur d'aujourd'hui, nombre de cercles, sorts | rien |
| `nommer` | des fichiers de glyphes | la même table | écrit dans chaque valeur en attente le mot qui la désigne, s'il manque |
| `appliquer` | un fichier `{"faiblesse": {"2": 3}}` et des glyphes | la table de ce qui reste en attente | remplace la valeur en attente par le degré fixé |

Il parcourt tous les cercles (pile, orbites, satellites, sous-glyphes). Il ne touche jamais une valeur qui n'est pas « en attente », et il ne redessine rien.

### 5.2 Ce qu'il lui manque pour poser une échelle de degrés par mot

| Manque | Pourquoi |
|---|---|
| Atteindre les degrés déjà fixés | il ne voit que les 219 degrés en attente ; les 1 018 autres lui échappent. À l'essai, « lenteur » 5 est restée 5 alors que la table demandait un autre degré |
| Distinguer deux sens d'une même valeur | sa clé est « mot + ancienne valeur ». Tous les « faiblesse » 2 changent ensemble : le désavantage et le −1d4 de Fléau |
| Viser un sort, un cercle ou une combinaison de mots | aucune exception n'est possible |
| Dire ce que veut dire chaque degré, et d'où il vient | la table ne porte que des nombres |
| Pouvoir recommencer | une fois appliqué, le cercle perd son ancienne valeur et la marque « en attente ». Une seconde application ne trouve plus rien : il faut repartir de git |
| Montrer avant d'écrire | pas de marche à blanc ; il écrit directement dans les fichiers |
| Refuser un degré impossible | il a écrit un degré 6 sans rien dire ; c'est le contrôle qui l'a refusé ensuite |

### 5.3 Ce qu'il lui manque pour poser un niveau dans l'Interaction

| Manque | Pourquoi |
|---|---|
| Une valeur par sort | il change toutes les Interactions de même ancienne valeur d'un coup, donc tous les sorts d'un même niveau. C'est la table « un niveau, un état » que RC-43 refuse |
| Un calcul | il ne lit que des valeurs en attente ; il ne calcule rien à partir du glyphe |
| Séparer l'Interaction du sort de celle d'un seuil | les 12 satellites Interaction (Contresort, Dissipation, Globe…) sont traités comme celle de la pile |
| Un contrôle qui accepte une Interaction fixée | dès que l'Interaction n'est plus en attente, `controle.py` refuse le glyphe : aucune clause ne la cite (« format 2.11 »). Vu sur les copies de Boule de feu et de Lenteur |
"""
def tete(F):
    return f"""# Barème, étape 1 : le relevé (24 décembre 2026)

Rien n'est décidé ici : aucun sort, aucune valeur, aucun dessin, aucune règle n'a changé. Pas de prix, pas de formule, pas de pourcentage. « Niveau » veut toujours dire le niveau de la source (5e, 2014).

## Les comptes

| | |
|---|---|
| Glyphes lus | 535 (319 sorts) |
| Cercles qui portent une valeur | **{F['cercles']}** |
| dont degrés, sur l'Impact | {F['degres']} |
| Mots qui portent un degré | **{F['mots']}** |
| dont employés seulement au plein | {F['plein']} |
| Valeurs en attente | {F['attente']} ({F['attente_d']} degrés, {F['attente_i']} Interactions) |
| Mots tantôt degré, tantôt nombre | {F['ro']}, dont {F['ro_tete']} en tête du cercle |
| Sorts avec une clause « aux niveaux supérieurs » | **{F['up']}** ({F['lignes_up']} lignes) |
| Un sort lancé plus haut, à côté d'un natif | {F['sup']} paires |
| Familles de sorts natifs | {F['familles']} ({F['paires']} paires de sorts) |
| Paires qui ne diffèrent que par un seul cercle | **3** dans une même famille, **1** où c'est l'Impact lui-même qui change |
| Paires que l'écriture sépare | {F['sep']} |
| Sorts qui blessent ou soignent | {F['blessants']} ({F['montants']} montants) |

## Ce qui m'a surpris

1. **Presque aucune paire à un seul cercle.** La preuve que tu voulais prendre pour principale est mince : quatre paires de sorts, dont une entre deux tours de magie. Avec deux à quatre cercles de différence, il y en a 23 de plus (partie 3.2).
2. **L'écriture sépare des sorts jumeaux.** À la lecture, {F['sep']} paires font la même chose dans la 5e mais n'ont pas le même verbe ou le même mot principal : Trait de feu et Décharge occulte, Peau de pierre et Protection contre l'énergie, Boule de feu et Boule de feu à explosion retardée (partie 3.4).
3. **Le plein domine.** 763 degrés sur 1 237 sont au plein, et 103 mots sur 155 n'ont jamais d'autre valeur. « Peur » est de ceux-là (32 cercles), alors que RD-06 lui prévoit une échelle.
4. **L'Interaction de la pile est partout le niveau + 1**, la règle que tu as refusée (annexe D). Une seule exception : Double illusoire, où elle est vide. Pour 149 cercles, cela donne 6, 8 ou 10, qui ne sont pas des degrés.
5. **« Faiblesse » 2 dit au moins deux choses** : le désavantage, et le −1d4 de Fléau. De même « vigueur » 2 (l'avantage) et « renfort » 2 (+1d4) sont au même degré.
6. **L'annexe C ne décrit plus tout à fait les glyphes.** Armure de mage porte « seuil », Bouclier « protection », et Cercle magique « faiblesse » 2 au lieu de 3 (partie 1.3).
7. **La marque « en attente » n'est pas posée pareil pour tous.** « Lenteur » 3 est en attente, « lenteur » 5 et 7 non ; de même pour « charme », « retour » ou « distraction ». Et 255 degrés sous le plein ne sont pas marqués du tout.
8. **Une cible de plus n'a souvent pas de cercle où aller.** Pour {F['manque']} clauses qui ajoutent des êtres, il manque un satellite Quantité dans au moins une forme : le glyphe ne dit pas « un seul ».
9. **Un sort lancé plus haut n'est pas toujours au-dessous du natif en dégâts.** Sur les 68 paires qui blessent, la moyenne des dés est au-dessous du natif 42 fois, égale 8 fois, au-dessus 18 fois. Mais la zone est souvent plus petite : Boule de feu au 6e niveau fait 38,5 sur 6 m de rayon, Cercle de mort 28 sur 18 m.

## Les fichiers

| Fichier | Contenu |
|---|---|
| `releve_1.md` | ce rapport |
| `releve_1_annexes.md` | A : trois exemples par mot à degré, avec la clause de la source ; B : les 64 familles, cercle par cercle ; C : tous les mots, critère par critère |
| `releve_cercles.csv` et `.json` | les {F['cercles']} cercles, un par ligne (le CSV s'ouvre dans Excel) |
| `exemples_de_degres.json`, `clauses_superieures.json`, `lances_plus_haut.json`, `paires.json`, `degats_et_soins.json` | les données des autres parties |

Les programmes du relevé sont dans le dépôt, dossier `bareme/`, à part du moteur.
""".split("\n")
def MESURES(F): return open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/lectures/mesures.md", encoding="utf-8").read().split("\n")
