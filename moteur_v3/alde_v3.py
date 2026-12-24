# -*- coding: utf-8 -*-
"""L'écriture arcanique et les mots de l'Alde (remplace la transcription provisoire de RG-16 bis).

Le vocabulaire n'est plus fermé : tout mot fabriqué à partir des 1001 mots de l'Alde est permis.
Deux fichiers de données, livrés par le chantier de l'Alde, qu'on ne corrige pas à la main :
  donnees_v3/alde/signes.json   le tracé de chaque signe (consonne + voyelle), déjà incliné et centré, et son profil de chaque côté
  donnees_v3/alde/mots.json     le mot d'Alde de chaque mot français du lexique, et le nom des onze critères
Un troisième, facultatif, que la conversation glyphes remplit :
  donnees_v3/alde/mots_ajoutes.json   {"MOT NORMALISÉ": {"alde": "…", "fabrication": "racine + racine", "sens": "…"}}

Une syllabe est un couple (consonne ou None, voyelle ou None, False). Le troisième terme ne sert plus : il reste pour ne pas
changer les appels. L'écart entre deux signes n'est pas fixe : il se mesure sur leurs profils (« ligne »).
"""
import json
import os
from collections import defaultdict
from functools import lru_cache

import tables as T

_D = os.path.join(T.DEPOT, "donnees_v3", "alde")
_S = json.load(open(os.path.join(_D, "signes.json"), encoding="utf-8"))
_M = json.load(open(os.path.join(_D, "mots.json"), encoding="utf-8"))
MOTS, CRITERES = dict(_M["mots"]), _M["criteres"]
_A = os.path.join(_D, "mots_ajoutes.json")
AJOUTES = json.load(open(_A, encoding="utf-8")) if os.path.exists(_A) else {}
for _k, _v in AJOUTES.items():
    _n, _pris = T.norm(_k), {a: m for m, a in MOTS.items()}
    if _n in MOTS or _v["alde"] in _pris:
        raise ValueError(f"mots_ajoutes.json : « {_k} » ({_v['alde']}) existe déjà ({_pris.get(_v['alde'], _n)})")
    MOTS[_n] = _v["alde"]
TRAIT, POINT, AIR, CORPS, BLANC = (_S[k] for k in ("trait", "point", "air", "corps", "blanc"))
CONSONNES = "kgtdnrlspbmw"
DIPHTONGUES = {"ai", "au", "eu", "oi", "ei", "ou", "iu"}
SIGNES = {tuple(x or None for x in k.split(".")) + (False,): v for k, v in _S["signes"].items()}
_COTES = {k: ({int(a): b for a, b in v["droite"].items()}, {int(a): b for a, b in v["gauche"].items()}) for k, v in SIGNES.items()}


def alde(mot):
    """Le mot d'Alde, en lettres latines. Le nom d'un critère (tables.Critere) est celui de son cercle."""
    if isinstance(mot, T.Critere):
        return CRITERES[str(mot)]
    n = T.norm(mot)
    if n in MOTS:
        return MOTS[n]
    if n in T.CRITERE_DE:
        return CRITERES[str(T.CRITERE_DE[n])]
    raise KeyError(f"« {mot} » n'a pas de mot en Alde : le fabriquer avec les 1001 mots et l'ajouter à mots_ajoutes.json")


@lru_cache(maxsize=None)
def decouper(m):
    s, i = [], 0
    while i < len(m):
        k = 2 if m[i:i + 2] in DIPHTONGUES else 1
        s.append(m[i:i + k]); i += k
    out, i = [], 0
    while i < len(s):
        if s[i] not in CONSONNES:
            out.append((None, s[i], False)); i += 1
        elif i + 1 < len(s) and s[i + 1] not in CONSONNES:
            out.append((s[i], s[i + 1], False)); i += 2
        else:
            out.append((s[i], None, False)); i += 1
    return tuple(out)


def syllabes(mot):
    return list(decouper(alde(mot)))


def lecture(mot):
    return alde(mot)


@lru_cache(maxsize=None)
def dessin_syllabe(cons, voy, longue=False):
    s = SIGNES[(cons, voy, False)]
    return ("".join('<path d="M' + " L".join(f"{x},{y}" for x, y in p) + '" class="s"/>' for p in s["traits"])
            + "".join(f'<circle cx="{x}" cy="{y}" r="{POINT}" class="f"/>' for x, y in s["points"]))


@lru_cache(maxsize=None)
def ligne(u):
    """(largeur, [place du milieu de chaque signe]) d'une suite de syllabes ; None = blanc entre deux mots. Avant l'échelle."""
    places, x, D, neuf, decal = [], 0.0, {}, True, 0.0
    fin = 0.0
    for s in u:
        if s is None:
            places.append(None); decal = fin + BLANC; neuf = True
            continue
        d, g = _COTES[s]
        if neuf:
            x, D, neuf = decal - min(g.values()), {}, False
        else:
            com = [D[k] - g[k] for k in g if k in D]
            x = max(max(com) + AIR if com else -1e9, max(D.values()) - min(g.values()) - CORPS)
        places.append(x)
        for k, z in d.items():
            D[k] = max(D.get(k, -1e9), z + x)
        fin = max(D.values())
    return fin + AIR, [None if p is None else p + AIR / 2 for p in places]


def _homographes():
    g = defaultdict(list)
    for m in sorted(MOTS):
        g[MOTS[m]].append(m)
    return {m: [x for x in l if x != m] for l in g.values() if len(l) > 1 for m in l}


HOMOGRAPHES = _homographes()          # « tout » et « toutes », un seul et même mot ; le contrôle reste
