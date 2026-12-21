# -*- coding: utf-8 -*-
"""Transcription provisoire des mots en Alde pour le nouveau moteur (RG-16 bis, « piste 2 » de l'étape 1).

Provisoire, en attendant le chantier propre de l'Alde. Par rapport à l'ancien moteur (moteur/translit.py, qui ne change pas) :
  - on garde les consonnes finales et le e final ;
  - é, è, ê deviennent une voyelle longue (la marque A1_LONG de l'alphabet) ;
  - on emploie les cinq consonnes que l'ancienne transcription n'employait jamais :
    ch → kh ; j et g doux → gh ; z → dh ; voyelle nasale → voyelle + ng.
Les mots qui gardent le même dessin (sept paires) ne reçoivent aucune graphie inventée : HOMOGRAPHES les liste, et le
contrôle comme le moteur les signalent quand un glyphe en emploie un.

Le dessin d'une syllabe est celui de l'ancien moteur : moteur/alde.py, a1_syll (appelé, pas recopié ni changé).
"""
import os
import re
import sys
import unicodedata
from collections import defaultdict

import tables as T

sys.path.insert(0, os.path.join(T.DEPOT, "moteur"))
import alde as ALDE_ANCIEN            # noqa: E402  (module sans effet à l'import : des tables et des fonctions)

VOYELLES = "aeiouE"
CONSONNES_SIMPLES = "pbfvmtdnkglrsyw"
CONSONNES_LIBRES = {"K": "kh", "D": "dh", "G": "gh", "N": "ng"}


def _sans_accents(w):
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")


def jetons(mot):
    """Les phonèmes d'un mot : consonnes (« p », « kh »…), voyelles (« a »…), « E » pour la voyelle longue."""
    w = str(mot).lower().replace("œ", "oe").replace("æ", "ae")
    w = re.sub(r"[éèê]", "E", w)
    w = _sans_accents(w)
    w = re.sub(r"[^a-zE]", "", w)
    w = re.sub(r"c(?=[eiyE])", "s", w)
    w = re.sub(r"g(?=[eiyE])", "J", w)
    regles = [("eau", "o"), ("au", "o"), ("ou", "u"), ("oi", "wa"), ("ai", "e"), ("ei", "e"), ("eu", "e"), ("oe", "e"),
              ("ill", "y"), ("ph", "f"), ("ch", "K"), ("qu", "k"), ("gu", "g"), ("gn", "ny"), ("th", "t"),
              ("x", "ks"), ("z", "D"), ("j$", "g"), ("J", "G"), ("j", "G"), ("c(?=[ei])", "s"), ("c", "k"), ("h", ""),
              ("y(?=[^aeiouE]|$)", "i"),
              ("(an|am|en|em)(?=[^aeiouE]|$)", "aN"), ("(on|om)(?=[^aeiouE]|$)", "oN"), ("(in|im)(?=[^aeiouE]|$)", "eN"),
              (r"(.)\1", r"\1")]
    for a, b in regles:
        w = re.sub(a, b, w)
    out = []
    for ch in w:
        if ch in CONSONNES_LIBRES:
            out.append(CONSONNES_LIBRES[ch])
        elif ch in VOYELLES or ch in CONSONNES_SIMPLES:
            out.append(ch)
    return out


def syllabes(mot):
    """Syllabes (consonne ou None, voyelle ou None, longue ?) : une consonne suivie d'une voyelle font une syllabe."""
    t, out, i = jetons(mot), [], 0
    while i < len(t):
        c = t[i]
        if c in VOYELLES:
            out.append((None, "e" if c == "E" else c, c == "E")); i += 1
        elif i + 1 < len(t) and t[i + 1] in VOYELLES:
            v = t[i + 1]
            out.append((c, "e" if v == "E" else v, v == "E")); i += 2
        else:
            out.append((c, None, False)); i += 1
    return out or [(None, "a", False)]


def lecture(mot):
    return "-".join((c or "") + (v or "") + ("ː" if l else "") for c, v, l in syllabes(mot))


def dessin_syllabe(cons, voy, longue):
    """Le tracé d'une syllabe (alphabet 1, à l'encre), par l'ancien moteur."""
    return ALDE_ANCIEN.a1_syll("ink", cons, voy, long=longue)


def _homographes():
    mots = sorted(T.LEXIQUE) + sorted({T.norm(c) for c in T.CRITERES} - set(T.LEXIQUE))
    groupes = defaultdict(list)
    for m in mots:
        groupes[tuple(syllabes(m))].append(m)
    out = {}
    for g in groupes.values():
        if len(g) > 1:
            for m in g:
                out[m] = [x for x in g if x != m]
    return out


HOMOGRAPHES = _homographes()          # mot normalisé → les autres mots du lexique qui ont le même dessin
