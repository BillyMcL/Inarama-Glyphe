# -*- coding: utf-8 -*-
"""Compare deux sorts, cercle par cercle : python -B comparer.py hold-person hold-monster (toutes les formes ; la paire la plus proche)."""
from paires import *
def proche(a, b, GL={}):
    if not GL:
        for i, s, g in glyphes(): GL.setdefault(s, []).append((i, g, arbre(g)))
    best = None
    for x in GL[a]:
        for y in GL[b]:
            c, l = apparier(x[2], y[2])
            if best is None or c < best[0]: best = (c, l, x, y)
    return best
if __name__ == "__main__":
    a = sys.argv[1:]
    for k in range(0, len(a), 2):
        c, l, x, y = proche(a[k], a[k + 1])
        print(f"{x[0]} (niv. {SRC[a[k]]['level']}, {x[1]['noyau']['verbe']} · {principal(x[1])[0]}) / {y[0]} (niv. {SRC[a[k+1]]['level']}, {y[1]['noyau']['verbe']} · {principal(y[1])[0]}) : {c} cercle(s)")
        for p in l: q = ligne(p); print("   ", q["ou"], ":", q["a"], "/", q["b"])
