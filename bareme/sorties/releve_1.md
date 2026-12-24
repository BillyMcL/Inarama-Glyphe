# Barème, étape 1 : le relevé (24 décembre 2026)

Rien n'est décidé ici : aucun sort, aucune valeur, aucun dessin, aucune règle n'a changé. Pas de prix, pas de formule, pas de pourcentage. « Niveau » veut toujours dire le niveau de la source (5e, 2014).

## Les comptes

| | |
|---|---|
| Glyphes lus | 535 (319 sorts) |
| Cercles qui portent une valeur | **8130** |
| dont degrés, sur l'Impact | 1237 |
| Mots qui portent un degré | **155** |
| dont employés seulement au plein | 103 |
| Valeurs en attente | 766 (219 degrés, 547 Interactions) |
| Mots tantôt degré, tantôt nombre | 22, dont 11 en tête du cercle |
| Sorts avec une clause « aux niveaux supérieurs » | **90** (98 lignes) |
| Un sort lancé plus haut, à côté d'un natif | 76 paires |
| Familles de sorts natifs | 64 (849 paires de sorts) |
| Paires qui ne diffèrent que par un seul cercle | **3** dans une même famille, **1** où c'est l'Impact lui-même qui change |
| Paires que l'écriture sépare | 40 |
| Sorts qui blessent ou soignent | 107 (193 montants) |

## Ce qui m'a surpris

1. **Presque aucune paire à un seul cercle.** La preuve que tu voulais prendre pour principale est mince : quatre paires de sorts, dont une entre deux tours de magie. Avec deux à quatre cercles de différence, il y en a 23 de plus (partie 3.2).
2. **L'écriture sépare des sorts jumeaux.** À la lecture, 40 paires font la même chose dans la 5e mais n'ont pas le même verbe ou le même mot principal : Trait de feu et Décharge occulte, Peau de pierre et Protection contre l'énergie, Boule de feu et Boule de feu à explosion retardée (partie 3.4).
3. **Le plein domine.** 763 degrés sur 1 237 sont au plein, et 103 mots sur 155 n'ont jamais d'autre valeur. « Peur » est de ceux-là (32 cercles), alors que RD-06 lui prévoit une échelle.
4. **L'Interaction de la pile est partout le niveau + 1**, la règle que tu as refusée (annexe D). Une seule exception : Double illusoire, où elle est vide. Pour 149 cercles, cela donne 6, 8 ou 10, qui ne sont pas des degrés.
5. **« Faiblesse » 2 dit au moins deux choses** : le désavantage, et le −1d4 de Fléau. De même « vigueur » 2 (l'avantage) et « renfort » 2 (+1d4) sont au même degré.
6. **L'annexe C ne décrit plus tout à fait les glyphes.** Armure de mage porte « seuil », Bouclier « protection », et Cercle magique « faiblesse » 2 au lieu de 3 (partie 1.3).
7. **La marque « en attente » n'est pas posée pareil pour tous.** « Lenteur » 3 est en attente, « lenteur » 5 et 7 non ; de même pour « charme », « retour » ou « distraction ». Et 255 degrés sous le plein ne sont pas marqués du tout.
8. **Une cible de plus n'a souvent pas de cercle où aller.** Pour 16 clauses qui ajoutent des êtres, il manque un satellite Quantité dans au moins une forme : le glyphe ne dit pas « un seul ».
9. **Un sort lancé plus haut n'est pas toujours au-dessous du natif en dégâts.** Sur les 68 paires qui blessent, la moyenne des dés est au-dessous du natif 42 fois, égale 8 fois, au-dessus 18 fois. Mais la zone est souvent plus petite : Boule de feu au 6e niveau fait 38,5 sur 6 m de rayon, Cercle de mort 28 sur 18 m.

## Les fichiers

| Fichier | Contenu |
|---|---|
| `releve_1.md` | ce rapport |
| `releve_1_annexes.md` | A : trois exemples par mot à degré, avec la clause de la source ; B : les 64 familles, cercle par cercle ; C : tous les mots, critère par critère |
| `releve_cercles.csv` et `.json` | les 8130 cercles, un par ligne (le CSV s'ouvre dans Excel) |
| `exemples_de_degres.json`, `clauses_superieures.json`, `lances_plus_haut.json`, `paires.json`, `degats_et_soins.json` | les données des autres parties |

Les programmes du relevé sont dans le dépôt, dossier `bareme/`, à part du moteur.

## 1. Les cercles qui portent une valeur

### 1.1 Ce que comptent les valeurs

| Ce que la valeur compte | Cercles | Sorts | Dans quel cercle |
|---|---|---|---|
| degré | 1237 | 289 | impact (1237) |
| nombre de conditions | 1130 | 318 | condition (1130) |
| barrières franchies | 1109 | 309 | cible (1109) |
| durée | 987 | 319 | durée (987) |
| distance | 585 | 319 | localisation (585) |
| Interaction (en attente) | 547 | 319 | interaction (547) |
| durée d'incantation | 535 | 319 | composante (535) |
| prix ou quantité de matière | 337 | 185 | composante (337) |
| proportion | 297 | 103 | forme (297) |
| nombre (le format ne dit pas : montant ou quantité) | 282 | 137 | impact (282) |
| nombre d'apparences | 251 | 126 | cosmétique (251) |
| quantité | 239 | 106 | quantité (239) |
| silhouette | 196 | 103 | forme (196) |
| mesure : diamètre | 141 | 66 | ampleur (141) |
| mesure : distance | 136 | 70 | ampleur (136) |
| mesure : côté | 85 | 40 | ampleur (85) |
| mesure : longueur | 25 | 23 | ampleur (25) |
| mesure : hauteur | 8 | 7 | ampleur (8) |
| mesure en mètres | 3 | 1 | impact (3) |

Où ils sont : pile 3591 ; satellite 2491 ; orbite 1487 ; pile d'un médaillon ou d'une petite pile 317 ; anneau de satellite complexe 218 ; pile (ancrage) 26.

### 1.2 Les mots qui portent un degré (RD-12)

Le mot qui porte le degré est le premier du cercle (RC-35 : le mot de l'échelle d'abord). « En attente » : le cercle est marqué provisoire dans les données. Les combinaisons de mots, une par une, sont dans `releve_cercles.csv`.

**Les 52 mots employés à un autre degré que le plein** :

| Mot | Cercles | Sorts | Degrés employés | En attente | Niv. min | Niv. max |
|---|---|---|---|---|---|---|
| **barrière** | 90 | 22 | 9 (×7), plein (×83) | — | 1 | 9 |
| **faiblesse** | 61 | 32 | 1 (×2), 2 (×49), 3, 5, 7 (×6), 9, plein | 59 | 0 | 9 |
| **savoir** | 53 | 28 | 2 (×8), 4 (×11), 5 (×7), 7 (×8), 9 (×6), plein (×13) | — | 0 | 9 |
| **injonction** | 42 | 17 | 5 (×8), 7 (×34) | — | 1 | 7 |
| **lenteur** | 34 | 21 | 3 (×2), 5 (×28), 7 (×3), plein | 2 | 0 | 9 |
| **vigueur** | 31 | 22 | 2 (×31) | 31 | 0 | 9 |
| **entrave** | 23 | 13 | 7, 9 (×20), plein (×2) | — | 1 | 9 |
| **apparence** | 17 | 11 | 2 (×7), 4 (×4), 5, 9 (×3), plein (×2) | — | 0 | 8 |
| **climat** | 17 | 10 | 2 (×4), 4 (×11), 7 (×2) | — | 1 | 9 |
| **obscurité** | 17 | 10 | 7 (×14), 9 (×3) | 17 | 1 | 9 |
| **résistance** | 14 | 9 | 5 (×14) | — | 2 | 9 |
| **langue** | 12 | 8 | 4 (×6), 5 (×4), plein (×2) | — | 1 | 5 |
| **image** | 11 | 5 | 1 (×9), 2, 3 | 11 | 0 | 6 |
| **pénombre** | 11 | 4 | 2 (×11) | 11 | 2 | 6 |
| **prison** | 10 | 4 | 7 (×5), plein (×5) | — | 3 | 9 |
| **seuil** | 10 | 6 | 1 (×3), 2, 3 (×5), 5 | 10 | 1 | 8 |
| **téléportation** | 10 | 5 | 9 (×2), plein (×8) | — | 2 | 7 |
| **lueur** | 9 | 6 | 2 (×9) | 9 | 0 | 6 |
| **effroi** | 8 | 7 | 5 (×3), 7 (×5) | — | 3 | 9 |
| **retour** | 8 | 6 | 3, 5 (×2), 7, plein (×4) | 4 | 3 | 9 |
| **protection** | 7 | 6 | 1 (×4), 3 (×3) | 7 | 1 | 6 |
| **renfort** | 7 | 7 | 1 (×2), 2 (×3), 3, plein | 6 | 0 | 5 |
| **renversement** | 7 | 6 | 2, 5 (×6) | 7 | 1 | 8 |
| **verrou** | 7 | 2 | 5 (×7) | 7 | 2 | 6 |
| **charme** | 6 | 5 | 4 (×4), plein (×2) | 4 | 1 | 9 |
| **double** | 6 | 5 | 7 (×3), 9, plein (×2) | — | 2 | 9 |
| **hostilité** | 6 | 2 | 4 (×6) | 6 | 5 | 6 |
| **mort** | 6 | 5 | 9 (×6) | — | 4 | 9 |
| **stature** | 6 | 3 | 4 (×4), plein (×2) | 4 | 4 | 9 |
| **suggestion** | 6 | 4 | 4 (×6) | — | 2 | 6 |
| **invisibilité** | 5 | 4 | 9 (×2), plein (×3) | — | 2 | 7 |
| **lumière** | 5 | 4 | 2 (×5) | 5 | 0 | 5 |
| **souvenir** | 5 | 2 | 4 (×5) | 5 | 5 | 5 |
| **éveil** | 5 | 2 | sans valeur (×5) | 5 | 2 | 5 |
| **chaleur** | 4 | 3 | 3, 5 (×2), 9 | — | 0 | 7 |
| **forme** | 4 | 4 | 9 (×4) | — | 3 | 9 |
| **sommeil** | 4 | 4 | 9 (×3), plein | — | 1 | 9 |
| **étourdissement** | 4 | 4 | 9 (×4) | — | 5 | 8 |
| **distraction** | 3 | 3 | 3, plein (×2) | 1 | 3 | 9 |
| **confusion** | 2 | 2 | 7 (×2) | — | 4 | 5 |
| **folie** | 2 | 2 | 9 (×2) | — | 5 | 7 |
| **hâte** | 2 | 2 | 3 (×2) | 2 | 1 | 3 |
| **oubli** | 2 | 2 | 4 (×2) | — | 5 | 9 |
| **cage** | 1 | 1 | 5 | 1 | 4 | 4 |
| **discorde** | 1 | 1 | 5 | — | 7 | 7 |
| **douleur** | 1 | 1 | 5 | — | 7 | 7 |
| **désespoir** | 1 | 1 | 5 | — | 7 | 7 |
| **force** | 1 | 1 | 4 | 1 | 5 | 5 |
| **illusion** | 1 | 1 | 4 | 1 | 3 | 3 |
| **savoirfaire** | 1 | 1 | 5 | 1 | 2 | 2 |
| **secousse** | 1 | 1 | 1 | 1 | 0 | 0 |
| **épuisement** | 1 | 1 | 2 | 1 | 5 | 5 |

**Les 103 mots employés seulement au plein** (binaires au sens de RC-36, ou jamais gradués jusqu'ici : le relevé ne tranche pas) :

| Mot | Cercles | Sorts | Niv. min | Niv. max |
|---|---|---|---|---|
| création | 47 | 27 | 0 | 9 |
| immunité | 47 | 26 | 0 | 9 |
| sans | 45 | 26 | 0 | 9 |
| peur | 32 | 4 | 1 | 5 |
| appel | 29 | 10 | 1 | 9 |
| aveuglement | 26 | 16 | 1 | 9 |
| lien | 20 | 13 | 1 | 9 |
| domination | 17 | 11 | 1 | 9 |
| allure | 14 | 12 | 1 | 8 |
| recul | 14 | 8 | 1 | 7 |
| vision | 14 | 10 | 1 | 9 |
| surdité | 13 | 9 | 1 | 9 |
| vol | 13 | 11 | 0 | 7 |
| exil | 12 | 8 | 4 | 9 |
| passage | 12 | 10 | 3 | 9 |
| message | 11 | 6 | 0 | 6 |
| animation | 10 | 6 | 3 | 7 |
| maladie | 10 | 9 | 1 | 9 |
| régénération | 10 | 4 | 6 | 9 |
| sens | 9 | 7 | 1 | 6 |
| rappel | 8 | 6 | 1 | 9 |
| dissipation | 7 | 4 | 2 | 8 |
| poison | 7 | 6 | 1 | 9 |
| portail | 7 | 5 | 2 | 9 |
| pétrification | 7 | 4 | 5 | 9 |
| malédiction | 6 | 4 | 3 | 9 |
| mesure | 6 | 1 | 9 | 9 |
| métamorphose | 6 | 4 | 1 | 9 |
| saisie | 6 | 6 | 2 | 8 |
| écart | 6 | 1 | 7 | 7 |
| égarement | 6 | 1 | 6 | 6 |
| conservation | 5 | 5 | 2 | 9 |
| extinction | 5 | 5 | 0 | 6 |
| façonnage | 5 | 4 | 4 | 6 |
| partage | 5 | 3 | 2 | 4 |
| puissance | 5 | 5 | 4 | 9 |
| suspension | 5 | 4 | 2 | 8 |
| vie | 5 | 4 | 5 | 9 |
| capteur | 4 | 3 | 3 | 5 |
| destruction | 4 | 2 | 1 | 6 |
| direction | 4 | 4 | 2 | 8 |
| extension | 4 | 1 | 5 | 5 |
| vulnérabilité | 4 | 2 | 5 | 6 |
| alerte | 3 | 2 | 1 | 4 |
| arrêt | 3 | 2 | 3 | 9 |
| conduit | 3 | 1 | 1 | 1 |
| croissance | 3 | 2 | 3 | 8 |
| lâcher | 3 | 3 | 2 | 7 |
| ouïe | 3 | 3 | 3 | 7 |
| paralysie | 3 | 3 | 2 | 5 |
| perte | 3 | 3 | 4 | 9 |
| sort | 3 | 3 | 3 | 6 |
| traversée | 3 | 3 | 3 | 4 |
| énergie | 3 | 3 | 0 | 2 |
| (sans mot) | 2 | 1 | 6 | 6 |
| allumage | 2 | 2 | 0 | 0 |
| attraction | 2 | 1 | 8 | 8 |
| chute | 2 | 2 | 5 | 8 |
| déplacement | 2 | 1 | 5 | 5 |
| détournement | 2 | 2 | 1 | 2 |
| effacement | 2 | 1 | 1 | 1 |
| lancer | 2 | 2 | 6 | 7 |
| lévitation | 2 | 2 | 2 | 2 |
| nausée | 2 | 2 | 3 | 6 |
| ouverture | 2 | 2 | 0 | 2 |
| précision | 2 | 1 | 4 | 4 |
| souffle | 2 | 2 | 2 | 3 |
| souhait | 2 | 1 | 9 | 9 |
| stase | 2 | 2 | 7 | 9 |
| agonie | 1 | 1 | 0 | 0 |
| blessure | 1 | 1 | 8 | 8 |
| dissimulation | 1 | 1 | 3 | 3 |
| escalade | 1 | 1 | 2 | 2 |
| espèce | 1 | 1 | 5 | 5 |
| fissure | 1 | 1 | 8 | 8 |
| floraison | 1 | 1 | 0 | 0 |
| fusion | 1 | 1 | 3 | 3 |
| goût | 1 | 1 | 0 | 0 |
| gravité | 1 | 1 | 7 | 7 |
| greffe | 1 | 1 | 7 | 7 |
| intangible | 1 | 1 | 3 | 3 |
| marche | 1 | 1 | 3 | 3 |
| marque | 1 | 1 | 6 | 6 |
| mouvement | 1 | 1 | 5 | 5 |
| nage | 1 | 1 | 2 | 2 |
| possession | 1 | 1 | 6 | 6 |
| propreté | 1 | 1 | 0 | 0 |
| rebond | 1 | 1 | 6 | 6 |
| ruine | 1 | 1 | 8 | 8 |
| réparation | 1 | 1 | 0 | 0 |
| réponse | 1 | 1 | 3 | 3 |
| répétition | 1 | 1 | 9 | 9 |
| réserve | 1 | 1 | 5 | 5 |
| silence | 1 | 1 | 2 | 2 |
| statue | 1 | 1 | 5 | 5 |
| sursis | 1 | 1 | 3 | 3 |
| séisme | 1 | 1 | 8 | 8 |
| tache | 1 | 1 | 0 | 0 |
| transfert | 1 | 1 | 1 | 1 |
| vue | 1 | 1 | 3 | 3 |
| échange | 1 | 1 | 0 | 0 |
| éclat | 1 | 1 | 7 | 7 |
| élévation | 1 | 1 | 3 | 3 |

### 1.3 Les valeurs provisoires ou en attente

766 cercles portent la marque « en attente » : 219 degrés d'Impact et 547 Interactions.

**Les degrés d'Impact en attente :**

| Mot | Valeur provisoire | Cercles | Sorts | Lesquels |
|---|---|---|---|---|
| cage | 5 | 1 | 1 | Contrôle de l'eau |
| charme | 4 | 4 | 3 | Amitié avec les animaux, Éveil, Charme-personne |
| distraction | 3 | 1 | 1 | Tempête vengeresse |
| faiblesse | 1 | 2 | 2 | Scrutation, Lenteur |
| faiblesse | 2 | 49 | 28 | Fléau, Malédiction, Flétrissement, Flou, Contact glacial, Contagion et 22 autres |
| faiblesse | 3 | 1 | 1 | Scrutation |
| faiblesse | 5 | 1 | 1 | Scrutation |
| faiblesse | 7 | 6 | 1 | Souhait |
| force | 4 | 1 | 1 | Main magique |
| hostilité | 4 | 6 | 2 | Invocation d'élémentaire, Invocation de fée |
| hâte | 3 | 2 | 2 | Repli expéditif, Hâte |
| illusion | 4 | 1 | 1 | Image majeure |
| image | 1 | 9 | 3 | Protections et sceaux, Illusion mineure, Prestidigitation |
| image | 2 | 1 | 1 | Image silencieuse |
| image | 3 | 1 | 1 | Illusion programmée |
| lenteur | 3 | 2 | 2 | Rayon de givre, Lenteur |
| lueur | 2 | 9 | 6 | Flamme éternelle, Lumières dansantes, Lumière du jour, Protections et sceaux, Lumière, Flammes |
| lumière | 2 | 5 | 4 | Lumière du jour, Sanctification, Lumière, Flammes |
| obscurité | 7 | 14 | 8 | Brume mortelle, Nappe de brouillard, Protections et sceaux, Nuage incendiaire, Tempête de neige, Nuage puant et 2 autres |
| obscurité | 9 | 3 | 2 | Ténèbres, Sanctification |
| protection | 1 | 4 | 4 | Main magique, Hâte, Bouclier de la foi, Lien de protection |
| protection | 3 | 3 | 2 | Barrière de lames, Bouclier |
| pénombre | 2 | 11 | 4 | Protections et sceaux, Fléau d'insectes, Petite hutte, Toile d'araignée |
| renfort | 1 | 2 | 2 | Modification d'apparence, Arme magique |
| renfort | 2 | 3 | 3 | Bénédiction, Assistance, Résistance |
| renfort | 3 | 1 | 1 | Scrutation |
| renversement | 2 | 1 | 1 | Contrôle de l'eau |
| renversement | 5 | 6 | 5 | Tremblement de terre, Graisse, Fou rire, Fusion dans la pierre, Tempête de neige |
| retour | 3 | 1 | 1 | Retour à la vie |
| retour | 5 | 2 | 2 | Rappel à la vie, Réincarnation |
| retour | 7 | 1 | 1 | Résurrection |
| savoirfaire | 5 | 1 | 1 | Passage sans trace |
| secousse | 1 | 1 | 1 | Thaumaturgie |
| seuil | 1 | 3 | 1 | Mur de glace |
| seuil | 2 | 1 | 1 | Armure de mage |
| seuil | 3 | 5 | 3 | Peau d'écorce, Éloquence, Mur de pierre |
| seuil | 5 | 1 | 1 | Main magique |
| souvenir | 4 | 5 | 2 | Songe, Modification de mémoire |
| stature | 4 | 4 | 1 | Insecte géant |
| verrou | 5 | 7 | 2 | Verrou magique, Protections et sceaux |
| vigueur | 2 | 31 | 22 | Aide, Lueur d'espoir, Charme-personne, Domination de bête, Domination de monstre, Domination de personne et 16 autres |
| épuisement | 2 | 1 | 1 | Restauration supérieure |
| éveil | aucune | 5 | 2 | Éveil, Appel de destrier |

**Les Interactions, toutes en attente :**

| Niveau du sort | Place | Valeur | Tracé | Cercles | Sorts |
|---|---|---|---|---|---|
| 0 | pile | 1 | 1 | 46 | 24 |
| 1 | pile | 2 | 2 | 61 | 49 |
| 2 | pile | 3 | 3 | 74 | 54 |
| 3 | pile | 4 | 4 | 82 | 42 |
| 4 | pile | 5 | 5 | 45 | 31 |
| 5 | pile | 6 | 3 + 3 | 79 | 36 |
| 5 | pile | vide | vide | 1 | Double illusoire |
| 6 | pile | 7 | 7 | 57 | 31 |
| 7 | pile | 8 | 4 + 4 | 36 | 20 |
| 8 | pile | 9 | 9 | 22 | 16 |
| 9 | pile | 10 | 5 + 5 | 32 | 15 |
| 2 | satellite (un seuil ou un rang de sort) | 3 | 3 | 2 | Ténèbres |
| 3 | satellite (un seuil ou un rang de sort) | 4 | 4 | 5 | 4 |
| 5 | satellite (un seuil ou un rang de sort) | 5 | 5 | 2 | Sanctification |
| 6 | satellite (un seuil ou un rang de sort) | 6 | 3 + 3 | 2 | Contingence, Globe d'invulnérabilité |
| 9 | satellite (un seuil ou un rang de sort) | 9 | 9 | 1 | Souhait |

**L'annexe C, écriture par écriture, et ce que portent les glyphes aujourd'hui :**

| Annexe C | Degré posé là-bas | Sur les glyphes |
|---|---|---|
| vigueur (Aide, Amélioration des facultés) | 2 | « vigueur » 2, en attente : 31 cercles, 22 sorts |
| vigueur (« avantagé ») | non fixé | le même « vigueur » 2 : rien ne le distingue de la ligne d'avant |
| attaque gênée (Cercle magique) | 3 | « faiblesse » **2**, en attente, sur les dix formes |
| protection · armure (Armure de mage) | 2 | « **seuil** » 2, en attente |
| barrière · attaque (Bouclier) | 3 | « **protection** » 3, en attente |
| cage (Contrôle de l'eau) | 5 | « cage » 5, en attente |
| renversement (Contrôle de l'eau) | 2 | « renversement » 2, en attente ; 5 dans les six autres cercles |
| peur (Sanctification) | à voir avec l'échelle | « peur · charme · conduite » au plein, et « effroi » 5 dans la forme de la peur : **aucun n'est marqué en attente** |
| toutes les Interactions | valeur d'aujourd'hui | 547 cercles, tous en attente |

### 1.4 Le même mot, tantôt degré, tantôt nombre (RO-01)

D'abord les mots qui sont eux-mêmes en tête du cercle des deux côtés ; ensuite ceux qui ne font que passer (en second, ils précisent un autre mot).

**En tête des deux côtés : 11 mots**

| Mot | Degré : cercles (sorts) | Exemples | Nombre : cercles (sorts) | Exemples |
|---|---|---|---|---|
| (sans mot) | 2 (1) | sans mot : plein (×2) | 141 (65) | sans mot : 35 (×31) ; sans mot : 28 (×13) ; sans mot : 23 (×11) ; sans mot : 14 (×10) ; sans mot : 25 (×8) ; … |
| vie | 7 (5) | « vie » plein (×5) ; « perte · vie · espérance » plein ; « perte · vie · espérance · délivrance » plein | 38 (26) | « chaque · vie » 5 (×5) ; « vie » 1 (×4) ; « vie » 30 (×3) ; « seuil · vie » 1 (×2) ; « vie » 40 (×2) ; … |
| puissance | 5 (5) | « puissance · mesure » plein (×5) | 39 (15) | « puissance » 5 (×4) ; « puissance » 6 (×4) ; « puissance » 1 (×3) ; « puissance · fractionné » 4 (×3) ; « puissance · fractionné » 2 (×3) ; … |
| allure | 14 (12) | « allure » plein (×7) ; « allure · origine » plein (×2) ; « allure · recul · sol » plein ; « allure · saut » plein ; « allure · suivi » plein ; … | 1 (1) | « allure · fractionné » 2 |
| seuil | 10 (6) | « seuil » 3 (×5) ; « seuil » 1 (×3) ; « seuil » 5 ; « seuil » 2 | 3 (3) | « seuil · vie » 1 (×2) ; « seuil » 5 |
| blessure | 10 (7) | « immunité · blessure » plein (×6) ; « résistance · blessure · ordinaire » 5 ; « blessure · charme » plein ; « résistance · blessure » 5 ; « partage · blessure » plein | 2 (2) | « blessure » 60 ; « blessure · fractionné » 2 |
| stature | 6 (3) | « stature · gigantesque » 4 (×4) ; « stature » plein ; « stature · mesure » plein | 2 (1) | « stature · multiplié » 2 ; « stature · fractionné » 2 |
| réserve | 1 (1) | « réserve · mesure » plein | 6 (3) | « réserve » 30 (×3) ; « réserve » 1 ; « réserve » 90 ; « réserve » 180 |
| chaleur | 4 (3) | « chaleur » 5 (×2) ; « chaleur » 9 ; « chaleur » 3 | 1 (1) | « chaleur » 1 à 9 |
| perte | 3 (3) | « perte · vie · espérance » plein ; « perte » plein ; « perte · vie · espérance · délivrance » plein | 1 (1) | « perte · vie · espérance · maladie » 49 |
| élévation | 1 (1) | « élévation » plein | 1 (1) | « élévation » 6 |

**Les autres : 11 mots**

| Mot | Degré : cercles (sorts) | Exemples | Nombre : cercles (sorts) | Exemples |
|---|---|---|---|---|
| maladie | 19 (9) | « maladie · délivrance » plein (×4) ; « faiblesse · maladie · fièvre » 2 (×2) ; « maladie » plein (×2) ; « maladie · ordinaire · délivrance » plein (×2) ; « faiblesse · maladie · pourriture » 2 ; … | 1 (1) | « perte · vie · espérance · maladie » 49 |
| choc | 1 (1) | « résistance · choc · perce · tranchant · ordinaire » 5 | 16 (10) | « choc » 7 (×2) ; « choc » 9 (×2) ; « choc » 50 (×2) ; « choc » 13 ; « choc » 8 ; … |
| bête | 4 (4) | « métamorphose · bête » plein (×2) ; « forme · bête » 9 ; « langue · bête » 5 | 8 (3) | « puissance · fractionné · compagnon · bête » 8 (×3) ; « puissance · bête » 1 ; « puissance · fractionné · bête » 4 ; « puissance · fractionné · bête » 2 ; « puissance · bête » 2 ; … |
| perce | 1 (1) | « résistance · choc · perce · tranchant · ordinaire » 5 | 5 (4) | « perce » 32 (×2) ; « perce » 18 ; « perce · morsure · criquet » 22 ; « perce » 5 |
| espérance | 2 (2) | « perte · vie · espérance » plein ; « perte · vie · espérance · délivrance » plein | 3 (3) | « vie · espérance » 5 ; « perte · vie · espérance · maladie » 49 ; « vie · espérance » 11 |
| tranchant | 1 (1) | « résistance · choc · perce · tranchant · ordinaire » 5 | 4 (2) | « tranchant » 33 (×2) ; « tranchant » 32 (×2) |
| mortvivant | 2 (2) | « immunité · mortvivant » plein (×2) | 2 (2) | « puissance · fractionné · mortvivant » 4 (×2) |
| nourriture | 1 (1) | « création · nourriture » plein | 3 (3) | « nourriture » 15 ; « nourriture » 1 ; « nourriture · multiplié » 2 |
| monture | 1 (1) | « création · monture » plein | 3 (1) | « puissance · fractionné · monture » 2 (×3) |
| tentacule | 1 (1) | « entrave · tentacule » 9 | 1 (1) | « choc · tentacule » 11 |
| saut | 1 (1) | « allure · saut » plein | 1 (1) | « saut · multiplié » 3 |

## 2. Les clauses « aux niveaux supérieurs »

90 sorts sur 319 ont une telle clause ; 98 lignes, parce que certains font grandir deux choses. Rappel de ta consigne : ce sont des planchers, pas des prix.

| Ce qui grandit | Lignes | Dont régulier (pareil à chaque niveau) | Dont le cercle manque sur le glyphe |
|---|---|---|---|
| dégâts | 37 | 35 | — |
| cible | 14 | 14 | 11 |
| durée | 11 | 2 | — |
| êtres appelés ou animés | 10 | 5 | 5 |
| soin | 6 | 6 | — |
| zone | 5 | 5 | — |
| seuil de sort | 4 | 4 | — |
| concentration | 2 | 0 | — |
| nombre de coups | 2 | 2 | — |
| points de vie touchés | 2 | 2 | — |
| vie provisoire ou maximale | 2 | 2 | — |
| bonus | 1 | 0 | — |
| ancienneté du souvenir | 1 | 0 | — |
| quantité de matière | 1 | 1 | — |

### 2.1 Dégâts

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Blessure | Avec un emplacement de niveau 2 ou plus, les dégâts augmentent de 1d10 par niveau au-dessus du 1er. | +1d10 par niveau | Impact | 17 (9 + 5 + 3) [ténébreux] | — |
| 1 | Mains brûlantes | Avec un emplacement de niveau 2 ou plus, les dégâts augmentent de 1d6 par niveau au-dessus du 1er. | +1d6 par niveau | Impact | 11 (7 + 4) « embrasement » [feu] (assuré) | — |
| 1 | Représailles astrales | À partir du 2e niveau, les dégâts augmentent de 1d10 par niveau d'emplacement au-delà du 1er. | +1d10 par niveau | Impact | 11 (7 + 4) [feu] (assuré) | — |
| 1 | Vague tonnante | À partir du 2e niveau, les dégâts augmentent de 1d8 par niveau d'emplacement au-delà du 1er. | +1d8 par niveau | Impact | 9 [Orage · fracas] (assuré) | — |
| 1 | Éclair traçant | À partir du 2e niveau, les dégâts augmentent de 1d6 par niveau d'emplacement au-delà du 1er. | +1d6 par niveau | Impact | 14 (7 + 7) [lumineux] | — |
| 2 | Arme spirituelle | Avec un emplacement de niveau 3 ou plus, les dégâts augmentent de 1d8 tous les deux niveaux au-dessus du 2e. | +1d8 tous les deux niveaux | Impact | 8 (4 + 4) | La source dit « niveau 3 ou plus », mais l'ajout se compte tous les deux niveaux au-dessus du 2e. |
| 2 | Chauffer le métal | À partir du 3e niveau, les dégâts augmentent de 1d8 par niveau d'emplacement au-delà du 2e. | +1d8 par niveau | Impact | 9 [feu] (imparable) | Le cercle « chaleur » de l'objet porte la même valeur que « brulure », mais la clause ne parle que des dégâts. |
| 2 | Châtiment marquant | À partir du 3e niveau, les dégâts supplémentaires augmentent de 1d6 par niveau d'emplacement au-delà du 2e. | +1d6 par niveau | Impact | 7 [lumineux] | — |
| 2 | Faisceau astral | Avec un emplacement de niveau 3 ou plus, les dégâts augmentent de 1d10 par niveau au-dessus du 2e. | +1d10 par niveau | Impact | 11 (7 + 4) [lumineux] (assuré) | Coquille de la source : « 1dl0 » (lettre l) pour « 1d10 ». |
| 2 | Flèche acide | Avec un emplacement de niveau 3 ou plus, les dégâts (immédiats et suivants) augmentent de 1d4 par niveau au-dessus du 2e. | +1d4 par niveau aux dégâts immédiats et +1d4 par niveau aux dégâts suivants | Impact | 10 (5 + 5) [Acide sulfurique] (assuré) ; 5 [Acide sulfurique] | L'ajout va aux deux cercles à la fois. |
| 2 | Fracassement | Avec un emplacement de niveau 3 ou plus, les dégâts augmentent de 1d8 par niveau au-dessus du 2e. | +1d8 par niveau | Impact | 14 (7 + 7) [Orage · fracas] (assuré) | Phrase de la source mal formée : « for each level of higher spell slot 2 », lu « par niveau au-dessus du 2e ». |
| 2 | Lame de feu | Avec un emplacement de niveau 4 ou plus, les dégâts augmentent de 1d6 tous les deux niveaux au-dessus du 2e. | +1d6 tous les deux niveaux | Impact | 11 (7 + 4) [feu] | — |
| 2 | Sphère de feu | À partir du 3e niveau, les dégâts augmentent de 1d6 par niveau d'emplacement au-delà du 2e. | +1d6 par niveau | Impact | 7 « embrasement » [feu] (assuré) | — |
| 3 | Appel de la foudre | Avec un emplacement de niveau 4 ou plus, les dégâts augmentent de 1d10 par niveau au-dessus du 3e. | +1d10 par niveau | Impact | 17 (9 + 5 + 3) [Foudre] (assuré) ; 22 (9 + 9 + 4) [Foudre] (assuré) | — |
| 3 | Boule de feu | Avec un emplacement de niveau 4 ou plus, les dégâts augmentent de 1d6 par niveau au-dessus du 3e. | +1d6 par niveau | Impact | 28 (7 × 4) « embrasement » [feu] (assuré) | — |
| 3 | Caresse du vampire | À partir du 4e niveau, les dégâts augmentent de 1d6 par niveau d'emplacement au-delà du 3e. | +1d6 par niveau | Impact | 11 (7 + 4) [ténébreux] | Le soin (cercle « vie ») vaut la moitié des dégâts : il suit. |
| 3 | Esprits gardiens | Avec un emplacement de niveau 4 ou plus, les dégâts augmentent de 1d8 par niveau au-dessus du 3e. | +1d8 par niveau | Impact | 14 (7 + 7) [lumineux] (assuré) ; 14 (7 + 7) [ténébreux] (assuré) | — |
| 3 | Glyphe de garde | À partir du 4e niveau, les dégâts des runes explosives augmentent de 1d8 par niveau d'emplacement au-delà du 3e. | +1d8 par niveau | Impact | 23 (9 + 7 + 7) [Acide sulfurique] (assuré) ; 23 (9 + 7 + 7) [Éclair] (assuré) ; 23 (9 + 7 + 7) [feu] (assuré) ; … (5 valeurs) | Ne vaut que pour les runes explosives, pas pour la forme « Sort gardé ». |
| 3 | Éclair | À partir du 4e niveau, les dégâts augmentent de 1d6 par niveau d'emplacement au-delà du 3e. | +1d6 par niveau | Impact | 28 (7 × 4) « embrasement » [Éclair] (assuré) | — |
| 4 | Assassin imaginaire | Avec un emplacement de niveau 5 ou plus, les dégâts augmentent de 1d10 par niveau au-dessus du 4e. | +1d10 par niveau | Impact | 22 (9 + 9 + 4) | — |
| 4 | Flétrissement | À partir du 5e niveau, les dégâts augmentent de 1d8 par niveau d'emplacement au-delà du 4e. | +1d8 par niveau | Impact | 36 (9 × 4) « dessèchement » [ténébreux] (assuré) | Contre une plante, les dés sont au maximum : le cercle « surcroit » suit. Coquille dans la source : « 5th level of higher » pour « or higher ». |
| 4 | Mur de feu | Avec un emplacement de niveau 5 ou plus, les dégâts augmentent de 1d8 par niveau au-dessus du 4e. | +1d8 par niveau | Impact | 23 (9 + 7 + 7) [feu] (assuré) ; 23 (9 + 7 + 7) [feu] (imparable) | La clause dit « les dégâts » sans distinguer : ceux de l'apparition et ceux de chaque tour sont tous deux portés par un cercle. |
| 4 | Tempête de grêle | À partir du 5e niveau, les dégâts contondants augmentent de 1d8 par niveau d'emplacement au-delà du 4e. | +1d8 par niveau | Impact | 9 « choc » (assuré) | Seuls les dégâts contondants grandissent, pas les dégâts de froid. |
| 5 | Brume mortelle | Avec un emplacement de niveau 6 ou plus, les dégâts augmentent de 1d8 par niveau au-dessus du 5e. | +1d8 par niveau | Impact | 23 (9 + 7 + 7) [Ammoniac] (assuré) | — |
| 5 | Colonne de flamme | Avec un emplacement de niveau 6 ou plus, les dégâts de feu ou les dégâts radiants (au choix) augmentent de 1d6 par niveau au-dessus du 5e. | +1d6 par niveau, au feu ou au radiant, au choix | Impact | 14 (7 + 7) [feu] (assuré) ; 14 (7 + 7) [lumineux] (assuré) | L'ajout va à l'un ou à l'autre des deux cercles, au choix, pas aux deux à la fois. |
| 5 | Cône de froid | Avec un emplacement de niveau 6 ou plus, les dégâts augmentent de 1d8 par niveau au-dessus du 5e. | +1d8 par niveau | Impact | 36 (9 × 4) [Glace] (assuré) | — |
| 5 | Fléau d'insectes | Avec un emplacement de niveau 6 ou plus, les dégâts augmentent de 1d10 par niveau au-dessus du 5e. | +1d10 par niveau | Impact | 22 (9 + 9 + 4) « perce · morsure · criquet » (assuré) | — |
| 5 | Main magique | À partir du 6e niveau, les dégâts du poing serré augmentent de 2d8 par niveau d'emplacement au-delà du 5e. | +2d8 par niveau | Impact | 18 (9 + 9) | Ne vaut que pour l'option du poing serré. |
| 5 | Main magique | À partir du 6e niveau, les dégâts de la main qui agrippe augmentent de 2d6 par niveau d'emplacement au-delà du 5e. | +2d6 par niveau | Impact | 10 (5 + 5) « choc » | Ne vaut que pour l'option de la main qui agrippe, quand elle broie sa cible. |
| 6 | Cercle de mort | À partir du 7e niveau, les dégâts augmentent de 2d6 par niveau d'emplacement au-delà du 6e. | +2d6 par niveau | Impact | 28 (7 × 4) [ténébreux] (assuré) | — |
| 6 | Désintégration | À partir du 7e niveau, les dégâts augmentent de 3d6 par niveau d'emplacement au-delà du 6e. | +3d6 par niveau | Impact | 75 (5 × 5 × 3) | Ne vaut que pour la forme « Créature » : la forme « Chose » n'a pas de dégâts. |
| 6 | Mur d'épines | À partir du 7e niveau, les dégâts perforants de l'apparition du mur augmentent de 1d8 par niveau d'emplacement au-delà du 6e. | +1d8 par niveau | Impact | 32 (4 × 4 × 2) « perce » (assuré) | La source dit que les deux types de dégâts augmentent chacun de 1d8. |
| 6 | Mur d'épines | À partir du 7e niveau, les dégâts tranchants subis dans le mur augmentent de 1d8 par niveau d'emplacement au-delà du 6e. | +1d8 par niveau | Impact | 32 (4 × 4 × 2) « tranchant » (assuré) | La source dit que les deux types de dégâts augmentent chacun de 1d8. |
| 6 | Mur de glace | À partir du 7e niveau, les dégâts du mur à son apparition augmentent de 2d6 par niveau d'emplacement au-delà du 6e. | +2d6 par niveau | Impact | 35 (7 × 5) [Glace] (assuré) | — |
| 6 | Mur de glace | À partir du 7e niveau, les dégâts subis en traversant la nappe d'air glacial augmentent de 1d6 par niveau d'emplacement au-delà du 6e. | +1d6 par niveau | Impact | 18 (9 + 9) [Glace] (assuré) | — |
| 6 | Sphère glacée | Avec un emplacement de niveau 7 ou plus, les dégâts augmentent de 1d6 par niveau au-dessus du 6e. | +1d6 par niveau | Impact | 35 (7 × 5) [Glace] (assuré) | — |
| 7 | Boule de feu à explosion retardée | Avec un emplacement de niveau 8 ou plus, les dégâts de base augmentent de 1d6 par niveau au-dessus du 7e. | +1d6 aux dégâts de base par niveau | Impact | 42 (7 × 3 × 2) « embrasement » [feu] (assuré) | Seuls les dégâts de base grandissent, pas l'ajout de chaque tour d'attente. |

### 2.2 Cible

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Bénédiction | À partir du 2e niveau, une créature de plus par niveau d'emplacement au-delà du 1er. | +1 cible par niveau | Quantité, satellite de Cible | 3 | — |
| 1 | Charme-personne | À partir du 2e niveau, une créature de plus par niveau d'emplacement au-delà du 1er ; elles doivent être à 9 m au plus les unes des autres. | +1 cible par niveau | Cible | 3 « psyché » | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. Aucun cercle ne porte l'écart de 9 m entre les cibles. |
| 1 | Fléau | Avec un emplacement de niveau 2 ou plus, on peut viser une créature de plus par niveau au-dessus du 1er. | +1 cible par niveau | Quantité, satellite de Cible | 3 | — |
| 1 | Grande foulée | Avec un emplacement de niveau 2 ou plus, on peut viser une créature de plus par niveau au-dessus du 1er. | +1 cible par niveau | Cible | 2 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter ; la source écrit « each spell slot above 1st » au lieu de « each slot level above 1st ». |
| 1 | Injonction | À partir du 2e niveau, une créature de plus par niveau d'emplacement au-delà du 1er ; elles doivent être à 9 m au plus les unes des autres. | +1 cible par niveau | Cible | 3 « psyché » | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. Aucun cercle ne porte l'écart de 9 m entre les cibles. |
| 2 | Amélioration des facultés | À partir du 3e niveau, une créature de plus par niveau d'emplacement au-delà du 2e. | +1 cible par niveau | Cible | 2 ; 2 « raison » ; 2 « lucidité » ; … (4 valeurs) | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 2 | Cécité/surdité | Avec un emplacement de niveau 3 ou plus, on peut viser une créature de plus par niveau au-dessus du 2e. | +1 cible par niveau | Cible | 3 | Pas de satellite Quantité sur la Cible dans les deux formes : il faudrait l'ajouter. |
| 2 | Immobilisation de personne | À partir du 3e niveau, un humanoïde de plus par niveau d'emplacement au-delà du 2e ; ils doivent être à 9 m au plus les uns des autres. | +1 cible par niveau | Cible | 3 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. Aucun cercle ne porte l'écart de 9 m entre les cibles. |
| 2 | Invisibilité | À partir du 3e niveau, une créature de plus par niveau d'emplacement au-delà du 2e. | +1 cible par niveau | Cible | 2 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 3 | Vol | Avec un emplacement de niveau 4 ou plus, on peut viser une créature de plus par niveau au-dessus du 3e. | +1 cible par niveau | Cible | 2 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 4 | Bannissement | Avec un emplacement de niveau 5 ou plus, on peut viser une créature de plus par niveau au-dessus du 4e. | +1 cible par niveau | Cible | 3 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 5 | Immobilisation de monstre | Avec un emplacement de niveau 6 ou plus, on peut viser une créature de plus par niveau au-dessus du 5e ; les créatures doivent être à 9 m ou moins les unes des autres. | +1 cible par niveau | Cible | 3 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter ; aucun cercle ne porte l'écart de 9 m entre les cibles ; la source écrit « location » pour « slot » et « o f » pour « of ». |
| 6 | Chaîne d'éclairs | Avec un emplacement de niveau 7 ou plus, un éclair de plus bondit de la première cible vers une autre cible par niveau au-dessus du 6e. | +1 éclair, donc +1 cible, par niveau | Quantité, satellite de Cible | 3 | Le cercle touché est la Quantité des autres cibles (la suite), pas celle de la première cible. |
| 7 | Forme éthérée | Avec un emplacement de niveau 8 ou plus, on peut viser jusqu'à trois créatures consentantes (soi compris) par niveau au-dessus du 7e ; elles doivent être à 3 m ou moins du lanceur au moment du sort. | jusqu'à 3 créatures par niveau au-dessus du 7e, lanceur compris (3 au 8e, 6 au 9e) | Cible | 1 | Pas de satellite Quantité sur la Cible : il faudrait l'ajouter ; le lanceur est compris dans le compte, et aucun cercle ne porte la distance de 3 m. |

### 2.3 Durée

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Marque du chasseur | Avec un emplacement de niveau 3 ou 4, on peut garder la concentration jusqu'à 8 heures ; de niveau 5 ou plus, jusqu'à 24 heures. | paliers : 8 heures aux 3e et 4e, 24 heures au 5e et plus | Durée | 1 « heures » | La concentration reste demandée : c'est le temps pendant lequel on peut la garder qui s'allonge. |
| 2 | Messager animal | Avec un emplacement de niveau 3 ou plus, la durée du sort augmente de 48 heures par niveau au-dessus du 2e. | +48 heures par niveau | Durée | 1 « jours » | Coquille de la source : « 3nd level » pour « 3rd level ». |
| 3 | Cercle magique | Avec un emplacement de niveau 4 ou plus, la durée augmente de 1 heure par niveau au-dessus du 3e. | +1 heure par niveau | Durée | 1 « heures » | — |
| 3 | Image majeure | Avec un emplacement de niveau 6 ou plus, le sort dure jusqu'à ce qu'il soit dissipé. | palier : jusqu'à dissipation au 6e et plus | Durée | 10 (5 + 5) « minutes » | — |
| 3 | Malédiction | La durée passe à 10 minutes (4e niveau), 8 heures (5e), 24 heures (7e), puis jusqu'à dissipation (9e). | paliers : 10 minutes au 4e, 8 heures au 5e, 24 heures au 7e, jusqu'à dissipation au 9e | Durée | 1 « minutes » | La source ne dit rien de propre au 6e ni au 8e niveau : le palier d'avant y vaut encore. |
| 4 | Domination de bête | Avec un emplacement du 9e niveau, la durée, avec concentration, passe à 8 heures. | palier : 8 heures au 9e | Durée | 1 « minutes » | La source ne donne rien du 5e au 8e niveau : coquille ou oubli possible. La concentration reste demandée. |
| 5 | Domination de personne | La durée, avec concentration, passe à 10 minutes (6e niveau), 1 heure (7e), 8 heures (8e et plus). | paliers : 10 minutes au 6e, 1 heure au 7e, 8 heures au 8e et au-delà | Durée | 1 « minutes » | La concentration reste demandée. |
| 5 | Lien planaire | La durée passe à 10 jours (6e niveau), 30 jours (7e), 180 jours (8e), un an et un jour (9e). | paliers : 10 jours au 6e, 30 jours au 7e, 180 jours au 8e, un an et un jour au 9e | Durée | 1 « jours » | — |
| 5 | Quête | La durée passe à 1 an (7e ou 8e niveau), puis jusqu'à ce qu'un des sorts cités y mette fin (9e). | paliers : 1 an au 7e et au 8e, sans fin au 9e (jusqu'à l'un des sorts cités) | Durée | 30 (5 × 3 × 2) « jours » | La source ne donne rien pour le 6e niveau. |
| 6 | Suggestion de groupe | La durée passe à 10 jours (7e niveau), 30 jours (8e), un an et un jour (9e). | paliers : 10 jours au 7e, 30 jours au 8e, un an et un jour au 9e | Durée | 1 « jours » | — |
| 8 | Domination de monstre | Avec un emplacement de niveau 9, la durée est : concentration, jusqu'à 8 heures. | palier : 8 heures au 9e | Durée | 1 « heures » | La concentration reste demandée. |

### 2.4 Êtres appelés ou animés

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 3 | Animation des morts | Avec un emplacement de niveau 4 ou plus, on anime deux morts-vivants de plus, ou on reprend le contrôle de deux de plus, par niveau au-dessus du 3e ; chacun vient d'un cadavre ou d'un tas d'os différent. | +2 morts-vivants par niveau | Quantité, satellite de Cible ; Cible | 4 ; 1 « cadavre · os · humanoïde » ; 1 « cadavre · humanoïde » | Pour les formes « Squelette » et « Zombi », pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 3 | Invocation d'animaux | Avec certains emplacements de plus haut niveau, plus de créatures apparaissent : deux fois plus au niveau 5, trois fois plus au niveau 7. | paliers : nombre × 2 au 5e, × 3 au 7e | Quantité, satellite de Impact ; Impact | 2 ; 8 (4 + 4) ; 4 ; … (4 valeurs) | Pour la forme « Un être », pas de satellite Quantité sur l'appel : il faudrait l'ajouter ; la phrase de la source semble coupée à la fin (« with a 7th-level. »). |
| 4 | Invocation d'élémentaires mineurs | Il apparaît deux fois plus de créatures avec un emplacement du 6e niveau, trois fois plus avec un emplacement du 8e. | paliers : nombre × 2 au 6e, × 3 au 8e | Quantité, satellite de Impact ; Impact | 2 ; 8 (4 + 4) ; 4 ; … (4 valeurs) | Dans la forme « Un être », pas de satellite Quantité sur l'appel : il faudrait l'ajouter. |
| 4 | Invocation d'êtres sylvestres | Avec certains emplacements de plus haut niveau, plus de créatures apparaissent : deux fois plus au niveau 6, trois fois plus au niveau 8. | paliers : nombre × 2 au 6e, × 3 au 8e | Quantité, satellite de Impact ; Impact | 2 ; 8 (4 + 4) ; 4 ; … (4 valeurs) | Pour la forme « Un être », pas de satellite Quantité sur l'appel : il faudrait l'ajouter ; la source demande une baie de houx par créature, donc le cercle « baies » suit aussi le nombre. |
| 5 | Animation des objets | Avec un emplacement de niveau 6 ou plus, on peut animer deux objets de plus par niveau au-dessus du 5e. | +2 objets par niveau | Quantité, satellite de Cible ; Cible | 2 ; 5 ; 10 (5 + 5) ; … (4 valeurs) | La source compte un objet moyen pour deux objets, un grand pour quatre, un très grand pour huit ; pour la forme « Un très grand objet », pas de satellite Quantité sur la Cible : il faudrait l'ajouter. |
| 5 | Invocation d'élémentaire | Avec un emplacement de niveau 6 ou plus, le facteur de puissance augmente de 1 par niveau au-dessus du 5e. | +1 de facteur de puissance par niveau | Impact | 5 « puissance » [air] ; 5 « puissance » [eau] ; 5 « puissance » [feu] ; … (4 valeurs) | C'est la puissance de l'être appelé qui grandit, pas le nombre d'êtres. |
| 6 | Création de mort-vivant | On anime ou reprend quatre goules au 7e niveau, cinq au 8e, six au 9e. | +1 goule par niveau | Quantité, satellite de Cible | 3 | La source demande les matières pour chaque cadavre : le cercle « matiere-nombre » suivrait, mais la clause ne le dit pas. |
| 6 | Création de mort-vivant | Au lieu des goules : deux blêmes ou nécrophages au 8e niveau ; trois blêmes ou nécrophages, ou deux momies, au 9e. | paliers : 2 blêmes ou nécrophages au 8e ; 3 blêmes ou nécrophages, ou 2 momies, au 9e | Impact ; Quantité, satellite de Cible ; Cible | 1 « puissance · goule » ; 3 ; 7 « goule » | C'est l'espèce de mort-vivant qui change, au choix, à la place des goules ; le nombre change avec elle. |
| 6 | Invocation de fée | À partir du 7e niveau, l'facteur de puissance augmente de 1 par niveau d'emplacement au-delà du 6e. | +1 d'facteur de puissance par niveau | Impact | 6 (3 + 3) « puissance · bête » ; 6 (3 + 3) « puissance » | C'est la puissance de l'être appelé qui grandit, pas le nombre. |
| 7 | Invocation d'être astral | Avec un emplacement de niveau 9, on appelle un céleste de facteur de puissance 5 ou moins. | palier : facteur de puissance 5 au 9e (au lieu de 4) | Impact | 4 « puissance » | C'est la puissance de l'être appelé qui grandit, pas le nombre d'êtres. |

### 2.5 Soin

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Mot de guérison | Avec un emplacement de niveau 2 ou plus, les soins augmentent de 1d4 par niveau au-dessus du 1er. | +1d4 par niveau | Impact | 6 (3 + 3) « vie » | — |
| 1 | Soins | À partir du 2e niveau, les soins augmentent de 1d8 par niveau d'emplacement au-delà du 1er. | +1d8 par niveau | Impact | 8 (4 + 4) « vie » | — |
| 2 | Prière de guérison | À partir du 3e niveau, les soins augmentent de 1d8 par niveau d'emplacement au-delà du 2e. | +1d8 par niveau | Impact | 12 (7 + 5) « vie » | — |
| 3 | Mot de guérison de groupe | Avec un emplacement de niveau 4 ou plus, les soins augmentent de 1d4 par niveau au-dessus du 3e. | +1d4 par niveau | Impact | 6 (3 + 3) « vie » | — |
| 5 | Soins de groupe | À partir du 6e niveau, les soins augmentent de 1d8 par niveau d'emplacement au-delà du 5e. | +1d8 par niveau | Impact | 17 (9 + 5 + 3) « vie » | — |
| 6 | Guérison | Avec un emplacement de niveau 7 ou plus, les points de vie rendus augmentent de 10 par niveau au-dessus du 6e. | +10 points de vie par niveau | Impact | 70 (7 × 5 × 2) « vie » [lumineux] | — |

### 2.6 Zone

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Création ou destruction d'eau | Ou bien, à partir du 2e niveau, le côté du cube grandit de 1,5 m par niveau d'emplacement au-delà du 1er. | +1,5 m de côté par niveau | Ampleur | 9 « côté · mètres » | Ne vaut que pour les formes en cube : pluie et brouillard détruit. |
| 1 | Nappe de brouillard | À partir du 2e niveau, le rayon du brouillard augmente de 6 m par niveau d'emplacement au-delà du 1er. | +6 m de rayon par niveau | Ampleur | 12 (7 + 5) « diamètre · mètres » | La source compte en rayon, le cercle Ampleur en diamètre : 6 m de rayon font 12 m de diamètre. |
| 4 | Confusion | Avec un emplacement de niveau 5 ou plus, le rayon de la sphère augmente de 1,5 m par niveau au-dessus du 4e. | +1,5 m de rayon par niveau | Ampleur | 6 (3 + 3) « diamètre · mètres » | La source parle du rayon, le cercle porte le diamètre : 1,5 m de rayon font 3 m de diamètre. |
| 4 | Sanctuaire privé | À partir du 5e niveau, le côté du cube peut grandir de 30 m par niveau d'emplacement au-delà du 4e. | +30 m de côté par niveau | Ampleur | 30 (5 × 3 × 2) « côté · mètres » | — |
| 5 | Création | Avec un emplacement de niveau 6 ou plus, le cube augmente de 1,5 m par niveau au-dessus du 5e. | +1,5 m de côté par niveau | Ampleur, satellite de Impact | 2 « côté · mètres » (plafond) | C'est la taille maximale de l'objet créé qui grandit. |

### 2.7 Seuil de sort

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 3 | Contresort | Avec un emplacement de niveau 4 ou plus, le sort interrompu n'a aucun effet si son niveau est inférieur ou égal à celui de l'emplacement utilisé. | seuil égal au niveau de l'emplacement, soit +1 par niveau | Interaction, satellite de Impact | 4 | — |
| 3 | Dissipation de la magie | À partir du 4e niveau, on met fin d'office aux sorts dont le niveau est inférieur ou égal à celui de l'emplacement utilisé. | +1 niveau de sort dissipé d'office par niveau | Interaction, satellite de Impact | 4 | — |
| 3 | Glyphe de garde | Un glyphe à sort peut garder un sort dont le niveau va jusqu'à celui de l'emplacement utilisé. | +1 niveau de sort gardé par niveau | Interaction, satellite de Impact | 4 | Ne vaut que pour la forme « Sort gardé ». |
| 6 | Globe d'invulnérabilité | À partir du 7e niveau, la barrière bloque les sorts d'un niveau de plus par niveau d'emplacement au-delà du 6e. | +1 niveau de sort bloqué par niveau | Interaction, satellite de Impact | 6 (3 + 3) | — |

### 2.8 Concentration

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 3 | Image majeure | Avec un emplacement de niveau 6 ou plus, le sort ne demande plus de concentration. | palier : plus de concentration au 6e et plus | Condition | 3 « parole · concentration · vue » | Le cercle Condition porte aussi « parole » et « vue » : seul le mot « concentration » est touché. |
| 3 | Malédiction | À partir du 5e niveau, la durée ne demande plus de concentration. | palier : plus de concentration dès le 5e (encore demandée au 4e) | Condition | 2 « parole · concentration » | Le mot « concentration » du cercle Condition disparaît ; la parole reste. |

### 2.9 Nombre de coups

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Projectile magique | Avec un emplacement de niveau 2 ou plus, le sort crée une fléchette de plus par niveau au-dessus du 1er. | +1 fléchette par niveau | Quantité | 3 | C'est le nombre de fléchettes qui grandit ; elles peuvent frapper une seule créature ou plusieurs. |
| 2 | Rayon ardent | À partir du 3e niveau, un rayon de plus par niveau d'emplacement au-delà du 2e. | +1 rayon par niveau | Quantité | 3 | C'est le nombre de rayons qui grandit ; ils peuvent viser une seule cible ou plusieurs. |

### 2.10 Points de vie touchés

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Couleurs dansantes | À partir du 2e niveau, on lance 2d10 de plus par niveau d'emplacement au-delà du 1er. | +2d10 points de vie touchés par niveau | Impact, satellite de Cible | 33 (7 × 4 + 5) « vie · répartir » | C'est le total de points de vie des créatures touchées qui grandit, pas des dégâts. |
| 1 | Sommeil | À partir du 2e niveau, on lance 2d8 de plus par niveau d'emplacement au-delà du 1er. | +2d8 points de vie touchés par niveau | Impact, satellite de Cible | 23 (9 + 7 + 7) « vie · répartir » | C'est le total de points de vie des créatures touchées qui grandit, pas des dégâts. |

### 2.11 Vie provisoire ou maximale

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Simulacre de vie | À partir du 2e niveau, 5 points de vie temporaires de plus par niveau d'emplacement au-delà du 1er. | +5 points de vie temporaires par niveau | Impact | 7 « vie » | — |
| 2 | Aide | À partir du 3e niveau, les points de vie de la cible augmentent de 5 de plus par niveau d'emplacement au-delà du 2e. | +5 points de vie par niveau | Impact | 5 « vie · espérance » | — |

### 2.12 Bonus

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 2 | Arme magique | Avec un emplacement de niveau 4 ou plus, le bonus passe à +2 ; de niveau 6 ou plus, à +3. | paliers : +2 au 4e, +3 au 6e | Impact | 1 « renfort » ; 1 | Le même bonus vaut pour les jets d'attaque et les jets de dégâts : les deux cercles grandissent ensemble. |

### 2.13 Ancienneté du souvenir

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 5 | Modification de mémoire | À partir du 6e niveau, l'événement modifié peut remonter à 7 jours (6e), 30 jours (7e), 1 an (8e) ou n'importe quand dans le passé de la créature (9e). | paliers : 7 jours au 6e, 30 jours au 7e, 1 an au 8e, tout le passé au 9e | Durée, satellite de Impact | 1 « passé · jours » | C'est l'ancienneté du souvenir qui grandit, pas la durée du sort ; le cercle « age » est un satellite Durée. |

### 2.14 Quantité de matière

| Niv. | Sort | Clause | De combien | Cercle touché | Ce qu'il porte aujourd'hui | À noter |
|---|---|---|---|---|---|---|
| 1 | Création ou destruction d'eau | À partir du 2e niveau, on crée ou détruit 10 gallons d'eau de plus par niveau d'emplacement au-delà du 1er. | +10 gallons d'eau par niveau | Quantité, satellite de Impact | 38 (9 × 4 + 2) « litres » | La source dit « ou » : la quantité d'eau, ou bien la taille du cube. |

### 2.15 Les tours de magie

Ils n'ont pas de clause « aux niveaux supérieurs », mais la source les fait grandir avec le niveau du personnage (5e, 11e et 17e). Ils ne sont pas comptés ci-dessus.

| Tour de magie | Au départ | Au 5e niveau du personnage | Au 11e | Au 17e |
|---|---|---|---|---|
| Aspersion acide | 1d6 | 2d6 | 3d6 | 4d6 |
| Contact glacial | 1d8 | 2d8 | 3d8 | 4d8 |
| Décharge occulte | 1 rayon de 1d10 | 2 rayons | 3 rayons | 4 rayons |
| Trait de feu | 1d10 | 2d10 | 3d10 | 4d10 |
| Bouffée de poison | 1d12 | 2d12 | 3d12 | 4d12 |
| Flammes | 1d8 | 2d8 | 3d8 | 4d8 |
| Rayon de givre | 1d8 | 2d8 | 3d8 | 4d8 |
| Flamme sacrée | 1d8 | 2d8 | 3d8 | 4d8 |
| Poigne électrique | 1d8 | 2d8 | 3d8 | 4d8 |
| Moquerie cruelle | 1d4 | 2d4 | 3d4 | 4d4 |

### 2.16 Un sort lancé plus haut, à côté d'un sort natif de ce niveau

Sans conclusion. La paire est retenue quand les deux sorts ont le même genre (blesser ou soigner), la même sorte de cible, la même silhouette de zone (sphère, cône, mur…), la même part évitée, et se répètent de la même façon. Les zones n'ont pas toujours la même taille : elle est écrite. La moyenne est celle des dés ; un « modificateur » n'y est pas compté.

**Un seul coup, dans une zone : 37 paires**

| Niv. | Lancé plus haut (son niveau) | Montant | Touche | Natif de ce niveau | Montant | Touche | Ce qu'on évite |
|---|---|---|---|---|---|---|---|
| 3 | Fracassement (2) | 4d8 (18) | sphère de 3 m de rayon | Boule de feu | 8d6 (28) | sphère de 6 m de rayon | moitié |
| 3 | Vague tonnante (1) | 4d8 (18) | cube de 4,5 m de côté | Mur de vent | 3d8 (13,5) | mur de 15 m de long, 4,5 m de haut et 0,3 m d'épaisseur | moitié |
| 4 | Vague tonnante (1) | 5d8 (22,5) | cube de 4,5 m de côté | Mur de feu | 5d8 (22,5) | êtres dans le mur (18 m de long, 6 m de haut, 30 cm d'épaisseur) | moitié |
| 5 | Mur de feu (4) | 6d8 (27) | êtres dans le mur (anneau de 6 m de diamètre, 6 m de haut, 30 cm d'épaisseur) | Colonne de flamme | 8d6 (28) | cylindre de 3 m de rayon et 12 m de haut | moitié |
| 5 | Tempête de grêle (4) | 3d8 + 4d6 (27,5) | cylindre de 6 m de rayon et 12 m de haut | Colonne de flamme | 8d6 (28) | cylindre de 3 m de rayon et 12 m de haut | moitié |
| 5 | Mains brûlantes (1) | 7d6 (24,5) | cône de 4,5 m | Cône de froid | 8d8 (36) | cône de 18 m | moitié |
| 6 | Boule de feu (3) | 11d6 (38,5) | sphère de 6 m de rayon | Cercle de mort | 8d6 (28) | sphère de 18 m de rayon | moitié |
| 6 | Fracassement (2) | 7d8 (31,5) | sphère de 3 m de rayon | Cercle de mort | 8d6 (28) | sphère de 18 m de rayon | moitié |
| 6 | Colonne de flamme (5) | 9d6 (31,5) | cylindre de 3 m de rayon et 12 m de haut | Mur d'épines | 7d8 (31,5) | mur en anneau de 6 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié |
| 6 | Mur de feu (4) | 7d8 (31,5) | êtres dans le mur (18 m de long, 6 m de haut, 30 cm d'épaisseur) | Mur d'épines | 7d8 (31,5) | mur de 18 m de long, 3 m de haut, 1,5 m d'épaisseur | moitié |
| 6 | Tempête de grêle (4) | 4d8 + 4d6 (32) | cylindre de 6 m de rayon et 12 m de haut | Mur d'épines | 7d8 (31,5) | mur en anneau de 6 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié |
| 6 | Vague tonnante (1) | 7d8 (31,5) | cube de 4,5 m de côté | Mur d'épines | 7d8 (31,5) | mur de 18 m de long, 3 m de haut, 1,5 m d'épaisseur | moitié |
| 6 | Boule de feu (3) | 11d6 (38,5) | sphère de 6 m de rayon | Mur de glace | 10d6 (35) | êtres dont le mur coupe l'espace (dôme de 3 m de rayon) | moitié |
| 6 | Fracassement (2) | 7d8 (31,5) | sphère de 3 m de rayon | Mur de glace | 10d6 (35) | êtres dont le mur coupe l'espace (dôme de 3 m de rayon) | moitié |
| 6 | Mur de feu (4) | 7d8 (31,5) | êtres dans le mur (18 m de long, 6 m de haut, 30 cm d'épaisseur) | Mur de glace | 10d6 (35) | êtres dont le mur coupe l'espace (10 panneaux de 3 m de côté) | moitié |
| 6 | Vague tonnante (1) | 7d8 (31,5) | cube de 4,5 m de côté | Mur de glace | 10d6 (35) | êtres dont le mur coupe l'espace (10 panneaux de 3 m de côté) | moitié |
| 6 | Boule de feu (3) | 11d6 (38,5) | sphère de 6 m de rayon | Sphère glacée | 10d6 (35) | sphère de 18 m de rayon | moitié |
| 6 | Fracassement (2) | 7d8 (31,5) | sphère de 3 m de rayon | Sphère glacée | 10d6 (35) | sphère de 18 m de rayon | moitié |
| 6 | Glyphe de garde (3) | 8d8 (36) | sphère de 6 m de rayon | Sphère glacée | 10d6 (35) | sphère de 18 m de rayon | moitié |
| 7 | Glyphe de garde (3) | 9d8 (40,5) | sphère de 6 m de rayon | Boule de feu à explosion retardée | 12d6 (42) | sphère de 6 m de rayon | moitié |
| 7 | Sphère glacée (6) | 11d6 (38,5) | sphère de 18 m de rayon | Boule de feu à explosion retardée | 12d6 (42) | sphère de 6 m de rayon | moitié |
| 7 | Cône de froid (5) | 10d8 (45) | cône de 18 m | Embruns prismatiques | 10d6 (35) | cône de 18 m | moitié |
| 7 | Mains brûlantes (1) | 9d6 (31,5) | cône de 4,5 m | Embruns prismatiques | 10d6 (35) | cône de 18 m | moitié |
| 7 | Mur d'épines (6) | 8d8 (36) | mur de 18 m de long, 3 m de haut, 1,5 m d'épaisseur | Tempête de feu | 7d10 (38,5) | jusqu'à 10 cubes de 3 m de côté | moitié |
| 7 | Mur de feu (4) | 8d8 (36) | êtres dans le mur (18 m de long, 6 m de haut, 30 cm d'épaisseur) | Tempête de feu | 7d10 (38,5) | jusqu'à 10 cubes de 3 m de côté | moitié |
| 7 | Mur de glace (6) | 12d6 (42) | êtres dont le mur coupe l'espace (10 panneaux de 3 m de côté) | Tempête de feu | 7d10 (38,5) | jusqu'à 10 cubes de 3 m de côté | moitié |
| 7 | Vague tonnante (1) | 8d8 (36) | cube de 4,5 m de côté | Tempête de feu | 7d10 (38,5) | jusqu'à 10 cubes de 3 m de côté | moitié |
| 8 | Boule de feu (3) | 13d6 (45,5) | sphère de 6 m de rayon | Explosion astrale | 12d6 (42) | rayon de 18 m autour d'un point | moitié |
| 8 | Cercle de mort (6) | 12d6 (42) | sphère de 18 m de rayon | Explosion astrale | 12d6 (42) | rayon de 18 m autour d'un point | moitié |
| 8 | Fracassement (2) | 9d8 (40,5) | sphère de 3 m de rayon | Explosion astrale | 12d6 (42) | rayon de 18 m autour d'un point | moitié |
| 8 | Mur de glace (6) | 14d6 (49) | êtres dont le mur coupe l'espace (dôme de 3 m de rayon) | Explosion astrale | 12d6 (42) | rayon de 18 m autour d'un point | moitié |
| 8 | Sphère glacée (6) | 12d6 (42) | sphère de 18 m de rayon | Explosion astrale | 12d6 (42) | rayon de 18 m autour d'un point | moitié |
| 9 | Boule de feu (3) | 14d6 (49) | sphère de 6 m de rayon | Nuée de météores | 40d6 (140) | 4 sphères de 12 m de rayon | moitié |
| 9 | Cercle de mort (6) | 14d6 (49) | sphère de 18 m de rayon | Nuée de météores | 40d6 (140) | 4 sphères de 12 m de rayon | moitié |
| 9 | Fracassement (2) | 10d8 (45) | sphère de 3 m de rayon | Nuée de météores | 40d6 (140) | 4 sphères de 12 m de rayon | moitié |
| 9 | Mur de glace (6) | 16d6 (56) | êtres dont le mur coupe l'espace (dôme de 3 m de rayon) | Nuée de météores | 40d6 (140) | 4 sphères de 12 m de rayon | moitié |
| 9 | Sphère glacée (6) | 13d6 (45,5) | sphère de 18 m de rayon | Nuée de météores | 40d6 (140) | 4 sphères de 12 m de rayon | moitié |

**Un seul coup, sur un être : 12 paires**

| Niv. | Lancé plus haut (son niveau) | Montant | Touche | Natif de ce niveau | Montant | Touche | Ce qu'on évite |
|---|---|---|---|---|---|---|---|
| 2 | Représailles astrales (1) | 3d10 (16,5) | 1 être | Flèche acide | 4d4 (10) | 1 cible | moitié |
| 4 | Flèche acide (2) | 6d4 (15) | 1 cible | Flétrissement | 8d8 (36) | 1 être | moitié |
| 4 | Représailles astrales (1) | 5d10 (27,5) | 1 être | Flétrissement | 8d8 (36) | 1 être | moitié |
| 5 | Châtiment marquant (2) | 5d6 (17,5) | 1 être | Songe | 3d6 (10,5) | 1 être | tout |
| 6 | Blessure (1) | 8d10 (44) | 1 être | Désintégration | 10d6 + 40 (75) | 1 être | tout |
| 6 | Éclair traçant (1) | 9d6 (31,5) | 1 être | Désintégration | 10d6 + 40 (75) | 1 être | tout |
| 6 | Flèche acide (2) | 8d4 (20) | 1 cible | Mise à mal | 14d6 (49) | 1 être | moitié |
| 6 | Flétrissement (4) | 10d8 (45) | 1 être | Mise à mal | 14d6 (49) | 1 être | moitié |
| 6 | Représailles astrales (1) | 7d10 (38,5) | 1 être | Mise à mal | 14d6 (49) | 1 être | moitié |
| 7 | Flèche acide (2) | 9d4 (22,5) | 1 cible | Doigt de mort | 7d8 + 30 (61,5) | 1 être | moitié |
| 7 | Flétrissement (4) | 11d8 (49,5) | 1 être | Doigt de mort | 7d8 + 30 (61,5) | 1 être | moitié |
| 7 | Représailles astrales (1) | 8d10 (44) | 1 être | Doigt de mort | 7d8 + 30 (61,5) | 1 être | moitié |

**Un coup qui se répète : 19 paires**

| Niv. | Lancé plus haut (son niveau) | Montant | Touche | Natif de ce niveau | Montant | Touche | Ce qu'on évite |
|---|---|---|---|---|---|---|---|
| 3 | Arme spirituelle (2) | 1d8 + modificateur (4,5) | 1 être à 1,5 m ou moins de l'arme | Caresse du vampire | 3d6 (10,5) | 1 être | tout |
| 5 | Arme spirituelle (2) | 2d8 + modificateur (9) | 1 être à 1,5 m ou moins de l'arme | Main magique | 4d8 (18) | 1 être ou objet à 1,5 m ou moins de la main | tout |
| 5 | Caresse du vampire (3) | 5d6 (17,5) | 1 être | Main magique | 4d8 (18) | 1 être ou objet à 1,5 m ou moins de la main | tout |
| 5 | Lame de feu (2) | 4d6 (14) | 1 être | Main magique | 2d6 + modificateur (7) | 1 être tenu par la main | tout |
| 7 | Arme spirituelle (2) | 3d8 + modificateur (13,5) | 1 être à 1,5 m ou moins de l'arme | Épée magique | 3d10 (16,5) | 1 cible à 1,5 m ou moins de l'épée | tout |
| 7 | Caresse du vampire (3) | 7d6 (24,5) | 1 être | Épée magique | 3d10 (16,5) | 1 cible à 1,5 m ou moins de l'épée | tout |
| 7 | Main magique (5) | 8d8 (36) | 1 être ou objet à 1,5 m ou moins de la main | Épée magique | 3d10 (16,5) | 1 cible à 1,5 m ou moins de l'épée | tout |
| 3 | Sphère de feu (2) | 3d6 (10,5) | êtres à 1,5 m ou moins d'une sphère de 1,5 m de diamètre | Esprits gardiens | 3d8 (13,5) | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | moitié |
| 4 | Esprits gardiens (3) | 4d8 (18) | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | Gardien de la foi | 20 | rayon de 3 m autour du gardien, êtres hostiles | moitié |
| 4 | Sphère de feu (2) | 4d6 (14) | êtres à 1,5 m ou moins d'une sphère de 1,5 m de diamètre | Gardien de la foi | 20 | rayon de 3 m autour du gardien, êtres hostiles | moitié |
| 5 | Esprits gardiens (3) | 5d8 (22,5) | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | Brume mortelle | 5d8 (22,5) | sphère de 6 m de rayon | moitié |
| 5 | Sphère de feu (2) | 5d6 (17,5) | êtres à 1,5 m ou moins d'une sphère de 1,5 m de diamètre | Brume mortelle | 5d8 (22,5) | sphère de 6 m de rayon | moitié |
| 6 | Faisceau astral (2) | 6d10 (33) | cylindre de 1,5 m de rayon et 12 m de haut | Barrière de lames | 6d10 (33) | mur en anneau de 18 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié |
| 6 | Mur de feu (4) | 7d8 (31,5) | êtres dans le mur ou à 3 m ou moins d'un seul côté choisi | Interdiction | 5d10 (27,5) | 3 600 m² au sol sur 9 m de haut | rien |
| 6 | Faisceau astral (2) | 6d10 (33) | cylindre de 1,5 m de rayon et 12 m de haut | Mur d'épines | 7d8 (31,5) | mur en anneau de 6 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié |
| 7 | Brume mortelle (5) | 7d8 (31,5) | sphère de 6 m de rayon | Symbole | 10d10 (55) | sphère de 18 m de rayon | moitié |
| 7 | Esprits gardiens (3) | 7d8 (31,5) | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | Symbole | 10d10 (55) | sphère de 18 m de rayon | moitié |
| 7 | Sphère de feu (2) | 7d6 (24,5) | êtres à 1,5 m ou moins d'une sphère de 1,5 m de diamètre | Symbole | 10d10 (55) | sphère de 18 m de rayon | moitié |
| 8 | Fléau d'insectes (5) | 7d10 (38,5) | sphère de 6 m de rayon | Nuage incendiaire | 10d8 (45) | sphère de 6 m de rayon | moitié |

**Les soins : 8 paires**

| Niv. | Lancé plus haut (son niveau) | Montant | Touche | Natif de ce niveau | Montant | Touche | Ce qu'on évite |
|---|---|---|---|---|---|---|---|
| 3 | Prière de guérison (2) | 3d8 + modificateur (13,5) | 6 êtres | Mot de guérison de groupe | 1d4 + modificateur (2,5) | jusqu'à 6 êtres | sans objet |
| 9 | Mot de guérison de groupe (3) | 7d4 + modificateur (17,5) | jusqu'à 6 êtres | Guérison de groupe | 700 | autant d'êtres que voulu, à portée et vus | sans objet |
| 9 | Prière de guérison (2) | 9d8 + modificateur (40,5) | 6 êtres | Guérison de groupe | 700 | autant d'êtres que voulu, à portée et vus | sans objet |
| 6 | Mot de guérison (1) | 6d4 + modificateur (15) | 1 être | Guérison | 70 | 1 être | sans objet |
| 6 | Soins (1) | 6d8 + modificateur (27) | 1 être | Guérison | 70 | 1 être | sans objet |
| 7 | Guérison (6) | 80 | 1 être | Régénération | 4d8 + 15 (33) | 1 être | sans objet |
| 7 | Mot de guérison (1) | 7d4 + modificateur (17,5) | 1 être | Régénération | 4d8 + 15 (33) | 1 être | sans objet |
| 7 | Soins (1) | 7d8 + modificateur (31,5) | 1 être | Régénération | 4d8 + 15 (33) | 1 être | sans objet |

**Le même effet, sur plus d'êtres ou plus longtemps** (relevé à la main dans les deux textes) :

| Niv. | Lancé plus haut (son niveau) | Ce qu'il donne | Natif de ce niveau | Ce qu'il donne |
|---|---|---|---|---|
| 3 | Mot de guérison (1) | 1 être, 3d4 + modificateur | Mot de guérison de groupe | 6 êtres, 1d4 + modificateur chacun |
| 4 | Invisibilité (2) | 3 êtres, 1 heure ; finit pour celui qui attaque ou lance un sort | Invisibilité supérieure | 1 être, 1 minute ; l'attaque ne la rompt pas |
| 5 | Soins (1) | 1 être au contact, 5d8 + modificateur | Soins de groupe | 6 êtres au plus, à 18 m, 3d8 + modificateur chacun |
| 5 | Immobilisation de personne (2) | 4 humanoïdes, à 18 m | Immobilisation de monstre | 1 être quelconque sauf un mort-vivant, à 27 m |
| 8 | Domination de personne (5) | 1 humanoïde, 8 heures | Domination de monstre | 1 être quelconque, 1 heure |
| 8 | Domination de bête (4) | 1 bête, 1 minute (la source ne prévoit un gain qu'au 9e) | Domination de monstre | 1 être quelconque, 1 heure |
| 9 | Guérison (6) | 1 être, 100 | Guérison de groupe | 700 à répartir entre autant d'êtres que voulu |

## 3. Les paires de sorts natifs

Une famille : même verbe au Noyau, même premier mot sur le premier Impact. 64 familles, 219 sorts, 846 paires de sorts. Quand un sort a plusieurs formes, la paire est celle des deux formes les plus proches. Chaque cercle et chaque satellite compte pour un ; un satellite absent avec ce qu'il porte compte tous ses cercles. **L'Interaction n'est pas comparée** : elle est en attente et recopie le niveau.

### 3.1 Un seul cercle de différence : les plus sûres

| Sort A | Niv. | Sort B | Niv. | Ce qui diffère (A / B) |
|---|---|---|---|---|
| Mot de guérison | 1 | Mot de guérison de groupe | 3 | **Quantité, satellite de Cible** : — / 6 (3 + 3) |
| Domination de bête | 4 | Domination de personne | 5 | **Condition** : 4 « parole · concentration · vue · bête » / 4 « parole · concentration · vue · humanoïde » |
| Druidisme (Allumer) | 0 | Prestidigitation (Allumer) | 0 | **Localisation** : 9 « mètres » / 3 « mètres » |
| Druidisme (Éteindre) | 0 | Prestidigitation (Éteindre) | 0 | **Localisation** : 9 « mètres » / 3 « mètres » |

Et une paire où le seul cercle qui change est l'Impact principal lui-même (donc hors famille) :

| Sort A | Niv. | Sort B | Niv. | Ce qui diffère (A / B) |
|---|---|---|---|---|
| Restauration partielle (Cécité) | 2 | Délivrance des malédictions (Créature) | 3 | **Impact** : plein « aveuglement » / plein « malédiction » |
| Restauration partielle (Paralysie) | 2 | Délivrance des malédictions (Créature) | 3 | **Impact** : plein « paralysie » / plein « malédiction » |
| Restauration partielle (Poison) | 2 | Délivrance des malédictions (Créature) | 3 | **Impact** : plein « poison » [Ammoniac] / plein « malédiction » |
| Restauration partielle (Surdité) | 2 | Délivrance des malédictions (Créature) | 3 | **Impact** : plein « surdité » / plein « malédiction » |

### 3.2 Deux à quatre cercles de différence

**2 cercles : 6 paires**

| Sort A | Niv. | Sort B | Niv. | Ce qui diffère (A / B) |
|---|---|---|---|---|
| Assistance | 0 | Résistance | 0 | **Cible, satellite de Impact** : 2 « aptitude » / 2 « résistance » ; **Composante** : — / 1 « cape · minuscule · cuivre » |
| Invocation d'animaux (Un être) | 3 | Invocation d'êtres sylvestres (Un être) | 4 | **Impact** : 2 « puissance · bête » / 2 « puissance » ; **Composante** : — / 1 « baie · houx · cuivre » |
| Domination de bête | 4 | Domination de monstre | 8 | **Durée** : 1 « minutes » / 1 « heures » ; **Condition** : 4 « parole · concentration · vue · bête » / 3 « parole · concentration · vue » |
| Invocation d'élémentaires mineurs (Un être) | 4 | Invocation d'être astral | 7 | **Cible** : 9 « élémentaire » / 9 [lumineux] ; **Impact** : 2 « puissance » / 4 « puissance » |
| Domination de personne | 5 | Domination de monstre | 8 | **Durée** : 1 « minutes » / 1 « heures » ; **Condition** : 4 « parole · concentration · vue · humanoïde » / 3 « parole · concentration · vue » |
| Guérison | 6 | Guérison de groupe | 9 | **Quantité, satellite de Cible** : — / plein ; **Impact** : 70 (7 × 5 × 2) « vie » [lumineux] / 700 (7 × 5 × 5 × 4) « vie · répartir » |

**3 cercles : 3 paires**

| Sort A | Niv. | Sort B | Niv. | Ce qui diffère (A / B) |
|---|---|---|---|---|
| Bouffée de poison | 0 | Flamme sacrée | 0 | **Localisation** : 3 « mètres » / 18 (9 + 9) « mètres » ; **Impact** : 7 [Ammoniac] / 5 [lumineux] ; **Cosmétique** : 1 « gaz » / 1 « flamme · lueur · chute » |
| Invisibilité | 2 | Invisibilité supérieure | 4 | **Durée** : 1 « heures » / 1 « minutes » ; **Impact** : 9 « invisibilité » / plein « invisibilité » ; **Composante** : 1 « cil · gomme arabique · cuivre » / — |
| Prière de guérison | 2 | Mot de guérison de groupe | 3 | **Localisation** : 9 « mètres » / 18 (9 + 9) « mètres » ; **Composante** : 10 (5 + 5) « incantation · minutes » / 1 « incantation · secondes » ; **Impact** : 12 (7 + 5) « vie » / 6 (3 + 3) « vie » |

**4 cercles : 14 paires**

| Sort A | Niv. | Sort B | Niv. | Ce qui diffère (A / B) |
|---|---|---|---|---|
| Bouffée de poison | 0 | Blessure | 1 | **Localisation** : 3 « mètres » / 2 « mètres » ; **Condition** : 2 « parole · vue » / 1 « parole » ; **Impact** : 7 [Ammoniac] / 17 (9 + 5 + 3) [ténébreux] ; **Cosmétique** : 1 « gaz » / — |
| Flamme sacrée | 0 | Blessure | 1 | **Localisation** : 18 (9 + 9) « mètres » / 2 « mètres » ; **Condition** : 2 « parole · vue » / 1 « parole » ; **Impact** : 5 [lumineux] / 17 (9 + 5 + 3) [ténébreux] ; **Cosmétique** : 1 « flamme · lueur · chute » / — |
| Bouffée de poison | 0 | Projectile magique | 1 | **Localisation** : 3 « mètres » / 36 (9 × 4) « mètres » ; **Impact** : 7 [Ammoniac] / 4 (imparable) ; **Quantité** : — / 3 ; **Cosmétique** : 1 « gaz » / 1 « dard · lueur » |
| Flamme sacrée | 0 | Projectile magique | 1 | **Localisation** : 18 (9 + 9) « mètres » / 36 (9 × 4) « mètres » ; **Impact** : 5 [lumineux] / 4 (imparable) ; **Quantité** : — / 3 ; **Cosmétique** : 1 « flamme · lueur · chute » / 1 « dard · lueur » |
| Flamme sacrée | 0 | Représailles astrales | 1 | **Condition** : 2 « parole · vue » / 2 « parole · déclencheur · blessure » ; **Composante** : 2 « incantation · secondes » / 1 « incantation · secondes » ; **Impact** : 5 [lumineux] / 11 (7 + 4) [feu] (assuré) ; **Cosmétique** : 1 « flamme · lueur · chute » / 1 « flamme » |
| Mot de guérison | 1 | Prière de guérison | 2 | **Quantité, satellite de Cible** : — / 6 (3 + 3) ; **Localisation** : 18 (9 + 9) « mètres » / 9 « mètres » ; **Composante** : 1 « incantation · secondes » / 10 (5 + 5) « incantation · minutes » ; **Impact** : 6 (3 + 3) « vie » / 12 (7 + 5) « vie » |
| Soins | 1 | Mot de guérison | 1 | **Localisation** : 2 « mètres » / 18 (9 + 9) « mètres » ; **Condition** : 2 « parole · vivant » / 3 « parole · vue · vivant » ; **Composante** : 2 « incantation · secondes » / 1 « incantation · secondes » ; **Impact** : 8 (4 + 4) « vie » / 6 (3 + 3) « vie » |
| Immobilisation de personne | 2 | Immobilisation de monstre | 5 | **Localisation** : 18 (9 + 9) « mètres » / 27 (9 × 3) « mètres » ; **Condition** : 4 « parole · concentration · vue · humanoïde » / 4 « parole · concentration · vue · sans · mortvivant » ; **Forme, satellite de Composante** : 1 (avec 1 cercle(s) attaché(s)) / — |
| Suggestion | 2 | Suggestion de groupe | 6 | **Quantité, satellite de Cible** : — / 12 (7 + 5) ; **Localisation** : 9 « mètres » / 18 (9 + 9) « mètres » ; **Durée** : 8 (4 + 4) « heures » / 1 « jours » ; **Condition** : 5 « parole · concentration · vue · écoute · compréhension » / 4 « parole · vue · écoute · compréhension » |
| Invocation d'animaux (Un être) | 3 | Invocation d'être astral | 7 | **Cible** : 9 « fée » / 9 [lumineux] ; **Localisation** : 18 (9 + 9) « mètres » / 27 (9 × 3) « mètres » ; **Composante** : 2 « incantation · secondes » / 1 « incantation · minutes » ; **Impact** : 2 « puissance · bête » / 4 « puissance » |
| Invocation d'animaux (Deux êtres) | 3 | Invocation d'élémentaires mineurs (Deux êtres) | 4 | **Cible** : 9 « fée » / 9 « élémentaire » ; **Localisation** : 18 (9 + 9) « mètres » / 27 (9 × 3) « mètres » ; **Composante** : 2 « incantation · secondes » / 1 « incantation · minutes » ; **Impact** : 1 « puissance · bête » / 1 « puissance » |
| Malédiction (Adresse) | 3 | Contagion (Crises) | 5 | **Durée** : 1 « minutes » / 7 « jours » ; **Condition, satellite de Durée** : — / 1 « tantque · sans · arrachement » ; **Condition** : 2 « parole · concentration » / 1 « parole » ; **Impact** : 2 « faiblesse · malédiction » / 2 « faiblesse · maladie · secousse » |
| Invocation d'élémentaires mineurs (Un être) | 4 | Invocation d'êtres sylvestres (Un être) | 4 | **Cible** : 9 « élémentaire » / 9 « fée » ; **Localisation** : 27 (9 × 3) « mètres » / 18 (9 + 9) « mètres » ; **Composante** : 1 « incantation · minutes » / 2 « incantation · secondes » ; **Composante** : — / 1 « baie · houx · cuivre » |
| Mot de rappel (Rentrer) | 6 | Téléportation (Cercle permanent) | 7 | **Quantité, satellite de Cible** : 6 (3 + 3) / 9 ; **Localisation** : 2 « mètres » / 3 « mètres » ; **Condition** : 2 « parole · sanctuaire » / 3 « parole · vue · runeconnue » ; **Impact** : plein « téléportation · sanctuaire » / plein « téléportation · cercle » |

La suite, de 5 à 55 cercles, est dans `paires.json`, cercle par cercle.

### 3.3 Les paires qui se contredisent

Je les montre sans trancher. Presque toutes ont plus d'un cercle de différence : l'écart peut venir d'un autre cercle.

| Ce qui change | D'un côté | De l'autre |
|---|---|---|
| La durée, de 1 minute à 1 heure | Domination de personne (5) → de monstre (8) : +3 niveaux, avec la limite aux humanoïdes levée | Invisibilité supérieure (4) → Invisibilité (2) : −2 niveaux, avec un degré qui baisse du plein à 9 |
| Six êtres au lieu d'un | Mot de guérison (1) → de groupe (3) : +2 niveaux, rien d'autre ne change | Mot de guérison (1) → Prière de guérison (2) : +1 niveau, et le soin double (6 → 12), mais l'incantation passe à 10 minutes et la portée de 18 à 9 m |
| Le soin double (6 → 12, six êtres dans les deux cas) | Mot de guérison de groupe est au niveau 3 | Prière de guérison est au niveau 2 : elle soigne deux fois plus, en 10 minutes et à 9 m |
| Une seule sorte d'êtres change | Domination de bête (4) → de personne (5) : +1 niveau | Invocation d'élémentaires mineurs (4) et d'êtres sylvestres (4) : même niveau, mais l'incantation, la portée et la matière changent aussi |
| La portée, de 3 m à 9 m | Prestidigitation (0) → Druidisme (0) : même niveau, pour allumer comme pour éteindre | pas d'autre paire où elle change seule |
| Un seul mal levé, tout le reste pareil | Restauration partielle (2) : cécité, surdité, paralysie ou poison | Délivrance des malédictions (3) : une malédiction |

### 3.4 Les sorts qui se ressemblent dans la 5e, mais que l'écriture sépare

Le verbe ou le mot principal n'est pas le même : le relevé automatique ne les voit pas comme une famille. Cherchés à la lecture des textes, puis comparés cercle par cercle.

| Sort A | Niv. | Sort B | Niv. | Ce qu'ils font de pareil | Ce que l'écriture change | Cercles différents |
|---|---|---|---|---|---|---|
| Peau de pierre | 4 | Protection contre l'énergie | 3 | Les deux donnent à une créature consentante touchée la résistance à un genre de dégâts, jusqu'à 1 heure avec concentration. | Verbe transformer / séparer (même mot résistance) ; Cible « chair » seulement chez Peau de pierre ; Impact 5 « résistance · choc · perce · tranchant · ordinaire » / 5 « résistance » avec l'énergie ; Composante 10 poussière de diamant / aucune. | 3 |
| Rayon ardent | 2 | Décharge occulte | 0 | Les deux lancent des rayons à 36 m, chacun avec son jet d'attaque, sur une ou plusieurs cibles ; Décharge occulte gagne ses rayons en montant de niveau. | Verbe émettre / détruire (aucun mot des deux côtés) ; Impact 7 [feu] / 6 ; Quantité 3 seulement chez Rayon ardent ; Cosmétique « flamme » / « crépitement ». | 3 |
| Trait de feu | 0 | Décharge occulte | 0 | Les deux tours tirent un trait à 36 m par jet d'attaque et font 1d10 dégâts, plus aux niveaux 5, 11 et 17. | Mot embrasement / (sans mot) (même verbe détruire) ; Impact 6 « embrasement » [feu] / 6 ; Cosmétique « étincelle » / « crépitement » avec une Forme. | 4 |
| Contresort | 3 | Dissipation de la magie | 3 | Les deux mettent fin à un sort de niveau 3 ou moins d'office, et au-dessus par un jet contre 10 + le niveau du sort ; l'un pendant l'incantation, l'autre une fois le sort en place. | Verbe et mot : absorber · arrêt / séparer · dissipation ; deux Impacts « arrêt » / « dissipation » ; Quantité pleine sur la Cible chez Dissipation de la magie ; Localisation 18 / 36 mètres ; Condition « déclencheur · sort » / « parole » ; incantation 1 / 2 secondes. | 6 |
| Illusion mineure | 0 | Image silencieuse | 1 | Les deux créent une image illusoire, seulement visible, que l'on traverse et que l'on démasque par un jet d'Intelligence. | Mot image / allure (même verbe créer) : Image silencieuse a en tête le groupe de déplacement de l'image ; Ampleur 2 / 5 ; Localisation 9 / 18 mètres ; Durée 1 / 10 minutes ; Impact « image » 1 / 2 ; Condition « parole · concentration » seulement chez Image silencieuse. | 7 |
| Double illusoire | 5 | Projection d'image | 7 | Les deux font un double illusoire de toi que tu déplaces à deux fois ta vitesse, fais parler, et par les yeux et oreilles duquel tu perçois ; Double illusoire te rend aussi invisible, Projection d'image agit à 800 km. | Verbe et mot : scinder · invisibilité / créer · double ; Impact 9 « invisibilité » seulement chez Double illusoire ; Durée 1 heure / 1 jour avec « tant que sans blessure » ; Localisation vide / 800 kilomètres ; Condition 1 / 3 ; Composante 5 chez Projection d'image. | 7 |
| Bouclier | 1 | Bouclier de la foi | 1 | Les deux entourent d'un champ qui ajoute un bonus à la classe d'armure ; +5 pour un tour en réaction, ou +2 pour 10 minutes sur une créature au choix. | Verbe stabiliser / amplifier (même mot protection) ; Impact 3 / 1 ; Cible 1 / 2 ; Localisation vide / 18 mètres ; Durée 6 secondes / 10 minutes ; Condition « déclencheur · coup » / « concentration » ; Composante chez Bouclier de la foi ; Cosmétique. | 7 |
| Compréhension des langues | 1 | Don des langues | 3 | Les deux font comprendre toute langue parlée pendant 1 heure ; Don des langues se donne à autrui et fait aussi comprendre ce que la cible dit, Compréhension des langues ajoute l'écrit. | Verbe révéler / lier (même mot langue) ; Cible 1 / 2 ; Localisation vide / 2 mètres ; Impact 4 « langue · écrit · compréhension » / plein « langue » ; un second Impact 4 « langue · compréhension » et la Condition « contact » seulement chez Compréhension des langues ; Composante. | 8 |
| Illusion mineure | 0 | Image majeure | 3 | Les deux créent l'image illusoire d'une chose, que l'on traverse et que l'on démasque par un jet d'Intelligence ; Image majeure est plus grande, mobile, avec son, odeur et chaleur. | Mot image / allure (même verbe créer) ; groupe de déplacement chez Image majeure ; Ampleur 2 / 6 ; Localisation 9 / 36 mètres ; Durée 1 / 10 minutes ; Impact 1 « image » / 4 « illusion » ; Cosmétique 1 / 4 ; Condition seulement chez Image majeure. | 8 |
| Lumière | 0 | Flamme éternelle | 2 | Les deux font luire un objet touché ; la lumière peut être couverte ; l'un dure 1 heure, l'autre jusqu'à dissipation. | Verbe et mot : révéler · lumière / créer · lueur ; Lumière a deux Impacts (vive et faible) avec Ampleur 24, Flamme éternelle un seul ; Durée 1 heure / pleine ; Composante 1 / 5 ; plafond de taille de la Cible seulement chez Lumière ; Impact « immunité · extinction » et Cosmétique « flamme » chez Flamme éternelle. | 8 |
| Globe d'invulnérabilité | 6 | Champ antimagie | 8 | Les deux entourent le lanceur d'une sphère de 3 m de rayon où les sorts venus du dehors n'ont pas d'effet ; le champ antimagie supprime toute magie, mobile avec toi, le globe arrête les sorts de niveau 5 ou moins. | Mot barrière / suspension (même verbe séparer) ; Impact « barrière » contre les sorts / « suspension » ; Cible « énergie · pure » avec sauf divinité et sauf artefact chez Champ antimagie ; Localisation « immobilité » / vide ; Durée 1 minute / 1 heure ; Composante ; Cosmétique. | 9 |
| Prestidigitation | 0 | Illusion mineure | 0 | Les deux font apparaître une petite image illusoire ; celle de Prestidigitation tient dans la main et dure jusqu'à la fin du tour suivant. | Verbe transformer / créer (même mot image) ; Localisation 3 / 9 mètres ; Durée 6 secondes / 1 minute ; Condition « parole » / aucune ; Impact 1 « image · minuscule » avec Quantité 3 / 1 « image » ; Forme, Ampleur 2 et Composante seulement chez Illusion mineure. | 9 |
| Nappe de brouillard | 1 | Ténèbres | 2 | Les deux remplissent une sphère où l'on ne voit plus rien (brouillard très opaque ou ténèbres magiques). | Verbe créer / dissimuler (même mot obscurité) ; Ampleur 12 / 9 ; Localisation 36 / 18 mètres ; Durée 1 heure / 10 minutes ; Condition « tant que sans vent » seulement chez Nappe de brouillard ; Impact « obscurité » imparable 7 / 9 ; Ténèbres ajoute un Impact plein « dissipation » (lumière, sort) et une Composante ; Cosmétique « brouillard ». | 10 |
| Métamorphose | 4 | Changement de forme | 9 | Les deux changent une créature en une autre forme, avec ses statistiques et ses points de vie, et retour à la forme première à 0 point de vie. | Mot métamorphose / forme (même verbe transformer) ; Impact plein « métamorphose · bête » / 9 « forme · créature » ; Cible 3 (sauf métamorphe) / 1 ; Localisation 18 mètres / vide ; conservation « personnalité » 3 / « aptitude » 1 ; Condition « vivant · vu » et Durée « chaque · instants » chez Changement de forme ; Composante 1 / 150. | 10 |
| Cercle de téléportation | 5 | Téléportation | 7 | Les deux emmènent aussitôt des créatures vers un cercle de téléportation permanent connu, sur le même plan ; Téléportation peut aussi viser d'autres lieux. | Verbe et mot : lier · portail / déplacer · téléportation ; Cible pleine / 2 avec Quantité 9 ; Durée 6 secondes / vide ; Condition « vue » en plus chez Téléportation ; incantation 1 minute / 2 secondes ; Composante 5 (craie, encre, gemme) / aucune ; Ampleur du portail et Cosmétique seulement chez Cercle de téléportation. | 10 |
| Cercle de téléportation | 5 | Mot de rappel | 6 | Les deux emmènent aussitôt un groupe vers un lieu d'arrivée fixé d'avance (cercle permanent ou sanctuaire désigné). | Verbe et mot : lier · portail / déplacer · téléportation ; « cercle » / « sanctuaire » ; Cible pleine / 2 avec Quantité 6 ; Localisation 3 / 2 mètres ; Durée 6 secondes / vide ; incantation 1 minute / 2 secondes ; Composante 5, Ampleur du portail et Cosmétique seulement chez Cercle de téléportation. | 10 |
| Changement de plan | 7 | Portail | 9 | Les deux font passer des créatures sur un autre plan d'existence ; Changement de plan déplace le groupe d'un coup, Portail ouvre un portail qui reste et mène à un lieu précis. | Verbe et mot : déplacer · passage / lier · portail ; Cible 2 avec Quantité 9 / pleine ; Localisation 2 / 18 mètres ; Durée vide / 1 minute ; Condition « contact » / « concentration · vue » ; Composante 25 / 100 avec Quantité 5 ; Portail ajoute l'Ampleur et la Quantité « côté ». | 10 |
| Mains brûlantes | 1 | Cône de froid | 5 | Les deux projettent des mains un cône qui blesse d'un élément toutes les créatures, moitié si la sauvegarde réussit. | Mot embrasement / (sans mot) (même verbe détruire) ; Impact 11 « embrasement » [feu] / 36 [Glace] ; Ampleur 5 / 18 mètres ; groupe de la statue gelée et Composante chez Cône de froid ; Cosmétique. | 10 |
| Tempête de feu | 7 | Colonne de flamme | 5 | Les deux font tomber le feu sur une zone au loin et blessent toutes les créatures, moitié si la sauvegarde réussit. | Mot embrasement / (sans mot) (même verbe détruire) ; Impact 39 « embrasement » [feu] / 14 [feu] et 14 [lumineux] ; Forme 4 avec Quantité 10 / 9 avec hauteur ; Ampleur 3 / 6 ; Localisation 45 / 18 mètres ; « sauf · plante · choix » chez Tempête de feu ; Composante chez Colonne de flamme ; Cosmétique. | 10 |
| Métamorphose | 4 | Formes animales | 8 | Les deux changent des créatures en bêtes, avec statistiques et points de vie de la bête et retour à la forme première à 0 ; Formes animales le fait sur un nombre libre de créatures consentantes et jusqu'à 24 heures. | Mot métamorphose / forme (même verbe transformer) ; Impact plein « métamorphose · bête » / 9 « forme · bête » ; Cible 3 (sauf métamorphe) / 2 avec Quantité pleine ; Localisation 18 / 9 mètres ; Durée 1 heure / 1 jour ; « puissance » plein « mesure » / 4 ; Impact « conservation » seulement chez Métamorphose ; Durée « chaque · instants » chez Formes animales ; Composante. | 11 |
| Mur de feu | 4 | Mur d'épines | 6 | Les deux dressent un mur opaque de 18 m, droit ou en anneau, qui blesse à l'apparition puis quand on y entre ou qu'on y finit son tour. | Mot (sans mot) / création (même verbe créer) ; dégâts 23 et 23 [feu] / 32 « perce » et 32 « tranchant » ; « création · mur » [Plante · épine] et « lenteur » 7 seulement aux épines ; distance et côté au feu ; hauteur et épaisseur ; Durée 1 / 10 minutes ; Composante ; Cosmétique « flamme ». | 11 |
| Rappel à la vie | 5 | Réincarnation | 5 | Les deux ramènent à la vie, par le toucher et en 1 heure, un mort de 10 jours au plus dont l'âme est libre et consentante ; Réincarnation lui fait un nouveau corps. | Verbe et mot : créer · retour / transformer · création ; Réincarnation a « création · corps · adulte », « espèce » avec « hasard » et « conservation » (souvenir, aptitude) ; Rappel à la vie a les délivrances de poison et de maladie et « faiblesse » sur 4 jours ; « vie » 1 / pleine ; Condition 4 / 2 ; Composante 50 / 100 ; Cible « humanoïde ». | 11 |
| Voyage par les arbres | 5 | Voie végétale | 6 | Les deux font entrer dans une plante et ressortir par une autre, pour 1,5 m de déplacement ; le second n'a pas de limite de distance et sert à toutes les créatures. | Verbe déplacer / lier (même mot passage) ; Cible 1 / 1 « plante » ; Localisation vide / 3 mètres ; Durée 1 minute / 6 secondes ; Condition « concentration » / « plante connue » ; distance 150 mètres / pleine ; Voyage par les arbres a en plus l'Impact 4 « savoir · direction » et la Condition « espèce ». | 12 |
| Image majeure | 3 | Illusion programmée | 6 | Les deux créent une illusion visible et sonore d'un objet ou d'une créature ; la seconde attend un déclencheur et joue une scène fixée d'avance. | Mot allure / image (même verbe créer) ; groupe de déplacement seulement chez Image majeure ; Ampleur 6 / 9 ; Durée 10 minutes / pleine ; Condition 3 / 1 ; Composante 1 / 25 ; Impact 4 « illusion » / 3 « image · scénario » ; déclencheur et Durée 5 minutes chez Illusion programmée ; Cosmétique 4 / 2. | 12 |
| Brume mortelle | 5 | Fléau d'insectes | 5 | Les deux emplissent une sphère de 6 m de rayon, pour 10 minutes, d'une nuée qui blesse chaque créature qui y entre ou s'y tient. | Mot allure / perce (même verbe créer) ; Brume mortelle porte le déplacement du nuage, « chute · trou » et la Condition du vent ; dégâts 23 [Ammoniac] / 22 « perce » ; « obscurité » 7 / « pénombre » 2 et « lenteur » 5 ; Localisation 36 / 90 mètres ; Composante chez Fléau d'insectes ; Cosmétique. | 12 |
| Image silencieuse | 1 | Illusion programmée | 6 | Les deux créent l'image illusoire d'un objet, d'une créature ou d'un phénomène ; la seconde est plus grande, sonore, durable et déclenchée par une condition. | Mot allure / image (même verbe créer) ; groupe de déplacement seulement chez Image silencieuse ; Ampleur 5 / 9 ; Localisation 18 / 36 mètres ; Durée 10 minutes / pleine ; Condition 2 / 1 ; Composante 1 / 25 ; Impact 2 « image » / 3 « image · scénario » ; déclencheur et Durée 5 minutes chez Illusion programmée ; Cosmétique 1 / 2. | 13 |
| Mur d'épines | 6 | Barrière de lames | 6 | Les deux dressent un mur, droit ou en anneau, qui blesse par le tranchant quand on y entre et ralentit la traversée. | Mot création / tranchant (même verbe créer) ; les épines ajoutent « création · mur » [Plante · épine], des dégâts 32 « perce » et « barrière · vue » ; les lames « protection » 3 (abri) ; « tranchant » 32 / 33 ; « lenteur » 7 / 5 ; Forme, Ampleur 6 / 18, Localisation 36 / 27, Composante, Cosmétique. | 13 |
| Mur de force | 5 | Mur de pierre | 5 | Les deux dressent un mur solide fait de dix panneaux de 3 m qui barre le passage ; la pierre se brise, la force est immunisée aux dégâts. | Mot barrière / création (même verbe créer) ; chez la pierre : Impact « création · mur · ordinaire » [Roche] avec seuil, réserve et groupe qui le rend durable ; chez la force : « barrière » imparable, « immunité · blessure » et « barrière · passage · plan · éthéré » ; Forme, Ampleur, Localisation, Composante et Cosmétique. | 14 |
| Mur de feu | 4 | Barrière de lames | 6 | Les deux dressent un mur, droit ou en anneau, qui blesse les créatures qui y entrent ou s'y tiennent. | Mot (sans mot) / tranchant (même verbe créer) ; dégâts 23 [feu] deux fois / 33 « tranchant » une fois ; « barrière · vue » / « lenteur » 5 et « protection » 3 (abri) ; distance et côté chaud chez le feu ; épaisseur, Ampleur 18 / 30, Localisation 36 / 27, Durée 1 / 10 minutes, Composante, Cosmétique. | 14 |
| Déguisement | 1 | Modification d'apparence | 2 | Les deux te donnent une autre apparence de même carrure pendant 1 heure (illusion chez l'un, vrai changement du corps chez l'autre, où c'est une option sur trois). | Verbe et mot : dissimuler · apparence / transformer · saisie ; Impact « apparence » 4 / 9 ; Condition 1 / 2 (concentration) ; Modification d'apparence ajoute l'Impact « saisie », deux petites piles pour les autres options et la Durée « chaque · instants » ; Cosmétique « image » seulement chez Déguisement. | 15 |
| Lumières dansantes | 0 | Lumière | 0 | Les deux tours font de la lumière pour éclairer ; Lumières dansantes fait des lueurs volantes que l'on déplace, Lumière la fixe à un objet. | Verbe et mot : créer · lueur / révéler · lumière ; Localisation 36 / 2 mètres ; Durée 1 minute / 1 heure ; Condition 2 / 1 ; Ampleur 6 / 24 ; condition de proximité et groupe de déplacement chez Lumières dansantes ; second Impact 2 « lumière » et Cible « objet » chez Lumière ; Composante ; Cosmétique. | 15 |
| Boule de feu | 3 | Boule de feu à explosion retardée | 7 | Les deux font exploser une boule de feu dans une sphère de 6 m de rayon, à 45 m, en enflammant les objets ; la seconde peut attendre et grossir. | Mot embrasement / lancer (même verbe détruire) : la seconde porte le groupe du lancer de la perle ; Durée vide / 1 minute avec « tant que sans contact » ; Condition 1 / 2 ; Impact 28 / 42 « embrasement » [feu] ; groupe de croissance et déclencheur « arrêt » ; Cosmétique. | 15 |
| Labyrinthe | 8 | Emprisonnement | 9 | Les deux envoient une créature dans un petit demi-plan clos (labyrinthe chez l'un, labyrinthe, cage ou tour chez l'autre) ; la prison close dure jusqu'à dissipation. | Verbe bannir / ancrer (même mot exil) ; Localisation 18 / 9 mètres ; Durée 10 minutes / pleine ; Condition 3 / 2 ; incantation 2 secondes / 1 minute ; Emprisonnement ajoute immunités (prison, faim, soif, vieillesse), barrières (téléportation, Divination) et deux Composantes dont une de 50. | 17 |
| Souhait | 9 | Protection contre l'énergie | 3 | Les deux donnent la résistance à un type de dégâts choisi ; le souhait à dix créatures, l'autre à une seule pour 1 heure et parmi cinq éléments. | Verbe invoquer / séparer (même mot résistance) ; Quantité 10 ; Localisation vide / 2 mètres ; Durée vide avec satellite plein / 1 heure ; Condition « vue » / « concentration » ; le souhait ajoute ses trois contrecoups et leurs satellites. | 17 |
| Souhait | 9 | Guérison de groupe | 9 | Les deux rendent d'un coup leurs points de vie à de nombreuses créatures vues et ôtent des maux ; le souhait rend tous les points de vie à vingt créatures. | Verbe invoquer / créer (même mot vie) ; Impact « vie » plein / 700 « vie · répartir » ; Quantité 20 / pleine ; Localisation vide / 18 mètres ; délivrances des maux de Restauration supérieure / maladie, aveuglement, surdité ; le souhait ajoute ses contrecoups (« sans · souhait », « faiblesse », dégâts ténébreux). | 18 |
| Mur de force | 5 | Mur de glace | 6 | Les deux dressent un mur solide, en dôme, sphère ou dix panneaux de 3 m, qui repousse d'un côté les créatures coupées ; la glace blesse en plus et se brise. | Mot barrière / création (même verbe créer) ; Impact « barrière » imparable / « création · mur » [Glace] ; « immunité · blessure » / « vulnérabilité » [feu] avec réserve 30 et seuil ; « barrière · passage · plan · éthéré » / dégâts 35 [Glace] ; groupe d'air glacé, Cible pleine chez la glace ; Forme, Localisation, Composante, Cosmétique. | 19 |
| Boule de feu | 3 | Sphère glacée | 6 | Les deux lancent au loin une boule qui explose en sphère et blesse d'un élément toutes les créatures, moitié si la sauvegarde réussit. | Mot embrasement / (sans mot) (même verbe détruire) ; Impact 28 « embrasement » [feu] / 35 [Glace] ; Ampleur 12 / 36 ; Localisation 45 / 90 mètres ; médaillon du gel de l'eau (12 cercles attachés) chez Sphère glacée ; Composante et sa forme ; Cosmétique. | 19 |
| Cercle magique | 3 | Sanctification | 5 | Les deux interdisent une zone aux célestes, élémentaires, fées, fiélons ou morts-vivants, et empêchent ces êtres d'y charmer, effrayer ou posséder. | Verbe séparer / purifier (même mot barrière) ; Impact « barrière » 9 / plein imparable ; Cible « élémentaire » / « contre » avec « sauf · choix » ; Forme, Ampleur 6 / 36 ; Durée 1 heure / pleine ; incantation 1 minute / 1 jour ; Composante 10 / 100 ; « faiblesse » des attaques chez le cercle ; « immunité · peur » (effet en plus) chez Sanctification ; Cosmétique. | 21 |
| Sphère résiliente | 4 | Cage de force | 7 | Les deux enferment une créature dans une paroi de force qu'elle ne peut franchir ; Cage de force est plus grande, immobile et dure 1 heure. | Verbe et mot : créer · barrière / ancrer · prison ; Cible 3 / pleine ; Localisation 9 / 30 mètres ; Durée 1 minute / 1 heure ; Condition 2 / 1 ; Composante 1 / 150 ; Forme et Ampleur attachées à l'Impact / au sort ; « immunité · blessure », « sans · poids », souffle et roulement chez la sphère ; « recul », blocage du plan éthéré et de la téléportation chez la cage ; Cosmétique. | 22 |
| Faisceau astral | 2 | Sphère de feu | 2 | Les deux posent, au niveau 2 et pour 1 minute, une petite zone qui blesse (2 dés) les créatures qui y sont ou la touchent, et que l'on déplace à chaque tour. | Verbe détruire / créer (même mot allure) ; Forme 9 / pleine ; déplacement 18 / 9 mètres, avec sauts et arrêt au contact chez la sphère ; Ampleur 3 / 2 ; Localisation 36 / 18 mètres ; Impact 11 [lumineux] / 7 « embrasement » [feu] ; Faisceau astral ajoute « faiblesse » et la petite pile des métamorphes ; Composante ; lumières et Cosmétiques. | 25 |

Les 64 familles, une par une, sont en annexe B (`releve_1_annexes.md`).

## 4. Les dégâts et les soins

107 sorts, 193 montants (les formes d'un même sort qui portent le même montant sont réunies sur une ligne). « Évité » : ce qu'une sauvegarde réussie ou une attaque ratée épargne : **tout**, la **moitié**, ou **rien** (rien ne permet d'y échapper). Le montant du glyphe est un nombre moyen ; quand la source ajoute un « modificateur », il le compte.

### 4.1 Les blessures

| Niv. | Sort | Source (moyenne des dés) | Sur le glyphe | Nature | Cible ou zone | Évité | Par | Répété | Durée du sort | À noter |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Aspersion acide | 1d6 (3,5) | 4 [Acide sulfurique] | acide | 1 être, ou 2 êtres à 1,5 m ou moins l'un de l'autre | tout | sauvegarde | non | instantané | Tour de magie qui grandit avec le personnage (2d6 au niveau 5, 3d6 au niveau 11, 4d6 au niveau 17). |
| 0 | Bouffée de poison | 1d12 (6,5) | 7 [Ammoniac] | poison | 1 être | tout | sauvegarde | non | instantané | Tour de magie qui grandit avec le personnage : 2d12 au niveau 5, 3d12 au niveau 11, 4d12 au niveau 17. |
| 0 | Contact glacial | 1d8 (4,5) | 5 [ténébreux] | nécrotique | 1 être | tout | attaque | non | 1 round | Tour de magie qui grandit avec le personnage : 2d8 au niveau 5, 3d8 au niveau 11, 4d8 au niveau 17. |
| 0 | Décharge occulte | 1d10 (5,5) | 6 (3 + 3) | force | 1 être | tout | attaque | non | instantané | Tour de magie qui grandit avec le personnage : 2 rayons au niveau 5, 3 au niveau 11, 4 au niveau 17, une attaque par rayon. |
| 0 | Flamme sacrée | 1d8 (4,5) | 5 [lumineux] | radiant | 1 être | tout | sauvegarde | non | instantané | Un abri n'aide pas à la sauvegarde. Tour de magie qui grandit avec le personnage : 2d8 au niveau 5, 3d8 au niveau 11, 4d8 au niveau 17. |
| 0 | Flammes | 1d8 (4,5) | 5 [feu] | feu | 1 être | tout | attaque | non | 10 minutes | Lancer la flamme, au lancement ou par une action à un tour suivant, met fin au sort ; tour de magie qui grandit avec le personnage (2d8 au niveau 5, 3d8 au niveau 11, 4d8 au niveau 17). |
| 0 | Gourdin magique | 1d8 (4,5) | 5 « seuil » | — | 1 être par frappe | tout | attaque | à chaque attaque avec l'arme, tant que dure le sort | 1 minute | Le dé de dégâts du gourdin ou du bâton devient un d8 (il remplace celui de l'arme) ; la source ne dit pas la nature des dégâts. Le modificateur d'incantation peut remplacer la Force. |
| 0 | Moquerie cruelle | 1d4 (2,5) | 3 | psychique | 1 être | tout | sauvegarde | non | instantané | L'être doit entendre le lanceur. Tour de magie qui grandit avec le personnage : 2d4 au niveau 5, 3d4 au niveau 11, 4d4 au niveau 17. |
| 0 | Poigne électrique | 1d8 (4,5) | 5 [Éclair] | foudre | 1 être | tout | attaque | non | instantané | Avantage à l'attaque contre une armure de métal ; tour de magie qui grandit avec le personnage (2d8 au niveau 5, 3d8 au niveau 11, 4d8 au niveau 17). |
| 0 | Rayon de givre | 1d8 (4,5) | 5 [Glace] | froid | 1 être | tout | attaque | non | instantané | Tour de magie qui grandit avec le personnage : 2d8 au niveau 5, 3d8 au niveau 11, 4d8 au niveau 17. |
| 0 | Trait de feu | 1d10 (5,5) | 6 (3 + 3) « embrasement » [feu] | feu | 1 être ou 1 objet | tout | attaque | non | instantané | Tour de magie qui grandit avec le personnage : 2d10 au niveau 5, 3d10 au niveau 11, 4d10 au niveau 17. |
| 1 | Blessure | 3d10 (16,5) | 17 (9 + 5 + 3) [ténébreux] | nécrotiques | 1 être | tout | attaque | non | instantané | — |
| 1 | Faveur divine | 1d4 (2,5) | 3 [lumineux] | radiant | 1 être par attaque d'arme réussie | tout | attaque | à chaque attaque d'arme du lanceur qui touche | 1 minute (concentration) | Dégâts en plus de ceux de l'arme. |
| 1 | Mains brûlantes | 3d6 (10,5) | 11 (7 + 4) « embrasement » [feu] (assuré) | feu | cône de 4,5 m | moitié | sauvegarde | non | instantané | — |
| 1 | Marque du chasseur | 1d6 (3,5) | 4 | — | 1 être | tout | attaque | à chaque attaque d'arme du lanceur qui touche la cible | 1 heure (concentration) | Dégâts en plus de ceux de l'arme ; la source ne donne pas leur nature ; la marque passe à un autre être si la cible tombe à 0 point de vie. |
| 1 | Projectile magique | 1d4 + 1 (3,5) | 4 (imparable) | force | 3 projectiles, 1 être chacun (ou le même) | rien | aucun | non | instantané | Montant par projectile ; les trois peuvent viser le même être. |
| 1 | Représailles astrales | 2d10 (11) | 11 (7 + 4) [feu] (assuré) | feu | 1 être | moitié | sauvegarde | non | instantané | Lancé en réaction contre l'être qui vient de blesser le lanceur. |
| 1 | Vague tonnante | 2d8 (9) | 9 [Orage · fracas] (assuré) | tonnerre | cube de 4,5 m de côté | moitié | sauvegarde | non | instantané | — |
| 1 | Éclair traçant | 4d6 (14) | 14 (7 + 7) [lumineux] | radiants | 1 être | tout | attaque | non | 1 round | — |
| 2 | Agrandissement/rapetissement (Agrandir) | 1d4 (2,5) | aucun cercle | — | 1 être, celui que touche l'arme agrandie | tout | attaque | à chaque attaque réussie avec une arme agrandie | 1 minute (concentration) | Dégâts ajoutés aux attaques d'arme de la cible du sort ; aucun cercle du glyphe ne porte ce montant. |
| 2 | Arme magique | +1 | 1 | — | 1 être par frappe | tout | attaque | à chaque attaque avec l'arme, tant que dure le sort | 1 heure (concentration) | Bonus aux dégâts de l'arme touchée, pas un coup porté par le sort ; la source ne dit pas la nature des dégâts. |
| 2 | Arme spirituelle | 1d8 + modificateur (4,5) | 8 (4 + 4) | force | 1 être à 1,5 m ou moins de l'arme | tout | attaque | chaque tour par une action bonus du lanceur | 1 minute | — |
| 2 | Chauffer le métal | 2d8 (9) | 9 [feu] (imparable) | feu | tout être en contact avec l'objet | rien | aucun | chaque tour par une action bonus du lanceur | 1 minute (concentration) | Il faut toucher l'objet ; la sauvegarde sert seulement à ne pas le lâcher. |
| 2 | Châtiment marquant | 2d6 (7) | 7 [lumineux] | radiant | 1 être | tout | attaque | non | 1 minute (concentration) | Dégâts en plus, à la prochaine attaque d'arme qui touche avant la fin du sort. |
| 2 | Croissance d'épines | 2d4 (5) | 5 « perce » [Plante · épine] (imparable) | perforant | sol sur 6 m de rayon | rien | aucun | tous les 1,5 m parcourus dans la zone | 10 minutes (concentration) | Seulement quand un être se déplace dans la zone ; montant par tranche de 1,5 m. |
| 2 | Faisceau astral | 2d10 (11) | 11 (7 + 4) [lumineux] (assuré) | radiant | cylindre de 1,5 m de rayon et 12 m de haut | moitié | sauvegarde | quand on entre ou commence son tour dans la zone | 1 minute (concentration) | Un métamorphe a un désavantage à la sauvegarde. |
| 2 | Flèche acide | 4d4 (10) | 10 (5 + 5) [Acide sulfurique] (assuré) | acide | 1 cible | moitié | attaque | non | instantané | Si l'attaque rate, la moitié de ce montant reste. |
| 2 | Flèche acide | 2d4 (5) | 5 [Acide sulfurique] | acide | 1 cible | tout | attaque | une fois, à la fin de son tour suivant | instantané | Seulement si l'attaque a touché. |
| 2 | Fracassement | 3d8 (13,5) | 14 (7 + 7) [Orage · fracas] (assuré) | tonnerre | sphère de 3 m de rayon | moitié | sauvegarde | non | instantané | Blesse aussi les objets non magiques que personne ne porte ; désavantage à la sauvegarde pour les êtres de pierre, de cristal ou de métal. |
| 2 | Lame de feu | 3d6 (10,5) | 11 (7 + 4) [feu] | feu | 1 être | tout | attaque | chaque tour par une action du lanceur | 10 minutes (concentration) | Le lancement (action bonus) crée la lame ; chaque attaque de sort au corps à corps demande une action. |
| 2 | Lien de protection | autant que les dégâts subis par la cible | plein « partage · blessure » | — | le lanceur | rien | aucun | chaque fois que la cible subit des dégâts | 1 heure | Montant non chiffré ; le cercle est plein. |
| 2 | Modification d'apparence | 1d6 (3,5) | 4 « griffe » | contondant, perforant ou tranchant | 1 être par frappe | tout | attaque | à chaque attaque à mains nues, tant que dure le sort | 1 heure (concentration) | Option des armes naturelles : dégâts des attaques à mains nues du lanceur, pas un coup porté par le sort. |
| 2 | Modification d'apparence | +1 | 1 | contondant, perforant ou tranchant | 1 être par frappe | tout | attaque | à chaque attaque avec l'arme naturelle, tant que dure le sort | 1 heure (concentration) | Option des armes naturelles : bonus aux dégâts, ajouté au 1d6. |
| 2 | Rayon ardent | 2d6 (7) | 7 [feu] | feu | 3 rayons, 1 cible chacun (ou la même) | tout | attaque | non | instantané | Montant par rayon, avec une attaque pour chacun ; les trois peuvent viser la même cible. |
| 2 | Sphère de feu | 2d6 (7) | 7 « embrasement » [feu] (assuré) | feu | êtres à 1,5 m ou moins d'une sphère de 1,5 m de diamètre | moitié | sauvegarde | quand on finit son tour près de la sphère, ou quand le lanceur la jette sur un être par une action bonus | 1 minute (concentration) | — |
| 2 | Toile d'araignée (2 formes) | 2d4 (5) | 5 « embrasement » [feu] (imparable) | feu | cube de toile en feu de 1,5 m de côté | rien | aucun | quand on commence son tour dans le feu | 1 heure (concentration) | Seulement si la toile est exposée au feu ; chaque cube brûle en 1 round. |
| 3 | Appel de la foudre (Orage créé) | 3d10 (16,5) | 17 (9 + 5 + 3) [Foudre] (assuré) | foudre | rayon de 1,5 m autour d'un point | moitié | sauvegarde | chaque tour par une action du lanceur | 10 minutes (concentration) | — |
| 3 | Appel de la foudre (Orage déjà là) | 3d10 + 1d10 (22) | 22 (9 + 9 + 4) [Foudre] (assuré) | foudre | rayon de 1,5 m autour d'un point | moitié | sauvegarde | chaque tour par une action du lanceur | 10 minutes (concentration) | Le 1d10 en plus vient de l'orage déjà présent, dehors ; le glyphe porte le total en un seul cercle. |
| 3 | Boule de feu | 8d6 (28) | 28 (7 × 4) « embrasement » [feu] (assuré) | feu | sphère de 6 m de rayon | moitié | sauvegarde | non | instantané | — |
| 3 | Caresse du vampire | 3d6 (10,5) | 11 (7 + 4) [ténébreux] | nécrotiques | 1 être | tout | attaque | chaque tour par une action du lanceur | 1 minute (concentration) | — |
| 3 | Esprits gardiens (2 formes) | 3d8 (13,5) | 14 (7 + 7) [lumineux] (assuré) | radiant | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | moitié | sauvegarde | quand on entre ou commence son tour dans la zone | 10 minutes (concentration) | — |
| 3 | Esprits gardiens (Esprits ténébreux) | 3d8 (13,5) | 14 (7 + 7) [ténébreux] (assuré) | nécrotique | rayon de 4,5 m autour du lanceur, sauf les êtres choisis | moitié | sauvegarde | quand on entre ou commence son tour dans la zone | 10 minutes (concentration) | — |
| 3 | Fusion dans la pierre | 6d6 (21) | 21 (7 × 3) « choc » | contondant | le lanceur | rien | aucun | non | 8 heures | Seulement si la pierre est détruite en partie ou change de forme. |
| 3 | Fusion dans la pierre | 50 | 50 (5 × 5 × 2) « choc » | contondant | le lanceur | rien | aucun | non | 8 heures | Seulement si la pierre est détruite en entier ou changée en une autre matière. |
| 3 | Glyphe de garde (Runes d'acide) | 5d8 (22,5) | 23 (9 + 7 + 7) [Acide sulfurique] (assuré) | acide | sphère de 6 m de rayon | moitié | sauvegarde | non | jusqu'à dissipation | Quand le glyphe est déclenché ; une seule fois. |
| 3 | Glyphe de garde (Runes d'éclair) | 5d8 (22,5) | 23 (9 + 7 + 7) [Éclair] (assuré) | foudre | sphère de 6 m de rayon | moitié | sauvegarde | non | jusqu'à dissipation | Quand le glyphe est déclenché ; une seule fois. |
| 3 | Glyphe de garde (2 formes) | 5d8 (22,5) | 23 (9 + 7 + 7) [feu] (assuré) | feu | sphère de 6 m de rayon | moitié | sauvegarde | non | jusqu'à dissipation | Quand le glyphe est déclenché ; une seule fois. |
| 3 | Glyphe de garde (Runes de froid) | 5d8 (22,5) | 23 (9 + 7 + 7) [Glace] (assuré) | froid | sphère de 6 m de rayon | moitié | sauvegarde | non | jusqu'à dissipation | Quand le glyphe est déclenché ; une seule fois. |
| 3 | Glyphe de garde (Runes de tonnerre) | 5d8 (22,5) | 23 (9 + 7 + 7) [Orage · fracas] (assuré) | tonnerre | sphère de 6 m de rayon | moitié | sauvegarde | non | jusqu'à dissipation | Quand le glyphe est déclenché ; une seule fois. |
| 3 | Malédiction (Châtiment) | 1d8 (4,5) | 5 [ténébreux] | nécrotique | 1 être | tout | sauvegarde | à chaque attaque ou sort du lanceur qui blesse la cible | 1 minute (concentration) | Dégâts en plus de ceux des attaques et des sorts du lanceur ; la sauvegarde se fait contre la malédiction, au lancement. |
| 3 | Mur de vent | 3d8 (13,5) | 14 (7 + 7) « choc » [air] (assuré) | contondant | mur de 15 m de long, 4,5 m de haut et 0,3 m d'épaisseur | moitié | sauvegarde | non | 1 minute (concentration) | À l'apparition du mur seulement. |
| 3 | Éclair | 8d6 (28) | 28 (7 × 4) « embrasement » [Éclair] (assuré) | foudre | ligne de 30 m de long et 1,5 m de large | moitié | sauvegarde | non | instantané | — |
| 4 | Assassin imaginaire | 4d10 (22) | 22 (9 + 9 + 4) | psychique | 1 être | tout | sauvegarde | à chaque tour, au début du tour de la cible | 1 minute (concentration) | Une première sauvegarde au lancement, puis une à chaque tour ; une réussite met fin au sort. |
| 4 | Bouclier de feu (Bouclier chaud) | 2d8 (9) | 9 [feu] (imparable) | feu | 1 être, l'assaillant à 1,5 m ou moins | rien | aucun | chaque fois qu'une attaque au corps à corps touche le lanceur | 10 minutes | Seulement en riposte. |
| 4 | Bouclier de feu (Bouclier froid) | 2d8 (9) | 9 [Glace] (imparable) | froid | 1 être, l'assaillant à 1,5 m ou moins | rien | aucun | chaque fois qu'une attaque au corps à corps touche le lanceur | 10 minutes | Seulement en riposte. |
| 4 | Contrôle de l'eau | 2d8 (9) | 9 « choc » (assuré) | contondant | tourbillon de 7,5 m de haut, 1,5 m de large à la base et jusqu'à 15 m au sommet | moitié | sauvegarde | quand on entre ou commence son tour dans la zone | 10 minutes (concentration) | Seulement avec l'effet de tourbillon ; un objet pris dans le tourbillon subit aussi 2d8, sans sauvegarde, à chaque round. |
| 4 | Flétrissement | 8d8 (36) | 36 (9 × 4) « dessèchement » [ténébreux] (assuré) | nécrotiques | 1 être | moitié | sauvegarde | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles ; une plante ordinaire meurt, sans montant ni sauvegarde. |
| 4 | Flétrissement | 8d8 au maximum | 28 (7 × 4) « dessèchement » [ténébreux] (assuré) | nécrotiques | 1 créature végétale ou plante magique | moitié | sauvegarde | non | instantané | Seulement contre une plante, qui a un désavantage à la sauvegarde ; le cercle « surcroit » porte un montant qui s'ajoute à celui de « blessure ». |
| 4 | Gardien de la foi | 20 | 20 (5 × 4) [lumineux] (assuré) | radiant | rayon de 3 m autour du gardien, êtres hostiles | moitié | sauvegarde | quand on entre dans la zone, la première fois d'un tour | 8 heures | Plafond : le gardien disparaît après 60 dégâts infligés en tout. |
| 4 | Molosse fidèle | 4d8 (18) | 18 (9 + 9) « perce » | perforant | 1 être hostile à 1,5 m ou moins du molosse | tout | attaque | à chaque tour, au début du tour du lanceur | 8 heures | Le molosse est créé par le sort et mord de lui-même. |
| 4 | Mur de feu (Mur droit) | 5d8 (22,5) | 23 (9 + 7 + 7) [feu] (assuré) | feu | êtres dans le mur (18 m de long, 6 m de haut, 30 cm d'épaisseur) | moitié | sauvegarde | non | 1 minute (concentration) | À l'apparition du mur. |
| 4 | Mur de feu (2 formes) | 5d8 (22,5) | 23 (9 + 7 + 7) [feu] (imparable) | feu | êtres dans le mur ou à 3 m ou moins d'un seul côté choisi | rien | aucun | quand on finit son tour dans le mur ou près du côté choisi, ou qu'on entre dans le mur pour la première fois d'un tour | 1 minute (concentration) | — |
| 4 | Mur de feu (Mur en anneau) | 5d8 (22,5) | 23 (9 + 7 + 7) [feu] (assuré) | feu | êtres dans le mur (anneau de 6 m de diamètre, 6 m de haut, 30 cm d'épaisseur) | moitié | sauvegarde | non | 1 minute (concentration) | À l'apparition du mur. |
| 4 | Porte dimensionnelle | 4d6 (14) | 14 (7 + 7) | force | le lanceur et l'être qu'il emmène | rien | aucun | non | instantané | Seulement si le lieu d'arrivée est déjà occupé ; la téléportation échoue alors. |
| 4 | Tempête de grêle | 2d8 (9) | 9 « choc » (assuré) | contondants | cylindre de 6 m de rayon et 12 m de haut | moitié | sauvegarde | non | instantané | S'ajoute aux 4d6 de froid, avec la même sauvegarde. |
| 4 | Tempête de grêle | 4d6 (14) | 14 (7 + 7) [Glace · grêle] (assuré) | froid | cylindre de 6 m de rayon et 12 m de haut | moitié | sauvegarde | non | instantané | S'ajoute aux 2d8 contondants, avec la même sauvegarde. |
| 4 | Tentacules noirs | 3d6 (10,5) | 11 (7 + 4) « choc · tentacule » | contondant | carré de 6 m de côté | tout | sauvegarde | quand on entre ou commence son tour dans la zone | 1 minute (concentration) | Un échec entrave aussi. |
| 4 | Tentacules noirs | 3d6 (10,5) | 11 (7 + 4) « choc » | contondant | êtres déjà entravés dans le carré de 6 m de côté | rien | aucun | à chaque tour, au début du tour de l'être entravé | 1 minute (concentration) | Seulement pour un être déjà entravé ; il peut se libérer par une action et un test de Force ou de Dextérité. |
| 5 | Animation des objets (Dix petits objets) | 1d4 + 4 (6,5) | 7 « choc » | contondant | 1 être par objet animé | tout | attaque | à chaque tour, quand le lanceur l'ordonne à l'objet | 1 minute (concentration) | C'est l'objet animé qui frappe ; la source en donne le montant et le glyphe le porte. |
| 5 | Animation des objets (Cinq objets moyens) | 2d6 + 1 (8) | 8 (4 + 4) « choc » | contondant | 1 être par objet animé | tout | attaque | à chaque tour, quand le lanceur l'ordonne à l'objet | 1 minute (concentration) | C'est l'objet animé qui frappe ; la source en donne le montant et le glyphe le porte. |
| 5 | Animation des objets (Deux grands objets) | 2d10 + 2 (13) | 13 (9 + 4) « choc » | contondant | 1 être par objet animé | tout | attaque | à chaque tour, quand le lanceur l'ordonne à l'objet | 1 minute (concentration) | C'est l'objet animé qui frappe ; la source en donne le montant et le glyphe le porte. |
| 5 | Animation des objets (Un très grand objet) | 2d12 + 4 (17) | 17 (9 + 5 + 3) « choc » | contondant | 1 être par objet animé | tout | attaque | à chaque tour, quand le lanceur l'ordonne à l'objet | 1 minute (concentration) | C'est l'objet animé qui frappe ; la source en donne le montant et le glyphe le porte. |
| 5 | Brume mortelle | 5d8 (22,5) | 23 (9 + 7 + 7) [Ammoniac] (assuré) | poison | sphère de 6 m de rayon | moitié | sauvegarde | quand on entre ou commence son tour dans la zone | 10 minutes (concentration) | La zone s'éloigne du lanceur de 3 m à chaque tour. |
| 5 | Colonne de flamme | 4d6 (14) | 14 (7 + 7) [feu] (assuré) | feu | cylindre de 3 m de rayon et 12 m de haut | moitié | sauvegarde | non | instantané | S'ajoute aux 4d6 dégâts radiants, avec une seule sauvegarde pour les deux. |
| 5 | Colonne de flamme | 4d6 (14) | 14 (7 + 7) [lumineux] (assuré) | radiant | cylindre de 3 m de rayon et 12 m de haut | moitié | sauvegarde | non | instantané | S'ajoute aux 4d6 dégâts de feu, avec une seule sauvegarde pour les deux. |
| 5 | Contact avec un autre plan | 6d6 (21) | 21 (7 × 3) | psychique | le lanceur | tout | sauvegarde | non | 1 minute | Sauvegarde d'Intelligence de DD 15 ; un échec rend aussi fou. |
| 5 | Cône de froid | 8d8 (36) | 36 (9 × 4) [Glace] (assuré) | froid | cône de 18 m | moitié | sauvegarde | non | instantané | — |
| 5 | Fléau d'insectes | 4d10 (22) | 22 (9 + 9 + 4) « perce · morsure · criquet » (assuré) | perforant | sphère de 6 m de rayon | moitié | sauvegarde | quand on entre pour la première fois d'un tour ou finit son tour dans la zone | 10 minutes (concentration) | — |
| 5 | Main magique | 4d8 (18) | 18 (9 + 9) | force | 1 être ou objet à 1,5 m ou moins de la main | tout | attaque | chaque tour par une action bonus du lanceur | 1 minute (concentration) | Poing serré : un des effets au choix, au lancement puis à chaque tour. |
| 5 | Main magique | 2d6 + modificateur (7) | 10 (5 + 5) « choc » | contondant | 1 être tenu par la main | tout | aucun | chaque tour par une action bonus du lanceur, tant que la main tient l'être | 1 minute (concentration) | Il faut d'abord que la main ait agrippé l'être, par un jet de lutte (ni sauvegarde ni attaque) ; l'écrasement lui-même ne demande aucun jet. |
| 5 | Quête | 5d10 (27,5) | 28 (7 × 4) | psychique | 1 être | tout | sauvegarde | à chaque désobéissance, au plus une fois par jour | 30 jours | Seulement si la cible charmée agit contre l'ordre ; la sauvegarde se fait contre le charme, au lancement. |
| 5 | Songe (Cauchemar) | 3d6 (10,5) | 11 (7 + 4) | psychiques | 1 être | tout | sauvegarde | non | 8 heures | Au réveil de la cible, si elle a raté sa sauvegarde ; désavantage si l'on possède un morceau de son corps. |
| 6 | Barrière de lames (Mur droit) | 6d10 (33) | 33 (7 × 4 + 5) « tranchant » (assuré) | tranchants | mur de 30 m de long, 6 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | quand on entre dans la zone ou y commence son tour | 10 minutes (concentration) | — |
| 6 | Barrière de lames (Mur en anneau) | 6d10 (33) | 33 (7 × 4 + 5) « tranchant » (assuré) | tranchants | mur en anneau de 18 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | quand on entre dans la zone ou y commence son tour | 10 minutes (concentration) | — |
| 6 | Cercle de mort | 8d6 (28) | 28 (7 × 4) [ténébreux] (assuré) | nécrotique | sphère de 18 m de rayon | moitié | sauvegarde | non | instantané | — |
| 6 | Chaîne d'éclairs | 10d8 (45) | 45 (9 × 5) [Éclair] (assuré) | foudre | 1 cible puis jusqu'à 3 autres (êtres ou objets), 1 éclair chacune | moitié | sauvegarde | non | instantané | Les 3 autres cibles, à 9 m ou moins de la première, subissent le même montant, porté sur le glyphe par le cercle « rebond », sans nombre. |
| 6 | Désintégration (Créature) | 10d6 + 40 (75) | 75 (5 × 5 × 3) | force | 1 être | tout | sauvegarde | non | instantané | À 0 point de vie, l'être est désintégré. |
| 6 | Interdiction (6 formes) | 5d10 (27,5) | 28 (7 × 4) [lumineux] (imparable) | radiants | 3 600 m² au sol sur 9 m de haut | rien | aucun | quand on entre dans la zone ou y commence son tour | 24 heures | Seulement les élémentaires ; le mot de passe dit en entrant épargne. |
| 6 | Interdiction (5 formes) | 5d10 (27,5) | 28 (7 × 4) [ténébreux] (imparable) | nécrotiques | 3 600 m² au sol sur 9 m de haut | rien | aucun | quand on entre dans la zone ou y commence son tour | 24 heures | Seulement les élémentaires ; le mot de passe dit en entrant épargne. |
| 6 | Mise à mal | 14d6 (49) | 49 (7 × 7) [ténébreux] (assuré) | nécrotique | 1 être | moitié | sauvegarde | non | instantané | Ne fait pas descendre sous 1 point de vie ; si la sauvegarde échoue, le maximum de points de vie baisse d'autant pendant 1 heure (cercle perte). |
| 6 | Mur d'épines (Mur droit) | 7d8 (31,5) | 32 (4 × 4 × 2) « perce » (assuré) | perforants | mur de 18 m de long, 3 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | non | 10 minutes (concentration) | Êtres pris dans le mur quand il apparaît. |
| 6 | Mur d'épines (Mur droit) | 7d8 (31,5) | 32 (4 × 4 × 2) « tranchant » (assuré) | tranchants | mur de 18 m de long, 3 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | quand on entre ou finit son tour dans la zone | 10 minutes (concentration) | — |
| 6 | Mur d'épines (Mur en anneau) | 7d8 (31,5) | 32 (4 × 4 × 2) « perce » (assuré) | perforants | mur en anneau de 6 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | non | 10 minutes (concentration) | Êtres pris dans le mur quand il apparaît. |
| 6 | Mur d'épines (Mur en anneau) | 7d8 (31,5) | 32 (4 × 4 × 2) « tranchant » (assuré) | tranchants | mur en anneau de 6 m de diamètre, 6 m de haut, 1,5 m d'épaisseur | moitié | sauvegarde | quand on entre ou finit son tour dans la zone | 10 minutes (concentration) | — |
| 6 | Mur de glace (Dôme) | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | êtres dont le mur coupe l'espace (dôme de 3 m de rayon) | moitié | sauvegarde | non | 10 minutes (concentration) | À l'apparition du mur. |
| 6 | Mur de glace (3 formes) | 5d6 (17,5) | 18 (9 + 9) [Glace] (assuré) | froid | êtres qui traversent l'air glacé d'une section détruite de 3 m | moitié | sauvegarde | quand on traverse l'air glacé pour la première fois d'un tour | 10 minutes (concentration) | Seulement là où une section du mur a été détruite. |
| 6 | Mur de glace (Panneaux) | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | êtres dont le mur coupe l'espace (10 panneaux de 3 m de côté) | moitié | sauvegarde | non | 10 minutes (concentration) | À l'apparition du mur. |
| 6 | Mur de glace (Sphère) | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | êtres dont le mur coupe l'espace (sphère de 3 m de rayon) | moitié | sauvegarde | non | 10 minutes (concentration) | À l'apparition du mur. |
| 6 | Rayon astral | 6d8 (27) | 27 (9 × 3) [lumineux] (assuré) | radiant | ligne de 18 m de long et 1,5 m de large | moitié | sauvegarde | chaque tour par une action du lanceur | 1 minute (concentration) | Les morts-vivants et les vases ont un désavantage à la sauvegarde. |
| 6 | Sphère glacée (2 formes) | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | sphère de 18 m de rayon | moitié | sauvegarde | non | instantané | Quand le globe se brise : jeté plus tard, ou de lui-même après 1 minute. |
| 7 | Boule de feu à explosion retardée | 12d6 (42) | 42 (7 × 3 × 2) « embrasement » [feu] (assuré) | feu | sphère de 6 m de rayon | moitié | sauvegarde | non | 1 minute (concentration) | Montant de base, à l'explosion, quand le sort prend fin ; il grandit à chaque tour d'attente. |
| 7 | Boule de feu à explosion retardée | 1d6 (3,5) | 4 « ajout » | feu | sphère de 6 m de rayon | moitié | sauvegarde | ajouté à la fin de chaque tour du lanceur sans explosion | 1 minute (concentration) | S'ajoute aux 12d6 de l'explosion et n'est pas infligé à part ; durée d'au plus 1 minute. |
| 7 | Doigt de mort | 7d8 + 30 (61,5) | 62 (5 × 4 × 3 + 2) [ténébreux] (assuré) | nécrotiques | 1 être | moitié | sauvegarde | non | instantané | — |
| 7 | Embruns prismatiques | 10d6 (35) | 35 (7 × 5) [feu] (assuré) | feu | cône de 18 m | moitié | sauvegarde | non | instantané | Un d8 par être choisit le rayon : 1 pour le rouge ; sur 8, l'être subit deux rayons. |
| 7 | Embruns prismatiques | 10d6 (35) | 35 (7 × 5) [Acide sulfurique] (assuré) | acide | cône de 18 m | moitié | sauvegarde | non | instantané | Un d8 par être choisit le rayon : 2 pour l'orange ; sur 8, l'être subit deux rayons. |
| 7 | Embruns prismatiques | 10d6 (35) | 35 (7 × 5) [Éclair] (assuré) | foudre | cône de 18 m | moitié | sauvegarde | non | instantané | Un d8 par être choisit le rayon : 3 pour le jaune ; sur 8, l'être subit deux rayons. |
| 7 | Embruns prismatiques | 10d6 (35) | 35 (7 × 5) [Ammoniac] (assuré) | poison | cône de 18 m | moitié | sauvegarde | non | instantané | Un d8 par être choisit le rayon : 4 pour le vert ; sur 8, l'être subit deux rayons. |
| 7 | Embruns prismatiques | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | cône de 18 m | moitié | sauvegarde | non | instantané | Un d8 par être choisit le rayon : 5 pour le bleu ; sur 8, l'être subit deux rayons. |
| 7 | Forme éthérée | deux fois le nombre de pieds du déplacement | 10 (5 + 5) | force | le lanceur | rien | aucun | non | 8 heures | Seulement si le sort finit dans une place occupée ; pas de dés : le glyphe donne un montant par tranche de mètres (cercle rejet-tranche). |
| 7 | Symbole (2 formes) | 10d10 (55) | 55 (9 × 3 × 2 + 1) [ténébreux] (assuré) | nécrotique | sphère de 18 m de rayon | moitié | sauvegarde | quand on entre pour la première fois d'un tour ou finit son tour dans la zone | jusqu'à dissipation | Seulement quand le glyphe se déclenche ; la zone reste ensuite active 10 minutes. |
| 7 | Tempête de feu | 7d10 (38,5) | 39 (9 × 4 + 3) « embrasement » [feu] (assuré) | feu | jusqu'à 10 cubes de 3 m de côté | moitié | sauvegarde | non | instantané | Abîme aussi les objets de la zone. |
| 7 | Téléportation (3 formes) | 3d10 (16,5) | 17 (9 + 5 + 3) | force | chaque voyageur (le lanceur et jusqu'à 8 êtres) ou 1 objet | rien | aucun | à chaque nouvel incident, si le jet relancé en donne un autre | instantané | Seulement en cas d'incident au d100 : 01-43 (43 sur 100). |
| 7 | Épée magique | 3d10 (16,5) | 17 (9 + 5 + 3) | force | 1 cible à 1,5 m ou moins de l'épée | tout | attaque | chaque tour par une action bonus du lanceur | 1 minute (concentration) | — |
| 8 | Débilité | 4d6 (14) | 14 (7 + 7) (imparable) | psychique | 1 être | rien | aucun | non | instantané | La sauvegarde ne porte que sur l'Intelligence et le Charisme réduits à 1. |
| 8 | Explosion astrale | 12d6 (42) | 42 (7 × 3 × 2) [lumineux] (assuré) | radiant | rayon de 18 m autour d'un point | moitié | sauvegarde | non | instantané | Morts-vivants et vases ont un désavantage à la sauvegarde. |
| 8 | Nuage incendiaire | 10d8 (45) | 45 (9 × 5) [feu] (assuré) | feu | sphère de 6 m de rayon | moitié | sauvegarde | quand on entre ou finit son tour dans la zone | 1 minute (concentration) | Le nuage avance de 3 m à chaque tour du lanceur. |
| 8 | Tremblement de terre | 50 | 50 (5 × 5 × 2) « choc » | contondants | tous les édifices au contact du sol, cercle de 30 m de rayon | rien | aucun | au début de chaque tour du lanceur | 1 minute (concentration) | Édifices seulement, pas les êtres. |
| 8 | Tremblement de terre | 5d6 (17,5) | 18 (9 + 9) « choc » (assuré) | contondants | êtres à une distance d'au plus la moitié de la hauteur de l'édifice | moitié | sauvegarde | non | 1 minute (concentration) | Seulement quand un édifice s'effondre. |
| 9 | Ennemi subconscient | 4d10 (22) | 22 (9 + 9 + 4) | psychique | sphère de 9 m de rayon | tout | sauvegarde | à chaque tour, au début du tour de l'être effrayé | 1 minute (concentration) | Il faut avoir raté la sauvegarde du lancement (être effrayé), puis celle du début de tour ; une réussite met fin au sort pour cet être. |
| 9 | Mur prismatique (4 formes) | 10d6 (35) | 35 (7 × 5) [feu] (assuré) | feu | l'être qui traverse la couche | moitié | sauvegarde | à chaque traversée de la couche | 10 minutes | Couche rouge ; seulement si un être non épargné traverse le mur ou y passe la main. |
| 9 | Mur prismatique (4 formes) | 10d6 (35) | 35 (7 × 5) [Acide sulfurique] (assuré) | acide | l'être qui traverse la couche | moitié | sauvegarde | à chaque traversée de la couche | 10 minutes | Couche orange ; seulement si un être non épargné traverse le mur ou y passe la main. |
| 9 | Mur prismatique (4 formes) | 10d6 (35) | 35 (7 × 5) [Éclair] (assuré) | foudre | l'être qui traverse la couche | moitié | sauvegarde | à chaque traversée de la couche | 10 minutes | Couche jaune ; seulement si un être non épargné traverse le mur ou y passe la main. |
| 9 | Mur prismatique (4 formes) | 10d6 (35) | 35 (7 × 5) [Ammoniac] (assuré) | poison | l'être qui traverse la couche | moitié | sauvegarde | à chaque traversée de la couche | 10 minutes | Couche verte ; seulement si un être non épargné traverse le mur ou y passe la main. |
| 9 | Mur prismatique (4 formes) | 10d6 (35) | 35 (7 × 5) [Glace] (assuré) | froid | l'être qui traverse la couche | moitié | sauvegarde | à chaque traversée de la couche | 10 minutes | Couche bleue ; seulement si un être non épargné traverse le mur ou y passe la main. |
| 9 | Nuée de météores | 20d6 (70) | 70 (7 × 5 × 2) « embrasement » [feu] (assuré) | feu | 4 sphères de 12 m de rayon | moitié | sauvegarde | non | instantané | Un être pris dans plusieurs sphères n'est touché qu'une fois ; s'ajoute aux 20d6 contondants. |
| 9 | Nuée de météores | 20d6 (70) | 70 (7 × 5 × 2) « choc » (assuré) | contondant | 4 sphères de 12 m de rayon | moitié | sauvegarde | non | instantané | Un être pris dans plusieurs sphères n'est touché qu'une fois ; s'ajoute aux 20d6 de feu. |
| 9 | Souhait (6 formes) | 1d10 par niveau du sort lancé | 6 (3 + 3) [ténébreux] (imparable) | nécrotique | le lanceur | rien | aucun | à chaque sort lancé, jusqu'à la fin d'un repos long | instantané | Contrecoup du souhait ; ne peut être ni réduit ni évité. Le glyphe porte le montant pour un niveau, à la mesure du sort. |
| 9 | Tempête vengeresse | 2d6 (7) | 7 [Orage · fracas] | tonnerre | êtres sous un nuage de 108 m de rayon | tout | sauvegarde | non | 1 minute (concentration) | À l'apparition du nuage. |
| 9 | Tempête vengeresse | 1d6 (3,5) | 4 [Acide sulfurique · pluie] (imparable) | acide | êtres et objets sous un nuage de 108 m de rayon | rien | aucun | non | 1 minute (concentration) | Au round 2, si la concentration tient. |
| 9 | Tempête vengeresse | 10d6 (35) | 35 (7 × 5) [Foudre] (assuré) | foudre | 6 êtres ou objets, un éclair chacun | moitié | sauvegarde | non | 1 minute (concentration) | Au round 3, si la concentration tient ; une même cible ne peut pas recevoir plus d'un éclair. |
| 9 | Tempête vengeresse | 2d6 (7) | 7 « choc » [Glace · grêle] (imparable) | contondants | êtres sous un nuage de 108 m de rayon | rien | aucun | non | 1 minute (concentration) | Au round 4, si la concentration tient. |
| 9 | Tempête vengeresse | 1d6 (3,5) | 4 [Glace · pluie] (imparable) | froid | êtres sous un nuage de 108 m de rayon | rien | aucun | à chaque round, du 5e au 10e | 1 minute (concentration) | À partir du round 5, si la concentration tient. |

### 4.2 Les soins

| Niv. | Sort | Source (moyenne des dés) | Sur le glyphe | Nature | Cible ou zone | Répété | Durée du sort | À noter |
|---|---|---|---|---|---|---|---|---|
| 1 | Baies nourricières | 1 | 1 « vie » | — | 1 être par baie, 10 baies au plus | à chaque baie mangée, par une action du mangeur | instantané | Les baies perdent leur pouvoir après 24 heures. |
| 1 | Mot de guérison | 1d4 + modificateur (2,5) | 6 (3 + 3) « vie » | — | 1 être | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles. |
| 1 | Soins | 1d8 + modificateur (4,5) | 8 (4 + 4) « vie » | — | 1 être | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles. |
| 2 | Prière de guérison | 2d8 + modificateur (9) | 12 (7 + 5) « vie » | — | 6 êtres | non | instantané | Montant pour chaque être ; incantation de 10 minutes ; sans effet sur les morts-vivants et les créatures artificielles. |
| 3 | Caresse du vampire | la moitié des dégâts nécrotiques infligés | 5 « vie » | — | le lanceur | chaque tour par une action du lanceur | 1 minute (concentration) | Seulement si l'attaque touche. |
| 3 | Mot de guérison de groupe | 1d4 + modificateur (2,5) | 6 (3 + 3) « vie » | — | jusqu'à 6 êtres | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles. |
| 3 | Retour à la vie | 1 | 1 « vie » | — | 1 être mort depuis 1 minute au plus | non | instantané | Le mort revient à la vie avec 1 point de vie. |
| 5 | Rappel à la vie | 1 | 1 « vie » | — | 1 être mort | non | instantané | Le mort revient à la vie avec 1 point de vie. |
| 5 | Soins de groupe | 3d8 + modificateur (13,5) | 17 (9 + 5 + 3) « vie » | — | 6 êtres au plus, dans une sphère de 9 m de rayon | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles. |
| 6 | Guérison | 70 | 70 (7 × 5 × 2) « vie » [lumineux] | — | 1 être | non | instantané | Sans effet sur les morts-vivants et les créatures artificielles. |
| 7 | Régénération | 4d8 + 15 (33) | 33 (7 × 4 + 5) « vie » | — | 1 être | non | 1 heure | — |
| 7 | Régénération | 1 | 1 « vie » | — | 1 être | à chaque tour, au début du tour de la cible | 1 heure | Pendant 1 heure ; la source dit 10 points de vie par minute. |
| 7 | Résurrection | tous ses points de vie | plein « vie » | — | 1 être mort | non | instantané | Le mort revient à la vie avec tous ses points de vie ; le cercle est plein, sans chiffre. |
| 9 | Guérison de groupe | 700 | 700 (7 × 5 × 5 × 4) « vie · répartir » | — | autant d'êtres que voulu, à portée et vus | non | instantané | 700 est le total à répartir entre les êtres ; sans effet sur les morts-vivants et les créatures artificielles. |
| 9 | Résurrection suprême (2 formes) | tous les points de vie | plein « vie » | — | 1 être mort | non | instantané | Pas de dés : ramène à la vie avec tous ses points de vie ; le cercle est plein, sans nombre. |
| 9 | Souhait (Guérir) | tous les points de vie | plein « vie » | — | jusqu'à 20 êtres | non | instantané | Pas de dés : rend tous les points de vie ; le cercle est plein, sans nombre. |

### 4.3 La vie temporaire

| Niv. | Sort | Source (moyenne des dés) | Sur le glyphe | Nature | Cible ou zone | Répété | Durée du sort | À noter |
|---|---|---|---|---|---|---|---|---|
| 1 | Héroïsme | modificateur | 3 « vie » | — | 1 être | au début de chaque tour de la cible | 1 minute (concentration) | Modificateur de la caractéristique d'incantation ; ce qui reste est perdu à la fin du sort. |
| 1 | Simulacre de vie | 1d4 + 4 (6,5) | 7 « vie » | — | le lanceur | non | 1 heure | Pendant 1 heure. |
| 2 | Amélioration des facultés (Endurance de l'ours) | 2d6 (7) | 7 « vie » | — | 1 être | non | 1 heure (concentration) | Perdus à la fin du sort. |

### 4.4 Le maximum de vie

| Niv. | Sort | Source (moyenne des dés) | Sur le glyphe | Nature | Cible ou zone | Répété | Durée du sort | À noter |
|---|---|---|---|---|---|---|---|---|
| 2 | Aide | 5 | 5 « vie · espérance » | — | 3 êtres | non | 8 heures | Le maximum et les points de vie actuels montent tous deux de 5, pendant 8 heures ; montant pour chaque être. |
| 6 | Festin des héros | 2d10 (11) | 11 (7 + 4) « vie · espérance » | — | le lanceur et jusqu'à 12 autres êtres | non | instantané | Après 1 heure de repas, pour 24 heures ; l'être gagne aussi le même nombre de points de vie. |

### 4.5 Pour mémoire : le tableau du Guide du maître

Le livre n'est pas dans les sources du projet. Je n'en ai trouvé qu'une copie, faite le 22 novembre dans un ancien document (`90_archives\bareme_essais\bareme_regles_2026-11-22.md`, partie 8, qui cite les pages 283 et 284). Je la recopie telle quelle, **sans avoir pu la vérifier**. Deux cases me paraissent douteuses, parce que la progression y casse : « une cible, niveau 5 » (7d10, puis 10d10 au niveau suivant) et « plusieurs cibles, niveau 2 » (3d6, puis 6d6). À contrôler dans le livre avant de s'en servir.

| Niveau | Une cible | Moyenne | Plusieurs cibles | Moyenne |
|---|---|---|---|---|
| tour de magie | 1d10 | 5,5 | 1d6 | 3,5 |
| 1 | 2d10 | 11 | 2d6 | 7 |
| 2 | 3d10 | 16,5 | 3d6 (?) | 10,5 |
| 3 | 5d10 | 27,5 | 6d6 | 21 |
| 4 | 6d10 | 33 | 7d6 | 24,5 |
| 5 | 7d10 (?) | 38,5 | 8d6 | 28 |
| 6 | 10d10 | 55 | 11d6 | 38,5 |
| 7 | 11d10 | 60,5 | 12d6 | 42 |
| 8 | 12d10 | 66 | 13d6 | 45,5 |
| 9 | 15d10 | 82,5 | 14d6 | 49 |

D'après ce même document, ce sont des dégâts pour une action, instantanés, avec une sauvegarde qui en épargne la moitié.

## 5. L'outil `moteur_v3/outil_bareme.py`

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

## 6. Vérifications et mesures

- **Contrôles du programme** : chaque cercle nommé dans une clause ou un montant existe bien dans son glyphe ; les 90 clauses de la source sont toutes là ; les montants des glyphes sont la moyenne des dés de la source, sauf quand un modificateur s'ajoute que la source ne donne pas de dés, ou qu'aucun cercle ne porte le montant (le 1d4 d'Agrandissement).
- **Relectures** : quatre relecteurs ont repris contre le texte anglais toutes les clauses et tous les montants. Aucune erreur ; deux oublis, corrigés (les coups des objets animés, l'eau de la forme « Pluie »).
- **Ce qui n'a pas eu de seconde lecture** : les exemples de degrés (annexe A) et les paires que l'écriture sépare (3.4), dont seul le nombre de cercles est recompté par programme.
- **Rien n'a changé ailleurs** : ni sort, ni moteur, ni dessin, ni règle.
- **Temps** : de 16 h 15 à 16 h 32, soit environ 17 minutes.
- **Jetons** : 1,42 million pour les agents (six lecteurs, cinq relecteurs). Les miens ne sont pas dans ce compte.
- **Anciens documents** : j'ai lu `methode_catalogue_prix.md` et `bareme_regles_2026-11-22.md` (dans les archives). Seul le tableau du Guide du maître en vient.

