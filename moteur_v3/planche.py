# -*- coding: utf-8 -*-
"""La planche d'essai d'un sort : le glyphe déclaré dessiné, le tableau d'encodage tiré des clauses, ce que la planche
montre, ce que le moteur n'a pas su faire, les doutes de l'écrivain et le classement du relecteur. Une page HTML qui
s'ouvre sans outil (styles et dessins dedans), et un fichier SVG par forme à côté.

    python -B moteur_v3/planche.py <dossier de sortie> <resultats.json> <glyphe.json>...
"""
import html
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables as T                       # noqa: E402
import glyphe as G                       # noqa: E402
from glyphe import parcourir, liste      # noqa: E402
from controle import controler, REFUS      # noqa: E402
from dessin import dessiner                # noqa: E402
import controle_dessin as CD               # noqa: E402

QUESTION = "question pour l'utilisateur"


def E(x):
    return html.escape(str(x), quote=False)


MONTRE = {   # la consigne de l'étape 3 : une mécanique par sort (à jour des réponses du 22 décembre, 16 h 35)
    "inflict-wounds": "la pile seule",
    "fireball": "une zone, un symbole d'élément, « assuré »",
    "mage-armor": "un sort sur soi, deux conditions",
    "weird": "une orbite, des satellites, la fin du sort sur la Durée",
    "detect-thoughts": "l'ancrage et le lien « choix »",
    "find-steed": "l'être décrit à l'intérieur du cercle « appel »",
    "finger-of-death": "le médaillon avec son Noyau, le satellite complexe",
    "heroes-feast": "le sous-glyphe",
    "control-weather": "le pas, les bornes",
    "prismatic-spray": "le lien « hasard », sept orbites, un rayon sous un autre verbe",
}


def decrire(v):
    """La valeur en clair, pour le tableau d'encodage."""
    if not isinstance(v, dict):
        return "—"
    s = v.get("sorte")
    if s in ("vide", "plein"):
        return f"{s} ({v.get('nature', '?')})"
    if s == "degre":
        return f"degré {v.get('forme')}"
    if s == "nombre":
        f = v.get("formes") or []
        op = v.get("operation")
        try:
            tot = G.valeur_d_un_nombre(v)
        except Exception:
            tot = None
        ecrit = (" × " if op == "produit" else " + ").join(map(str, f))
        exc = v.get("exception")
        ex = f", exception {exc.get('forme')} « {exc.get('mot')} »" if isinstance(exc, dict) else ""
        return f"{tot} = {ecrit}{ex}" if len(f) > 1 else f"{tot}{ex}"
    if s == "bornes":
        return f"de {decrire(v.get('plancher'))} (plancher) à {decrire(v.get('plafond'))} (plafond)"
    if s == "attente":
        return (f"en attente (aujourd'hui : {decrire(v['ancienne'])})" if isinstance(v.get("ancienne"), dict)
                else "en attente du barème, sans valeur d'aujourd'hui (aucune forme tracée)")
    if s == "barrieres":
        f = v.get("formes")
        return f if isinstance(f, str) else " + ".join(map(str, f)) if isinstance(f, list) else "?"
    if s == "silhouette":
        return f"silhouette {v.get('forme')}"
    if s == "au_lancement":
        return "fixée au lancement"
    return str(s)


def annotation(o):
    d = o.donnees
    if o.genre == "medaillon":
        return f"Noyau {(d.get('noyau') or {}).get('verbe')}"
    if o.genre in ("petite_pile", "complexe", "sous_glyphe"):
        return ""
    mots = [o.critere] + [m for m in liste(d.get("mots")) if isinstance(m, str)]
    mots += [s.get("maniere") for s in liste(d.get("symboles")) if isinstance(s, dict) and s.get("maniere")]
    if d.get("mesure"):
        mots.append(d["mesure"])
    if d.get("unite"):
        mots.append(d["unite"])
    return " · ".join(str(m) for m in mots)


def accessoires(o):
    d = o.donnees
    out = []
    syms = [f"symbole {s.get('element') or s.get('face')}" for s in liste(d.get("symboles")) if isinstance(s, dict)]
    if syms:
        out.append(", ".join(syms))
    for a in liste(d.get("angles")):
        if isinstance(a, dict):
            out.append(f"« {a.get('mot')} » ({'angle complet' if a.get('porte') == 'cercle' else 'arcs'})")
    v = d.get("valeur") if isinstance(d.get("valeur"), dict) else {}
    if v.get("sorte") == "nombre" and v.get("operation") == "produit":
        out.append("« fois » (posé par le moteur)")
    if v.get("sorte") == "bornes":
        out.append("« plancher », « plafond » (arcs posés par le moteur)")
    return " ; ".join(out)


def place(o):
    return {"anneau": "pile", "ancrage": "pile (ancrage)", "orbite": "orbite", "satellite": "satellite",
            "anneau_complexe": "anneau d'un satellite complexe", "dehors": "dehors"}.get(o.place, o.place)


def regles_montrees(g, objets):
    """Les règles que la planche fait voir, tirées de ce que porte le glyphe."""
    r = ["RS-01, RS-02, RS-02 bis (la pile en couches)", "RT-02, RT-03, RT-09 (cercles annotés, étiquettes, écriture déclarée)",
         "RG-16 bis (l'Alde, transcription provisoire)"]
    vals = [o.donnees.get("valeur") for o in objets if isinstance(o.donnees.get("valeur"), dict)]
    sortes = Counter(v.get("sorte") for v in vals)
    formes = [f for v in vals for f in (v.get("formes") if isinstance(v.get("formes"), list) else [v.get("forme")])]
    if 1 in formes or 2 in formes:
        r.append("RG-15 (le 1 et le 2 selon la polarité du verbe)")
    if sortes.get("vide"):
        r.append("RT-04, RT-07, RG-17 à RG-20 (le cercle vide)")
    if any(v.get("sorte") == "nombre" and v.get("operation") == "produit" for v in vals):
        r.append("RA-11 (« fois » posé par le moteur)")
    if any(v.get("sorte") == "nombre" and isinstance(v.get("exception"), dict) for v in vals):
        r.append("RA-17, RA-18 (la forme qui fait exception)")
    if any(liste(o.donnees.get("angles")) for o in objets):
        r.append("RA-01 à RA-10 (arcs et angles complets)")
    if sortes.get("bornes"):
        r.append("RA-19 (deux bornes, plancher et plafond)")
    if sortes.get("attente"):
        r.append("RC-45 (valeur en attente)")
    if any(o.genre == "satellite" for o in objets):
        r.append("RS-06, charte S-14, S-16, RG-06, RG-07 (satellites)")
    if any(liste(o.donnees.get("symboles")) for o in objets):
        r.append("charte S-15, SY-24, RG-11 (symboles)")
    if any(o.place == "orbite" for o in objets):
        r.append("RS-03, RS-04, RG-08 à RG-10 (orbites, trait simple, polygone)")
    if any(o.place == "ancrage" for o in objets):
        r.append("l'Impact d'ancrage")
    mots_liens = Counter(T.norm(l.get("mot")) for l in liste(g.get("liens")) if isinstance(l, dict) and isinstance(l.get("mot"), str))
    if mots_liens.get("CHOIX"):
        r.append("RL-01 à RL-05, RL-09 (lien « choix »)")
    if mots_liens.get("HASARD"):
        r.append("RL-01 à RL-05, RL-10 (lien « hasard »)")
    if any(l.get("egaux") for l in liste(g.get("liens")) if isinstance(l, dict)):
        r.append("RL-07 (le pas : deux satellites égaux liés)")
    if any(o.genre == "complexe" for o in objets):
        r.append("RS-07, RS-07 bis, RS-08 (satellite complexe)")
    if any(o.genre == "medaillon" for o in objets):
        r.append("RS-09 à RS-11 (médaillon à Noyau propre)")
    if any(o.genre == "petite_pile" for o in objets):
        r.append("RS-09 (petite pile sans Noyau, en orbite)")
    if any(o.genre == "sous_glyphe" for o in objets):
        r.append("RS-12 à RS-14 (sous-glyphe)")
    if any(o.critere == "condition" and o.genre == "satellite"
           and "TANTQUE" in [T.norm(m) for m in liste(o.donnees.get("mots")) if isinstance(m, str)] for o in objets):
        r.append("la fin du sort : satellite Condition « tantque » sur la Durée")
    return r


def tableau_bases(m):
    """RG-21 à RG-23 : pour chaque cercle, la base choisie, ce qui est posé sur ses emplacements, et pourquoi."""
    lignes = []
    for cid, place, d, traits, rin, rout in m.dispositions:
        elems = ", ".join(d.elements or []) or "rien"
        lignes.append(f"<tr><td><code>{E(cid)}</code></td><td>{E(place)}</td><td>{d.base}</td><td>{E(elems)}</td><td>{E(d.raison)}</td></tr>")
    return ("<h2>Les bases de disposition (RG-21 à RG-23)</h2><p class='ref'>Pour chaque cercle : la base choisie (la base b divise le "
            "cercle en 2b emplacements, le premier au nord), ce qui occupe ses emplacements (angles en degrés, 90 = nord, 0 = est), "
            "et pourquoi cette base.</p><table><tr><th>cercle</th><th>place</th><th>base</th><th>emplacements occupés</th><th>raison</th></tr>"
            + "".join(lignes) + "</table>")


def tableau_tailles(m):
    """RG-26 : pour chaque cercle, sa taille et ce qui l'a fixée (chaque raison qui l'a fait grandir, dans l'ordre)."""
    lignes = []
    vus = set()
    for cid, place, d, traits, rin, rout in m.dispositions:
        if cid in vus:
            continue
        vus.add(cid)
        c = m.cercles.get(cid)
        etapes = getattr(c, "tailles", []) if c is not None else []
        quoi = " → ".join(f"{r:g} : {t}" for r, t in etapes) or "—"
        fixe = etapes[-1][1] if etapes else "—"
        lignes.append(f"<tr><td><code>{E(cid)}</code></td><td>{E(place)}</td><td>{rin:.0f}</td><td>{rout:.0f}</td>"
                      f"<td><b>{E(fixe)}</b><br><span class='ref'>{E(quoi)}</span></td></tr>")
    piles = []
    for p in m.pile.toutes_les_piles():
        if p.id is not None and not p.principal:
            piles.append(f"<li><code>{E(p.id)}</code> : rayon de la pile {p.r_pile:.0f}, encombrement {p.r_total:.0f} (la somme de ses anneaux)</li>")
    return ("<h2>Les tailles (RG-26)</h2><p class='ref'>Rayon du cercle intérieur (où sont inscrites les formes, où passe le trait "
            "d'une étiquette) et rayon extérieur. En gras, ce qui a fixé la taille ; dessous, chaque raison qui l'a fait grandir, dans "
            "l'ordre (rayon atteint : raison). Un cercle prend la plus petite taille où ses formes et son écriture se lisent.</p>"
            "<table><tr><th>cercle</th><th>place</th><th>r. intérieur</th><th>r. extérieur</th><th>ce qui l'a fixée</th></tr>"
            + "".join(lignes) + "</table>" + (("<h3>Les piles secondaires</h3><ul>" + "".join(piles) + "</ul>") if piles else ""))


def liste_bandeaux(m):
    if not m.bandeaux_etiquette:
        return "<h3>Étiquettes passées en bandeau (RG-25)</h3><p>Aucune.</p>"
    return ("<h3>Étiquettes passées en bandeau (RG-25)</h3><ul>"
            + "".join(f"<li><code>{E(i)}</code> : {E(q)}</li>" for i, q in m.bandeaux_etiquette) + "</ul>")


TETE = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>{titre}</title><style>
body {{ margin:0; background:#E7EAE6; color:#1D2327; font-family:"Segoe UI",system-ui,sans-serif; font-size:15px; line-height:1.45 }}
.wrap {{ max-width:1180px; margin:auto; padding:24px; display:grid; gap:18px }}
h1 {{ font-family:Georgia,serif; margin:0 }} h2 {{ font-family:Georgia,serif; margin:0 0 6px; border-top:2px solid #1D2327; padding-top:10px; font-size:1.2rem }}
h3 {{ margin:6px 0 2px; font-size:1rem }}
figure {{ margin:0; background:#F3F5F2; border:1px solid #C3CBC7; padding:10px }} figure svg {{ display:block; width:100%; height:auto; max-height:1100px }}
figcaption {{ font-family:Consolas,monospace; font-size:.8rem; color:#5C676C; margin-top:6px }}
table {{ border-collapse:collapse; width:100%; background:#F3F5F2; font-size:.88rem }}
th {{ text-align:left; font-weight:600; border-bottom:1px solid #1D2327; padding:5px 6px; font-size:.78rem; color:#5C676C }}
td {{ border-bottom:1px solid #C3CBC7; padding:4px 6px; vertical-align:top }}
code {{ font-family:Consolas,monospace; font-size:.85rem }}
.ref {{ color:#5C676C; font-size:.85rem }} .refus {{ color:#9b1c1c }} ul {{ margin:4px 0 }} details {{ background:#F3F5F2; padding:6px 10px }}
a {{ color:#1D2327 }}
</style></head><body><div class="wrap">"""


def page(cle, nom, montre, glyphes, res, sortie):
    """glyphes : liste de (chemin du fichier, glyphe). res : résultat de l'écrivain et du relecteur."""
    out = [TETE.format(titre=E(nom))]
    out.append("<p class='ref'><a href='index.html'>← toutes les planches</a></p>")
    out.append(f"<h1>{E(nom)} <span class='ref'>(5e, {E(cle)})</span></h1>")
    out.append(f"<p><b>Ce que la planche doit montrer :</b> {E(montre)}. <span class='ref'>Écriture déclarée seulement. "
               f"Moteur : <code>moteur_v3/dessin.py</code>. Format : glyphe-essai-2.</span></p>")
    bilan = []
    for chemin, g in glyphes:
        base = os.path.splitext(os.path.basename(chemin))[0]
        svg, cs_moteur, ctl, mot = dessiner(g, avec_moteur=True)
        sans, avec = CD.resume(ctl)
        open(os.path.join(sortie, base + ".svg"), "w", encoding="utf-8").write(svg)
        cs_controle = controler(g)
        objets = parcourir(g)
        refus = [c for c in cs_controle if c.niveau == REFUS]
        noyau = g.get("noyau") or {}
        out.append(f"<h2>Forme « {E(g.get('forme'))} »</h2>")
        out.append(f"<figure>{svg}<figcaption>Glyphe déclaré. Image seule : <a href='{E(base)}.svg'>{E(base)}.svg</a> · "
                   f"Noyau : {E(noyau.get('verbe'))} · contrôle : {'ACCEPTÉ' if not refus else 'REFUSÉ'}</figcaption></figure>")
        out.append(f"<p><b>Ressenti :</b> {E(g.get('ressenti'))}</p>")
        # le tableau d'encodage, un cercle par ligne
        cites = {}
        for c in liste(g.get("clauses")):
            if isinstance(c, dict):
                for i in liste(c.get("cercles")):
                    cites.setdefault(i, []).append(c.get("n"))
        lignes = []
        for o in objets:
            cl = ", ".join(map(str, cites.get(o.id, []))) or ("— (Interaction en attente)" if o.critere == "interaction" else "—")
            lignes.append(f"<tr><td><code>{E(o.id)}</code></td><td>{E(place(o))}</td><td>{E(o.critere or o.genre)}</td>"
                          f"<td>{E(decrire(o.donnees.get('valeur')))}</td><td>{E(annotation(o))}</td><td>{E(accessoires(o))}</td>"
                          f"<td>{E(cl)}</td></tr>")
        out.append("<h2>Tableau d'encodage (un cercle par ligne)</h2><table><tr><th>id</th><th>place</th><th>critère</th><th>valeur</th>"
                   "<th>annotation (déclarée)</th><th>symboles, angles</th><th>clauses</th></tr>" + "".join(lignes) + "</table>")
        if liste(g.get("liens")):
            ll = "".join(f"<tr><td><code>{E(l.get('de'))}</code></td><td><code>{E(l.get('vers'))}</code></td><td>{E(l.get('mot'))}</td>"
                         f"<td>{'oui' if l.get('egaux') else ''}</td></tr>" for l in liste(g.get("liens")) if isinstance(l, dict))
            out.append("<h3>Les liens</h3><table><tr><th>de</th><th>vers</th><th>mot</th><th>égaux</th></tr>" + ll + "</table>")
        lc = []
        for c in liste(g.get("clauses")):
            if not isinstance(c, dict):
                continue
            dev = c.get("devenir")
            quoi = (", ".join(map(str, liste(c.get("cercles")))) if dev == "écrite" else c.get("regle") if dev == "non écrite"
                    else c.get("manque", ""))
            lc.append(f"<tr><td>{E(c.get('n'))}</td><td>{E(c.get('texte'))}</td><td>{E(dev)}</td><td>{E(quoi)}</td>"
                      f"<td>{E(c.get('jeu', ''))}</td></tr>")
        out.append("<h3>Les clauses de la source</h3><table><tr><th>n</th><th>clause</th><th>devenir</th>"
                   "<th>cercles, règle ou manque</th><th>terme de jeu</th></tr>" + "".join(lc) + "</table>")
        out.append("<h2>Les règles que la planche montre</h2><ul>" + "".join(f"<li>{E(x)}</li>" for x in regles_montrees(g, objets)) + "</ul>")
        lm = [f"<li><b>[{E(r)}]</b> {E(msg)}</li>" for r, msg in cs_moteur]
        lk = [f"<li class='{'refus' if c.niveau == REFUS else ''}'><b>{E(c.niveau)} [{E(c.regle)}]</b> {E(c.chemin)} : {E(c.message)}</li>"
              for c in cs_controle]
        ind = liste(g.get("indications"))
        out.append("<h2>Ce que le moteur n'a pas su faire</h2>"
                   + ("<ul>" + "".join(lm) + "</ul>" if lm else "<p>Rien : toutes les places ont été trouvées par les règles.</p>")
                   + f"<p><b>Indications de placement employées :</b> {'aucune' if not ind else E(json.dumps(ind, ensure_ascii=False))}.</p>"
                   + "<h3>Le contrôle du format</h3>" + ("<ul>" + "".join(lk) + "</ul>" if lk else "<p>Aucun constat.</p>"))
        ld = "".join(f"<li class='refus'><b>[{E(c)} · {E(r)}]</b> {E(msg)}</li>" for c, r, msg, e in sans)
        le = "".join(f"<li><b>[{E(c)} · {E(r)}]</b> {E(msg)}<br><i>expliqué : {E(e)}</i></li>" for c, r, msg, e in avec)
        out.append(tableau_bases(mot) + liste_bandeaux(mot) + tableau_tailles(mot))
        out.append("<h2>Le contrôle du dessin</h2>"
                   f"<p class='ref'>Il mesure le dessin produit (textes traversés ou touchés par un trait, textes hors de leur bande, "
                   f"chevauchements, textes cachés, liens qui ne touchent pas ou qui passent au-dessus d'un satellite, écriture plus petite "
                   f"que {CD.SEUIL_AK} (75 % de celle des anneaux), annotations hors des points cardinaux, mots de cercle vide le long d'une "
                   f"forme, pointes de polygone cachées (RG-24), copies hors de leur base ou non symétriques (RG-21, RG-23)). "
                   f"Planche rendue : {'oui' if not sans else 'NON'}.</p>"
                   + (f"<p><b>Lignes sans explication ({len(sans)}) :</b></p><ul>{ld}</ul>" if sans else "<p>Aucune ligne sans explication.</p>")
                   + (f"<p><b>Lignes expliquées par un conflit réel entre deux règles ({len(avec)}) :</b></p><ul>{le}</ul>" if avec else ""))
        bilan.append({"fichier": base, "forme": g.get("forme"), "refus": len(refus), "moteur": cs_moteur,
                      "dessin_sans": [list(x) for x in sans], "dessin_avec": [list(x) for x in avec],
                      "controle": [(c.niveau, c.regle, c.message) for c in cs_controle],
                      "bases": [(cid, place, d.base, d.elements, d.raison) for cid, place, d, tr, ri, ro in mot.dispositions],
                      "tailles": {cid: (round(ri, 1), round(ro, 1), getattr(mot.cercles.get(cid), "tailles", []))
                                  for cid, place, d, tr, ri, ro in mot.dispositions},
                      "bandeaux": mot.bandeaux_etiquette})
    # l'écrivain et le relecteur
    e, r = (res or {}).get("ecrivain") or {}, (res or {}).get("relecteur") or {}
    par = {}
    for d in e.get("doutes", []):
        par.setdefault(d.get("sorte"), []).append(d)
    if e.get("changements"):
        out.append(f"<h2>Ce que la reprise a changé ({len(e['changements'])})</h2><table><tr><th>où</th><th>avant</th><th>après</th><th>décision</th></tr>"
                   + "".join(f"<tr><td>{E(c.get('ou'))}</td><td>{E(c.get('avant'))}</td><td>{E(c.get('apres'))}</td><td>{E(c.get('decision'))}</td></tr>"
                             for c in e["changements"]) + "</table>")
    if e.get("contradictions"):
        out.append(f"<h2>Une décision contre une règle ou la source ({len(e['contradictions'])})</h2><ul>" + "".join(
            f"<li><b>{E(c.get('decision'))}</b> contre <b>{E(c.get('contredit'))}</b> : {E(c.get('texte'))} <i>Proposition : {E(c.get('proposition'))}</i></li>"
            for c in e["contradictions"]) + "</ul>")
    out.append(f"<h2>Les doutes de l'écrivain ({len(e.get('doutes', []))})</h2>")
    for sorte, ds in par.items():
        out.append(f"<h3>{E(sorte)} ({len(ds)})</h3><ul>" + "".join(
            f"<li><b>clause {E(d.get('clause'))} :</b> {E(d.get('texte'))}"
            + (f" <i>Proposition : {E(d['proposition'])}</i>" if d.get("proposition") else "") + "</li>" for d in ds) + "</ul>")
    corriges = [d for d in r.get("doutes", []) if d.get("suite")]
    out.append(f"<h2>Le relecteur ({len(r.get('doutes', []))} points classés, dont {len(corriges)} corrigés depuis)</h2>"
               "<p class='ref'>Il n'a reçu que la source et le glyphe, sans le raisonnement de l'écrivain. Il ne corrige rien.</p>")
    if corriges:
        out.append(f"<h3>Corrigés depuis ({len(corriges)})</h3><ul>" + "".join(
            f"<li><b>{E(d.get('ou'))}</b> : {E(d.get('texte'))} <i>Correction : {E(d['suite'])}</i></li>" for d in corriges) + "</ul>")
    for cl in ("erreur certaine", "erreur possible", "manque", QUESTION):
        ds = [d for d in r.get("doutes", []) if d.get("classe") == cl and not d.get("suite")]
        if ds:
            out.append(f"<h3>{E(cl)} ({len(ds)})</h3><ul>" + "".join(
                f"<li><b>{E(d.get('ou'))}</b> — <i>{E(d.get('faute_connue'))}</i> : {E(d.get('texte'))}</li>" for d in ds) + "</ul>")
    out.append("<details><summary>Ce que dit le glyphe, lu à rebours</summary><div style='white-space:pre-wrap'>"
               + E(r.get("lecture_a_rebours", "")) + "</div></details>")
    if r.get("decisions"):
        out.append("<details><summary>Les décisions de l'utilisateur, relues dans le glyphe</summary><table><tr><th>décision</th><th>respectée</th>"
                   "<th>remarque</th></tr>" + "".join(f"<tr><td>{E(c.get('decision'))}</td><td>{E(c.get('respectee'))}</td><td>{E(c.get('texte'))}</td></tr>"
                                                      for c in r["decisions"]) + "</table></details>")
    comp = "".join(f"<tr><td>{E(c.get('source'))}</td><td>{E(c.get('glyphe'))}</td><td>{E(c.get('accord'))}</td></tr>"
                   for c in r.get("comparaison", []))
    out.append("<details><summary>Comparaison avec la source, clause par clause</summary><table><tr><th>source</th>"
               "<th>glyphe</th><th>accord</th></tr>" + comp + "</table></details>")
    out.append("</div></body></html>")
    open(os.path.join(sortie, cle + ".html"), "w", encoding="utf-8").write("".join(out))
    return bilan


def index(sortie, ordre, noms, bilans, res):
    lignes = []
    for cle in ordre:
        e, r = (res.get(cle) or {}).get("ecrivain") or {}, (res.get(cle) or {}).get("relecteur") or {}
        cnt = Counter(d.get("classe") for d in r.get("doutes", []) if not d.get("suite"))
        b = bilans.get(cle, [])
        lignes.append(f"<tr><td><a href='{E(cle)}.html'>{E(noms.get(cle))}</a></td><td>{E(MONTRE.get(cle))}</td><td>{len(b)}</td>"
                      f"<td>{'oui' if b and all(x['refus'] == 0 for x in b) else 'non'}</td><td>{sum(len(x['moteur']) for x in b)}</td>"
                      f"<td>{sum(len(x['dessin_sans']) for x in b)} / {sum(len(x['dessin_avec']) for x in b)}</td>"
                      f"<td>{len(e.get('doutes', []))}</td><td>{cnt.get('erreur certaine', 0)}</td><td>{cnt.get('erreur possible', 0)}</td>"
                      f"<td>{cnt.get('manque', 0)}</td><td>{cnt.get(QUESTION, 0)}</td></tr>")
    html_ = (TETE.format(titre="Refonte du moteur : les planches des dix sorts")
             + "<h1>Refonte du moteur : les planches des dix sorts</h1><p>Écriture déclarée, nouveau moteur. Les dix sorts sont repris selon les "
               "réponses de l'utilisateur du 22 décembre (16 h 35). À lire en premier : <code>refonte_moteur\\encodage_dix_sorts.md</code>.</p><table><tr><th>sort</th><th>ce qu'il montre</th><th>formes</th><th>dessiné</th>"
               "<th>constats du moteur</th><th>contrôle du dessin (sans explication / expliquées)</th><th>doutes de l'écrivain</th>"
               "<th>erreurs certaines qui restent</th><th>erreurs possibles qui restent</th><th>manques qui restent</th>"
               "<th>questions</th></tr>" + "".join(lignes) + "</table></div></body></html>")
    open(os.path.join(sortie, "index.html"), "w", encoding="utf-8").write(html_)


if __name__ == "__main__":
    sortie, resultats = sys.argv[1], sys.argv[2]
    os.makedirs(sortie, exist_ok=True)
    res = {x["cle"]: x for x in json.load(open(resultats, encoding="utf-8"))}
    par_cle, bilans, noms, ordre = {}, {}, {}, []
    for f in sys.argv[3:]:
        cle = os.path.basename(f).split("__")[0].replace(".json", "")
        if cle not in par_cle:
            ordre.append(cle)
        par_cle.setdefault(cle, []).append(f)
    for cle in ordre:
        gs = [(f, json.load(open(f, encoding="utf-8"))) for f in par_cle[cle]]
        noms[cle] = gs[0][1].get("sort")
        b = page(cle, noms[cle], MONTRE.get(cle, ""), gs, res.get(cle), sortie)
        bilans[cle] = b
        print(cle, len(gs), [(x["fichier"], x["refus"], len(x["moteur"])) for x in b])
    index(sortie, ordre, noms, bilans, res)
    json.dump(bilans, open(os.path.join(sortie, "_bilan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
