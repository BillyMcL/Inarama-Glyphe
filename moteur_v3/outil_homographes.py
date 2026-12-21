# -*- coding: utf-8 -*-
"""Relève les mots du lexique que l'ancien moteur dessine de la même façon en Alde (RG-16 bis), et mesure deux pistes.

    python -B moteur_v3/outil_homographes.py [--json]

Lecture seule : rien n'est changé dans l'ancien moteur, et aucune piste n'est appliquée au dessin.
Le dessin d'un mot, dans l'ancien moteur, est sa suite de syllabes (consonne, voyelle) dans gen_glyphs.LEX :
  1. les 13 mots écrits à la main dans gen_glyphs.LEX ;
  2. puis les mots de spells.WORDS (phonèmes écrits à la main) ;
  3. puis, pour tout autre mot, convert.word() : spells.syll(translit.alde(mot)).
"""
import json
import os
import re
import sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import tables as T                                   # noqa: E402
sys.path.insert(0, os.path.join(T.DEPOT, "moteur"))
import gen_glyphs as GG                              # noqa: E402  (construit ses glyphes de démonstration à l'import)
import spells as SP                                  # noqa: E402  (remplit GG.LEX avec spells.WORDS)
import translit as TR                                # noqa: E402

LEX_DE_DEPART = dict(GG.LEX)       # après import de spells : les 13 mots de gen_glyphs + spells.WORDS


def dessin_actuel(mot):
    """Suite de syllabes que l'ancien moteur trace pour ce mot (sans le modifier : on ne touche pas à GG.LEX)."""
    n = T.norm(mot)
    if n in LEX_DE_DEPART:
        return tuple(LEX_DE_DEPART[n])
    return tuple(SP.syll(TR.alde(n)))


def alde_fidele(mot, consonnes_libres=False):
    """Piste 1 (mesurée, pas appliquée) : la même transcription, sans jeter les consonnes finales ni le e final,
    et en gardant é/è/ê comme une voyelle longue (« E »).
    Piste 2 (consonnes_libres) : en plus, les cinq consonnes de l'Alde que la transcription n'emploie jamais
    (th, dh, kh, gh, ng) prennent les sons qu'elle confond aujourd'hui : ch → kh, j et g doux → gh, z → dh,
    voyelle nasale → voyelle + ng."""
    w = mot.lower()
    w = re.sub(r"[éèê]", "E", w)
    w = TR.strip(w)
    w = re.sub(r"c(?=[eiy])", "s", w); w = re.sub(r"g(?=[eiy])", "J", w)
    libres = [("ch", "K"), ("z", "D"), ("J", "G"), ("j", "G")] if consonnes_libres else [("ch", "s"), ("z", "s"), ("J", "y"), ("j", "y")]
    nasales = ([("(an|am|en|em)(?=[^aeiouE]|$)", "aN"), ("(on|om)(?=[^aeiouE]|$)", "oN"), ("(in|im)(?=[^aeiouE]|$)", "eN")]
               if consonnes_libres else
               [("(an|am|en|em)(?=[^aeiouE]|$)", "an"), ("(on|om)(?=[^aeiouE]|$)", "on"), ("(in|im)(?=[^aeiouE]|$)", "en")])
    rules = [("eau", "o"), ("au", "o"), ("ou", "u"), ("oi", "wa"), ("ai", "e"), ("ei", "e"), ("eu", "e"), ("oe", "e"),
             ("ill", "y"), ("ph", "f")] + libres[:1] + [("qu", "k"), ("gu", "g"), ("gn", "ny"), ("th", "t"),
             ("x", "ks")] + libres[1:2] + [("j$", "g")] + libres[2:] + [("c(?=[ei])", "s"), ("c", "k"), ("h", ""),
             ("y(?=[^aeiouE]|$)", "i")] + nasales + [(r"(.)\1", r"\1")]
    for a, b in rules:
        w = re.sub(a, b, w)
    out = []
    for ch in w:
        if ch == "E":
            out.append("E")
        elif ch in "KDGN":
            out.append({"K": "kh", "D": "dh", "G": "gh", "N": "ng"}[ch])
        elif ch in "aeiou" or ch in "pbfvmtdnkglrsyw":
            out.append(ch)
    syl, i = [], 0
    while i < len(out):
        c = out[i]
        if c in "aeiouE":
            syl.append((None, c)); i += 1
        elif i + 1 < len(out) and out[i + 1] in "aeiouE":
            syl.append((c, out[i + 1])); i += 2
        else:
            syl.append((c, None)); i += 1
    return tuple(syl)


def groupes(dessin, mots):
    g = defaultdict(list)
    for m in mots:
        g[dessin(m)].append(m)
    return [sorted(v) for v in g.values() if len(v) > 1]


def lecture(syl):
    return "-".join((c or "") + (v or "") for c, v in syl)


def main(argv):
    mots = sorted(T.LEXIQUE)
    criteres = sorted({T.norm(c) for c in T.CRITERES} - set(mots))
    actuels = groupes(dessin_actuel, mots + criteres)
    actuels.sort(key=lambda g: (-len(g), g))
    piste1 = groupes(alde_fidele, mots + criteres)
    def a2(m): return alde_fidele(m, consonnes_libres=True)
    piste2 = groupes(a2, mots + criteres)
    if "--json" in argv:
        print(json.dumps({"actuels": [{"mots": g, "dessin": lecture(dessin_actuel(g[0]))} for g in actuels],
                          "piste1": [{"mots": g, "dessin": lecture(alde_fidele(g[0]))} for g in piste1],
                          "piste2": [{"mots": g, "dessin": lecture(a2(g[0]))} for g in piste2]},
                         ensure_ascii=False, indent=1))
        return 0
    n_mots = sum(len(g) for g in actuels)
    print(f"Aujourd'hui : {len(actuels)} groupes, {n_mots} mots (sur {len(mots)} + {len(criteres)} noms de critères) partagent un dessin.")
    for g in actuels:
        print(f"  {lecture(dessin_actuel(g[0])):<16} " + ", ".join(m.lower() for m in g))
    print(f"\nPiste 1 (transcription qui ne jette rien) : {len(piste1)} groupes, {sum(len(g) for g in piste1)} mots.")
    for g in piste1:
        print(f"  {lecture(alde_fidele(g[0])):<16} " + ", ".join(m.lower() for m in g))
    tailles = defaultdict(int)
    for g in piste1:
        tailles[len(g)] += 1
    print("  tailles des groupes restants :", dict(sorted(tailles.items())))
    print(f"\nPiste 2 (piste 1 + th, dh, kh, gh, ng) : {len(piste2)} groupes, {sum(len(g) for g in piste2)} mots.")
    for g in piste2:
        print(f"  {lecture(a2(g[0])):<16} " + ", ".join(m.lower() for m in g))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
