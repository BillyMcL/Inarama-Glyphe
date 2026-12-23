# -*- coding: utf-8 -*-
"""Le format des nouveaux glyphes (« glyphe-essai-2 ») et son parcours.

Un glyphe est un fichier JSON. Le format dit le SENS ; le moteur décide des places (aucune position, aucun angle,
aucune taille n'est écrit). Description complète, champ par champ, et écarts avec la proposition du 21 décembre :
`Claude outputs/00_en_cours/refonte_moteur/etape1_format.md`.

Résumé :

  glyphe      = {format, sort, jeu, forme, noyau, etages, source, ressenti, clauses, liens?, sous_glyphes?, indications?}
  noyau       = {verbe, a_trier?}                                   un des 24 verbes d'Arcane
  etage       = {critere, cercles, ancrage?}                        un cercle : la pile ; plusieurs : une orbite (RS-03)
                                                                    ancrage : l'Impact d'ancrage qui reste dans la pile (RE-07)
  cercle      = {id, valeur, mots?, unite?, mesure?, symboles?, angles?, satellites?, approches?, au_lancement?, tenue?}
              | {id, noyau, etages}                                 médaillon d'orbite à Noyau propre (RS-09)
              | {id, etages}                                        petite pile sans Noyau, en orbite (RS-09)
                approches : [{mots, exact, reste?}]                 un mot dit la chose à peu près, avec le mot exact attendu (RC-30, LX-08 ; outil_lexique.py)
                au_lancement, tenue : [mots]                        une Condition qui ne vaut qu'au lancement, ou tout le long du sort (RC-25)
  valeur      = {sorte: vide|plein, nature: degre|nombre}
              | {sorte: degre, forme}                               une forme première (RD-01)
              | {sorte: nombre, formes, operation: somme|produit, exception?: {forme, mot: ajout|fois}}
              | {sorte: bornes, plancher: valeur, plafond: valeur}  (RA-19)
              | {sorte: attente, ancienne?: valeur, mot?}           (RC-45 ; sans ancienne : RC-30, prix à chercher) ; mot : celui
                                                                    du cercle dont le barème donnera le degré (outil_bareme.py)
              | {sorte: barrieres, formes: [..] | "plein" | "vide"} la Cible seulement (RC-05)
              | {sorte: silhouette, forme: f | "plein"}             le cercle Forme (charte F-06), seule sorte admise
              | {sorte: au_lancement}                               valeur fixée au lancement (RF-09, G-49)
  symbole     = {element, maniere?} | {face}
  angle       = {mot, porte: cercle|forme}
  satellite   = {type: simple, id, critere, valeur, ...mêmes champs qu'un cercle}
              | {type: complexe, id, anneaux: [etage]}              sans Noyau (RC-03)
  lien        = {de, vers, mot, egaux?}
  sous_glyphe = {id, lien: {de, mot}, glyphe: {noyau, etages, liens?}}   (RS-12 à RS-14)
  indication  = {id, place}                                         dernier recours, toujours signalée
  clause      = {n, texte, devenir: écrite|non écrite|manque, cercles?, regle?, manque?, absents?, jeu?}   absents : les mots exacts qui manquent au lexique
"""
from dataclasses import dataclass, field

import tables as T

FORMAT = "glyphe-essai-2"


def liste(x):
    """x s'il est une liste, sinon une liste vide (le contrôle relève à part qu'il n'en était pas une)."""
    return x if isinstance(x, list) else []


def objet_json(x):
    return x if isinstance(x, dict) else {}


@dataclass
class Objet:
    """Un objet du dessin repéré par le parcours : cercle, satellite ou conteneur."""
    id: object
    genre: str            # cercle | satellite | complexe | medaillon | petite_pile | sous_glyphe
    critere: str          # critère normalisé (« durée »…) ; « » pour un conteneur sans critère
    chemin: str           # pour les messages
    place: str            # anneau | ancrage | orbite | satellite | anneau_complexe | dehors
    donnees: dict
    verbe: tuple          # (clé, négatif ?) du Noyau qui gouverne ce cercle ; None si inconnu
    porteur: object = None          # l'Objet qui porte ce satellite
    parents: list = field(default_factory=list)   # ids des conteneurs englobants
    etage: int = 0                  # repère de l'étage d'origine (même nombre = même étage)
    sous_glyphe: object = None      # id du sous-glyphe qui le contient ; None dans le glyphe principal


def nom_critere(c):
    return T.CRITERE_DE.get(T.norm(c)) if isinstance(c, str) else None


def est_complexe(s):
    return isinstance(s, dict) and isinstance(s.get("type"), str) and T.norm(s["type"]) == "COMPLEXE"


def est_medaillon(c):
    return isinstance(c, dict) and "noyau" in c and "etages" in c


def est_petite_pile(c):
    return isinstance(c, dict) and "etages" in c and "noyau" not in c


def est_etre_appele(c):
    """RE-22 (exception du 22 décembre) : la petite pile dont l'être est décrit à l'intérieur du cercle « appel » (ou
    « animation »). Elle est en orbite même quand elle est seule à son étage : ses anneaux ne sont pas ceux de la pile."""
    if not est_petite_pile(c):
        return False
    for e in liste(c.get("etages")):
        cs = [x for x in liste(e.get("cercles")) if isinstance(x, dict)] if isinstance(e, dict) else []
        if len(cs) == 1 and nom_critere(e.get("critere")) == "impact":
            mots = [T.norm(m) for m in liste(cs[0].get("mots")) if isinstance(m, str)]
            if mots and mots[0] in ("APPEL", "ANIMATION"):
                return True
    return False


def verbe_de(n):
    return T.verbe(n.get("verbe")) if isinstance(n, dict) and isinstance(n.get("verbe"), str) else None


def repere_sous_glyphe(sg, k):
    """Le repère d'un sous-glyphe : son id, ou « #sous-glyphe-N » s'il n'en a pas (le contrôle refuse à part l'id absent)."""
    return sg.get("id") if isinstance(sg.get("id"), str) else f"#sous-glyphe-{k + 1}"


def _libelle(d, defaut):
    i = d.get("id") if isinstance(d, dict) else None
    return f"« {i} »" if isinstance(i, str) and i else defaut


def parcourir(g):
    """Liste de tous les objets d'un glyphe, sous-glyphes compris, dans l'ordre d'écriture."""
    out = []
    g = objet_json(g)
    principal = verbe_de(g.get("noyau"))
    _etages(g.get("etages"), out, "glyphe", principal, [], None)
    for k, sg in enumerate(liste(g.get("sous_glyphes"))):
        if not isinstance(sg, dict):
            continue
        sid = repere_sous_glyphe(sg, k)
        chemin = f"sous-glyphe {_libelle(sg, k + 1)}"
        out.append(Objet(sg.get("id"), "sous_glyphe", "", chemin, "dehors", sg, principal, sous_glyphe=None))
        gl = objet_json(sg.get("glyphe"))
        _etages(gl.get("etages"), out, chemin, verbe_de(gl.get("noyau")), [sid], sid)
    return out


def _etages(etages, out, chemin, verbe, parents, sg, complexe=False, porteur=None):
    for k, e in enumerate(liste(etages)):
        if not isinstance(e, dict):
            continue
        crit = nom_critere(e.get("critere")) or str(e.get("critere"))
        ch = f"{chemin} › {'anneau' if complexe else 'étage'} {k + 1} ({crit})"
        cercles = [c for c in liste(e.get("cercles")) if isinstance(c, dict)]
        anc = e.get("ancrage")
        orbite = len(cercles) > 1 or isinstance(anc, dict) or (
            not complexe and len(cercles) == 1 and (est_etre_appele(cercles[0]) or est_medaillon(cercles[0])))      # RE-22 ; RS-09
        if isinstance(anc, dict):
            _cercle(anc, out, f"{ch} › ancrage {_libelle(anc, '')}".rstrip(), crit, "ancrage", verbe, parents, sg, None, id(e))
        for j, c in enumerate(cercles):
            place = "anneau_complexe" if complexe else ("orbite" if orbite else "anneau")
            _cercle(c, out, f"{ch} › cercle {_libelle(c, j + 1)}", crit, place, verbe, parents, sg, porteur, id(e))


def _cercle(c, out, chemin, crit, place, verbe, parents, sg, porteur=None, etage=0):
    if est_medaillon(c):
        out.append(Objet(c.get("id"), "medaillon", crit, chemin, place, c, verbe, porteur, list(parents), etage, sg))
        _etages(c.get("etages"), out, chemin, verbe_de(c.get("noyau")), parents + [c.get("id")], sg)
        return
    if est_petite_pile(c):
        out.append(Objet(c.get("id"), "petite_pile", crit, chemin, place, c, verbe, porteur, list(parents), etage, sg))
        _etages(c.get("etages"), out, chemin, verbe, parents + [c.get("id")], sg)
        return
    o = Objet(c.get("id"), "cercle", crit, chemin, place, c, verbe, porteur, list(parents), etage, sg)
    out.append(o)
    _satellites(c, o, out, chemin, verbe, parents, sg)


def _satellites(c, porteur, out, chemin, verbe, parents, sg):
    for k, s in enumerate(liste(c.get("satellites"))):
        if not isinstance(s, dict):
            continue
        ch = f"{chemin} › satellite {_libelle(s, k + 1)}"
        if est_complexe(s):
            o = Objet(s.get("id"), "complexe", "", ch, "satellite", s, verbe, porteur, list(parents), 0, sg)
            out.append(o)
            _etages(s.get("anneaux"), out, ch, verbe, parents + [s.get("id")], sg, complexe=True, porteur=o)
        else:
            crit = nom_critere(s.get("critere")) or str(s.get("critere"))
            o = Objet(s.get("id"), "satellite", crit, ch, "satellite", s, verbe, porteur, list(parents), 0, sg)
            out.append(o)
            _satellites(s, o, out, ch, verbe, parents, sg)


# ---------------------------------------------------------------- les valeurs
def _entier(x):
    return isinstance(x, int) and not isinstance(x, bool)


def formes_tracees(v):
    """Les formes que le moteur tracera pour une valeur (sans le plein ni le vide)."""
    if not isinstance(v, dict):
        return []
    s = v.get("sorte")
    if s == "degre":
        return [v.get("forme")]
    if s in ("nombre", "barrieres"):
        return list(liste(v.get("formes")))
    if s == "silhouette":
        return [] if v.get("forme") == "plein" else [v.get("forme")]
    if s == "bornes":
        return formes_tracees(v.get("plancher")) + formes_tracees(v.get("plafond"))
    if s == "attente":
        return formes_tracees(v.get("ancienne"))
    return []


def exception_valide(v):
    """L'exception d'un nombre si elle est bien formée ({forme: un entier présent dans les formes, mot: ajout|fois})."""
    exc = v.get("exception")
    if not isinstance(exc, dict):
        return None
    if not _entier(exc.get("forme")) or exc.get("forme") not in [f for f in liste(v.get("formes")) if _entier(f)]:
        return None
    if T.norm(exc.get("mot") or "") not in ("AJOUT", "FOIS"):
        return None
    return exc


def valeur_d_un_nombre(v):
    """Valeur entière d'un nombre écrit {formes, operation, exception?} ; None si incalculable."""
    formes = v.get("formes")
    if not isinstance(formes, list) or not formes or not all(_entier(f) for f in formes):
        return None
    if "exception" in v and exception_valide(v) is None:
        return None
    exc = exception_valide(v)
    reste = list(formes)
    if exc:
        reste.remove(exc["forme"])
    if v.get("operation") == "produit":
        p = 1
        for f in reste:
            p *= f
        return p + exc["forme"] if exc and T.norm(exc["mot"]) == "AJOUT" else p
    s = sum(reste)
    return s * exc["forme"] if exc and T.norm(exc["mot"]) == "FOIS" else s
