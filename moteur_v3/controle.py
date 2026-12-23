# -*- coding: utf-8 -*-
"""Contrôle d'un glyphe au format « glyphe-essai-2 », SANS le dessiner.

    python -B moteur_v3/controle.py donnees_v3/exemples/*.json [--json]

Il ne corrige rien et n'arrondit rien (RF-05) : il relève. Chaque constat cite la règle qui le fonde.
  REFUS          le glyphe est refusé (un seul suffit)
  AVERTISSEMENT  à regarder, le glyphe passe
  PROVISOIRE     un mot de l'annexe B (absent du lexique, ou choix provisoire), ou un degré en attente du barème, admis pour l'essai
  INDICATION     une indication de placement est écrite : le moteur la signalera à chaque emploi
Le contrôle ne plante jamais sur un glyphe mal formé : il le refuse.
"""
import itertools
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, asdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tables as T                                        # noqa: E402
import alde_v3                                            # noqa: E402
from glyphe import (FORMAT, parcourir, formes_tracees, valeur_d_un_nombre, exception_valide,   # noqa: E402
                    nom_critere, est_medaillon, est_petite_pile, est_etre_appele, est_complexe, liste, repere_sous_glyphe)

REFUS, AVERT, PROV, INDIC = "REFUS", "AVERTISSEMENT", "PROVISOIRE", "INDICATION"
# RF-04 bis (22 décembre, 20 h 11) : les nombres dont l'utilisateur a fixé le tracé (6 et 8 : RF-03, refusés plus bas)
TRACES_FIXES = {10: ([5, 5], "somme"), 11: ([7, 4], "somme"), 12: ([7, 5], "somme"), 16: ([4, 4], "produit"), 17: ([9, 5, 3], "somme")}


def sommes_sans_neuf(total, n):
    """Les additions de n formes premières sans 9 qui valent total (jamais plus de deux fois la même forme, RF-04 ter)."""
    return [a for a in itertools.combinations_with_replacement((7, 5, 4, 3, 2, 1), n) if sum(a) == total and max(a.count(f) for f in a) <= 2]


DEVENIRS = ("écrite", "non écrite", "manque")


@dataclass
class Constat:
    niveau: str
    regle: str
    chemin: str
    message: str

    def __str__(self):
        return f"{self.niveau:<13} [{self.regle}] {self.chemin} : {self.message}"


def _entier(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _virgule(x):
    return isinstance(x, float) or (isinstance(x, str) and re.search(r"\d[.,]\d", x) is not None)


# Les champs permis de chaque objet. Un champ qui commence par « _ » est un commentaire, ignoré.
# « approches » : un mot du lexique dit la chose à peu près, avec le mot exact attendu (RC-30, charte LX-08)
# « au_lancement », « tenue » : les mots d'une Condition qui ne valent qu'au lancement, ou tout le long du sort (RC-25)
_CERCLE = {"id", "valeur", "mots", "unite", "mesure", "symboles", "angles", "satellites", "approches", "au_lancement", "tenue"}
CHAMPS = {
    "glyphe": {"format", "sort", "jeu", "forme", "noyau", "etages", "source", "ressenti", "clauses", "liens", "sous_glyphes", "indications"},
    "noyau": {"verbe", "a_trier"},
    "etage": {"critere", "cercles", "ancrage"},
    "cercle": _CERCLE,
    "medaillon": {"id", "noyau", "etages"},
    "petite_pile": {"id", "etages"},
    "satellite": _CERCLE | {"type", "critere", "noyau"},   # « noyau » est refusé à part (RC-03)
    "complexe": {"type", "id", "anneaux", "noyau"},       # « noyau » est refusé à part (RC-03)
    "symbole": {"element", "maniere", "face"},
    "angle": {"mot", "porte"},
    "lien": {"de", "vers", "mot", "egaux"},
    "sous_glyphe": {"id", "lien", "glyphe"},
    "glyphe_du_sous_glyphe": {"noyau", "etages", "liens"},
    "lien_du_sous_glyphe": {"de", "mot"},
    "indication": {"id", "place"},
    "clause": {"n", "texte", "devenir", "cercles", "regle", "manque", "absents", "jeu"},
}
CHAMPS_DE_VALEUR = {
    "vide": {"nature"}, "plein": {"nature"}, "degre": {"forme"}, "nombre": {"formes", "operation", "exception"},
    "bornes": {"plancher", "plafond"}, "attente": {"ancienne", "mot"}, "barrieres": {"formes"}, "silhouette": {"forme"},
    "au_lancement": set(),
}


class Controle:
    def __init__(self, g):
        self.g = g
        self.out = []

    def add(self, niveau, regle, chemin, message):
        self.out.append(Constat(niveau, regle, chemin, message))

    def obj(self, i):
        """L'objet désigné par un id du fichier (None si l'id n'est pas une chaîne connue)."""
        return self.par_id.get(i) if isinstance(i, str) else None

    def champs(self, d, genre, chemin):
        """Refuse un champ que le format ne connaît pas (une faute de frappe passerait sinon sans contrôle)."""
        if not isinstance(d, dict):
            return
        if genre == "valeur":
            s = d.get("sorte")
            permis = (CHAMPS_DE_VALEUR.get(s, set()) if isinstance(s, str) else set()) | {"sorte"}
        else:
            permis = CHAMPS[genre]
        for k in d:
            if not str(k).startswith("_") and k not in permis:
                self.add(REFUS, "format", chemin, f"champ inconnu « {k} » ({'valeur ' + str(d.get('sorte')) if genre == 'valeur' else genre})")

    def doit_etre_liste(self, d, champ, regle, chemin, objets=True, nom=""):
        """Refuse un champ qui n'est pas une liste, et chaque élément qui n'est pas un objet."""
        if champ not in d:
            return []
        x = d[champ]
        if not isinstance(x, list):
            self.add(REFUS, regle, chemin, f"« {champ} » doit être une liste")
            return []
        if objets:
            for k, e in enumerate(x):
                if not isinstance(e, dict):
                    self.add(REFUS, regle, chemin, f"« {champ} » : l'élément {k + 1} ({e!r:.30}) n'est pas un objet : {nom or 'il'} s'écrit {{…}}")
        return x

    # ------------------------------------------------------------ point d'entrée
    def run(self):
        g = self.g
        if not isinstance(g, dict):
            self.add(REFUS, "format 2.1", "glyphe", "le fichier n'est pas un objet JSON")
            return self.out
        self.racine()
        self.objets = parcourir(g)
        self.par_id = {}
        self.ids()
        self.tous_les_champs()
        # les étages de chaque niveau : le glyphe, chaque sous-glyphe, chaque médaillon, chaque petite pile, chaque satellite complexe
        self.niveaux_d_etages(g.get("etages"), "glyphe")
        for k, sg in enumerate(self.doit_etre_liste(g, "sous_glyphes", "format 2.9", "glyphe", nom="un sous-glyphe")):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                self.niveaux_d_etages(sg["glyphe"].get("etages"), f"sous-glyphe {sg.get('id')!r}")
        for o in self.objets:
            if o.genre in ("medaillon", "petite_pile"):
                self.niveaux_d_etages(o.donnees.get("etages"), o.chemin)
            elif o.genre == "complexe":
                self.niveaux_d_etages(o.donnees.get("anneaux"), o.chemin, complexe=True)
        for o in self.objets:
            self.objet(o)
        self.liens(g, None, "glyphe")
        for k, sg in enumerate(liste(g.get("sous_glyphes"))):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                self.liens(sg["glyphe"], repere_sous_glyphe(sg, k), f"sous-glyphe {sg.get('id')!r}")
        self.indications()
        self.clauses()
        return self.out

    # ------------------------------------------------------------ la racine (format 2.1)
    def racine(self):
        g = self.g
        if g.get("format") != FORMAT:
            self.add(REFUS, "format 2.1", "glyphe", f"format « {g.get('format')} » : attendu « {FORMAT} »")
        for champ in ("sort", "jeu", "forme", "source", "ressenti"):
            if not isinstance(g.get(champ), str) or not g.get(champ).strip():
                self.add(REFUS, "format 2.1", "glyphe", f"champ obligatoire « {champ} » absent, vide ou qui n'est pas un texte")
        self.noyau(g.get("noyau"), "glyphe › noyau", regle="RC-01")
        for champ, regle in (("etages", "format 2.1"), ("clauses", "format 2.11")):
            if champ not in g:
                self.add(REFUS, regle, "glyphe", f"champ obligatoire « {champ} » absent")
            elif not isinstance(g[champ], list):
                self.add(REFUS, regle, "glyphe", f"« {champ} » doit être une liste")
            elif not g[champ]:
                self.add(REFUS, regle, "glyphe", f"« {champ} » est vide")
        for champ in ("liens", "indications"):
            self.doit_etre_liste(g, champ, "format 2.1", "glyphe")

    def noyau(self, n, chemin, regle):
        if n is None or (isinstance(n, dict) and not str(n.get("verbe") or "").strip()):
            self.add(REFUS, regle, chemin, "pas de Noyau (ou un verbe vide)")
            return None
        if not isinstance(n, dict) or not isinstance(n.get("verbe"), str):
            self.add(REFUS, regle, chemin, "le Noyau s'écrit {\"verbe\": …}")
            return None
        v = T.verbe(n["verbe"])
        if v is None:
            self.add(REFUS, "charte NY-02", chemin, f"« {n['verbe']} » n'est pas l'un des 24 verbes d'Arcane")
        if "a_trier" in n and not isinstance(n["a_trier"], bool):
            self.add(REFUS, "RC-04", chemin, "« a_trier » vaut true ou false")
        return v

    # ------------------------------------------------------------ les identifiants (format 2.3, Q24)
    def ids(self):
        vus = Counter()
        for o in self.objets:
            if "id" not in o.donnees or o.id in (None, ""):
                self.add(REFUS, "format 2.3 (Q24)", o.chemin, "pas d'« id » : tout objet dessiné en porte un, unique")
                continue
            if not isinstance(o.id, str):
                self.add(REFUS, "format 2.3 (Q24)", o.chemin, f"l'id {o.id!r} n'est pas un texte")
                continue
            vus[o.id] += 1
            self.par_id.setdefault(o.id, o)
        for i, n in vus.items():
            if n > 1:
                self.add(REFUS, "format 2.3 (Q24)", "glyphe", f"l'id « {i} » est employé {n} fois")

    # ------------------------------------------------------------ tous les champs, à toutes les profondeurs
    def tous_les_champs(self):
        g = self.g
        self.champs(g, "glyphe", "glyphe")
        self.champs(g.get("noyau"), "noyau", "glyphe › noyau")
        for o in self.objets:
            d = o.donnees
            self.champs(d, o.genre, o.chemin)
            if o.genre == "medaillon":
                self.champs(d.get("noyau"), "noyau", o.chemin + " › noyau")
            if o.genre == "sous_glyphe":
                gl = d.get("glyphe")
                self.champs(gl, "glyphe_du_sous_glyphe", o.chemin)
                if isinstance(gl, dict):
                    self.champs(gl.get("noyau"), "noyau", o.chemin + " › noyau")
                self.champs(d.get("lien"), "lien_du_sous_glyphe", o.chemin + " › lien")
            for s in liste(d.get("symboles")):
                self.champs(s, "symbole", o.chemin)
            for a in liste(d.get("angles")):
                self.champs(a, "angle", o.chemin)
        for e in self._tous_les_etages():
            self.champs(e, "etage", "étage")
        for l in liste(g.get("liens")):
            self.champs(l, "lien", "glyphe › lien")
        for sg in liste(g.get("sous_glyphes")):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                for l in liste(sg["glyphe"].get("liens")):
                    self.champs(l, "lien", f"sous-glyphe {sg.get('id')!r} › lien")
        for ind in liste(g.get("indications")):
            self.champs(ind, "indication", "glyphe › indication")
        for c in liste(g.get("clauses")):
            self.champs(c, "clause", f"clause {c.get('n') if isinstance(c, dict) else '?'}")

    def _tous_les_etages(self):
        pile = [self.g.get("etages")]
        for sg in liste(self.g.get("sous_glyphes")):
            if isinstance(sg, dict) and isinstance(sg.get("glyphe"), dict):
                pile.append(sg["glyphe"].get("etages"))
        for o in self.objets:
            if o.genre in ("medaillon", "petite_pile"):
                pile.append(o.donnees.get("etages"))
            if o.genre == "complexe":
                pile.append(o.donnees.get("anneaux"))
        for l in pile:
            for e in liste(l):
                if isinstance(e, dict):
                    yield e

    # ------------------------------------------------------------ les étages d'un niveau
    def niveaux_d_etages(self, etages, chemin, complexe=False):
        nom = "anneau" if complexe else "étage"
        if not isinstance(etages, list):
            return                      # déjà refusé par la racine, l'objet porteur ou le satellite complexe
        compo = 0
        for k, e in enumerate(etages):
            ch = f"{chemin} › {nom} {k + 1}"
            if not isinstance(e, dict):
                self.add(REFUS, "format 2.2", ch, f"un {nom} s'écrit {{\"critere\": …, \"cercles\": […]}}")
                continue
            crit = nom_critere(e.get("critere"))
            if crit is None:
                self.add(REFUS, "format 2.2", ch, f"critère inconnu : « {e.get('critere')} »")
            if "cercles" not in e:
                self.add(REFUS, "format 2.2", ch, "« cercles » absent")
            elif not isinstance(e["cercles"], list):
                self.add(REFUS, "format 2.2", ch, "« cercles » doit être une liste")
            elif not e["cercles"]:
                self.add(REFUS, "format 2.2", ch, "« cercles » est vide")
            else:
                for j, c in enumerate(e["cercles"]):
                    if not isinstance(c, dict):
                        self.add(REFUS, "format 2.2", ch, f"le cercle {j + 1} ({c!r:.30}) n'est pas un objet : un cercle s'écrit {{…}}")
            if "ancrage" in e:
                if crit != "impact":
                    self.add(REFUS, "RE-07", ch, "seul un étage d'Impact a un ancrage (« un Impact d'ancrage dans la pile »)")
                if not isinstance(e["ancrage"], dict) or est_medaillon(e["ancrage"]) or est_petite_pile(e["ancrage"]):
                    self.add(REFUS, "RE-07", ch, "l'ancrage est un cercle simple")
            # RE-22 (22 décembre, 20 h 11) : un être appelé reste en orbite, même seul à son étage : rien à signaler
            if not complexe and "ancrage" not in e and len(liste(e.get("cercles"))) == 1 and est_medaillon(e["cercles"][0]):
                self.add(PROV, "RS-09, RS-03", ch, "le médaillon est seul à son étage : il reste en orbite (RS-09 : un effet sous un autre verbe est "
                                                   "un médaillon d'orbite) ; son étage garde sa place dans la suite (« puis », RS-01)")
            if complexe and (len(liste(e.get("cercles"))) > 1 or "ancrage" in e):
                self.add(REFUS, "format, réponse 2", ch, "pas d'orbite dans un satellite complexe : un cercle par anneau")
            if crit == "composante" and not complexe:
                compo += 1
        if compo > 1:
            self.add(REFUS, "RC-29, RG-09 bis", chemin,
                     f"{compo} étages Composante : les Composantes qui viennent ensemble forment une orbite, jamais deux anneaux de la pile")

    # ------------------------------------------------------------ un objet du dessin
    def objet(self, o):
        d = o.donnees
        if o.genre in ("medaillon", "petite_pile"):
            if o.genre == "medaillon":
                v = self.noyau(d.get("noyau"), o.chemin + " › noyau", regle="RS-09")
                if v is not None and o.verbe is not None and v == o.verbe:
                    self.add(REFUS, "RS-09", o.chemin, "même verbe que le Noyau qui le porte : c'est une petite pile sans Noyau")
            quoi = "un médaillon" if o.genre == "medaillon" else "une petite pile sans Noyau"
            if o.place != "orbite":
                self.add(REFUS, "RS-09", o.chemin, f"{quoi} est un cercle d'orbite")
            if not isinstance(d.get("etages"), list) or not d.get("etages"):
                self.add(REFUS, "RS-09", o.chemin, f"{quoi} porte une liste d'étages, non vide")
            return
        if o.genre == "sous_glyphe":
            self.sous_glyphe(o)
            return
        if o.genre == "complexe":
            if d.get("type") != "complexe":
                self.add(REFUS, "format 2.7", o.chemin, f"type « {d.get('type')} » : s'écrit « complexe »")
            if "noyau" in d:
                self.add(REFUS, "RC-03", o.chemin, "un satellite complexe n'a jamais de Noyau")
            if not isinstance(d.get("anneaux"), list) or not d.get("anneaux"):
                self.add(REFUS, "RS-07", o.chemin, "un satellite complexe porte une liste d'anneaux, non vide")
            for e in liste(d.get("anneaux")):
                for c in liste(e.get("cercles")) if isinstance(e, dict) else []:
                    if isinstance(c, dict) and "noyau" in c:
                        self.add(REFUS, "RC-03", o.chemin, f"l'anneau « {c.get('id')} » porte un Noyau : un satellite complexe n'en a jamais")
                    elif isinstance(c, dict) and "etages" in c:
                        self.add(REFUS, "RS-07", o.chemin, f"l'anneau « {c.get('id')} » est une pile : un anneau est un cercle")
            return
        # cercle ou satellite simple
        if o.genre == "satellite":
            if d.get("type") not in (None, "simple"):
                self.add(REFUS, "format 2.7", o.chemin, f"type de satellite inconnu : « {d.get('type')} »")
            if "noyau" in d:
                self.add(REFUS, "RC-03", o.chemin, "un satellite n'a jamais de Noyau")
            if nom_critere(d.get("critere")) is None:
                self.add(REFUS, "format 2.7", o.chemin, f"critère du satellite inconnu : « {d.get('critere')} »")
        self.doit_etre_liste(d, "satellites", "format 2.7", o.chemin, nom="un satellite")
        self.valeur(o)
        self.mots(o)
        self.symboles(o)
        self.angles(o)

    # ------------------------------------------------------------ les valeurs (format 2.4)
    def valeur(self, o):
        d, crit, ch = o.donnees, o.critere, o.chemin
        if "valeur" not in d:
            regle = "RS-06" if o.genre == "satellite" else "format 2.4, RT-01"
            self.add(REFUS, regle, ch, "pas de « valeur » (un plein s'écrit {\"sorte\": \"plein\", …})")
            return
        v = d["valeur"]
        sorte = v.get("sorte") if isinstance(v, dict) else None
        dans_la_pile = o.genre == "cercle" and o.place in ("anneau", "orbite", "ancrage")
        if crit == "cible" and sorte != "barrieres":
            self.add(REFUS, "RC-05", ch, "la valeur d'une Cible est de la sorte « barrieres »")
        if crit == "forme" and dans_la_pile and sorte != "silhouette":
            self.add(REFUS, "charte F-06", ch, "la valeur du cercle Forme est la silhouette de sa primitive : sorte « silhouette »")
        if crit == "interaction" and not (sorte in ("degre", "attente", "au_lancement")
                                          or (sorte in ("vide", "plein") and isinstance(v, dict) and v.get("nature") == "degre")):
            self.add(REFUS, "RC-42", ch, "l'Interaction est un degré")
        if crit == "condition" and dans_la_pile and (sorte == "degre" or (
                sorte in ("vide", "plein") and isinstance(v, dict) and v.get("nature") == "degre")):
            self.add(REFUS, "RC-25", ch, "la valeur de la Condition compte les conditions : c'est un nombre")
        if crit == "ampleur" and sorte in ("nombre", "degre", "bornes") and not d.get("mesure"):
            self.add(REFUS, "RC-13", ch, "l'Ampleur porte le mot de sa mesure (« diamètre », « côté », « longueur », « distance », « hauteur »)")
        if crit == "ampleur" and dans_la_pile and isinstance(d.get("mesure"), str) and T.norm(d["mesure"]) == T.norm("hauteur"):
            self.add(AVERT, "RC-12", ch, "« hauteur » en Ampleur : celle d'une zone s'écrit par un rapport, dans le cercle Forme ; en Ampleur, seulement pour un sort sans Forme")
        if "mesure" in d and crit != "ampleur":
            self.add(REFUS, "format 2.3, RC-13", ch, "« mesure » ne se pose que sur l'Ampleur")
        if sorte == "attente" and "mot" in v:      # à quel mot le barème rattachera ce degré (23 décembre) ; outil_bareme.py s'en sert
            permis = {"INTERACTION"} if crit == "interaction" else {T.norm(m) for m in (d.get("mots") or []) if isinstance(m, str)}
            if not isinstance(v["mot"], str) or T.norm(v["mot"]) not in permis:
                self.add(REFUS, "RC-45", ch, f"valeur en attente : « mot » ({v['mot']}) doit être un mot de ce cercle, celui dont le barème donnera le degré")
        self.une_valeur(v, crit, ch)

    def une_valeur(self, v, crit, ch, dans="valeur"):
        if not isinstance(v, dict):
            self.add(REFUS, "format 2.4", ch, f"{dans} : une valeur s'écrit {{\"sorte\": …}}")
            return
        self.champs(v, "valeur", f"{ch} › {dans}")
        s = v.get("sorte")
        if s == "barrieres" and crit != "cible":
            self.add(REFUS, "RC-05", ch, f"{dans} : la sorte « barrieres » est réservée à la Cible")
        if s == "silhouette" and crit != "forme":
            self.add(REFUS, "charte F-06", ch, f"{dans} : la sorte « silhouette » est réservée à la Forme")
        if s in ("vide", "plein"):
            if v.get("nature") not in ("degre", "nombre"):
                self.add(REFUS, "RF-12 (Q16)", ch, f"{dans} {s} : « nature » vaut « degre » ou « nombre »")
        elif s == "degre":
            self.degre(v.get("forme"), ch, dans)
        elif s == "nombre":
            self.nombre(v, ch, dans)
        elif s == "bornes":
            pl, pf = v.get("plancher"), v.get("plafond")
            for nom_b, b in (("plancher", pl), ("plafond", pf)):
                if isinstance(b, dict) and b.get("sorte") not in ("degre", "nombre", "plein"):
                    self.champs(b, "valeur", f"{ch} › {dans} › {nom_b}")
            if isinstance(pl, dict) and pl.get("sorte") == "vide":
                self.add(REFUS, "RA-20", ch, f"{dans} : pas de plancher à écrire quand il vaut zéro (le plafond seul, en angle « plafond »)")
            elif not isinstance(pl, dict) or pl.get("sorte") not in ("degre", "nombre"):
                self.add(REFUS, "RA-19 (Q18)", ch, f"{dans} : le « plancher » est une valeur de sorte degre ou nombre")
            else:
                self.une_valeur(pl, crit, ch, f"{dans} › plancher")
            if not isinstance(pf, dict) or pf.get("sorte") not in ("degre", "nombre", "plein"):
                self.add(REFUS, "RA-19 (Q18)", ch, f"{dans} : le « plafond » est une valeur de sorte degre, nombre ou plein")
            else:
                self.une_valeur(pf, crit, ch, f"{dans} › plafond")
            bas, haut = self._grandeur(pl), self._grandeur(pf)
            if bas is not None and haut is not None and bas >= haut:
                self.add(REFUS, "RA-19", ch, f"{dans} : le plancher ({bas}) doit être sous le plafond ({haut})")
        elif s == "attente":
            a = v.get("ancienne")
            if "ancienne" not in v and crit == "composante":
                self.add(AVERT, "RC-30, RC-45", ch, f"{dans} : valeur en attente, sans valeur d'aujourd'hui : le moteur ne trace aucune forme (une clause « manque » doit le dire)")
            elif "ancienne" not in v:       # un degré que seul le barème fixera (« éveil ») : admis, la clause reste écrite (22 décembre, 20 h 11)
                self.add(PROV, "RC-45", ch, f"{dans} : degré en attente du barème, sans valeur d'aujourd'hui : le moteur ne trace aucune forme")
            elif not isinstance(a, dict) or a.get("sorte") in (None, "attente", "au_lancement"):
                self.add(REFUS, "RC-45 (Q15)", ch, f"{dans} : « ancienne » est une valeur complète (sorte et formes)")
            else:
                self.une_valeur(a, crit, ch, f"{dans} › ancienne")
        elif s == "barrieres":
            f = v.get("formes")
            if f in ("plein", "vide"):
                pass
            elif isinstance(f, list) and f:
                self.nombre({"formes": f, "operation": "somme"}, ch, f"{dans} (Cible)")
            else:
                self.add(REFUS, "RC-05 (C14)", ch, f"{dans} : « formes » vaut une liste de formes, « plein » ou « vide »")
        elif s == "silhouette":
            f = v.get("forme")
            if _virgule(f):
                self.add(REFUS, "RF-11", ch, f"{dans} : silhouette {f} : jamais de virgule")
            elif f != "plein" and not (_entier(f) and f in T.FORMES_PREMIERES):
                self.add(REFUS, "charte F-06", ch, f"{dans} : silhouette « {f} » : une forme première ou « plein »")
        elif s == "au_lancement":
            self.add(AVERT, "RF-09 (C9)", ch, f"{dans} : valeur fixée au lancement : aucun signe n'est encore choisi, le moteur ne la dessinera pas")
        else:
            self.add(REFUS, "format 2.4", ch, f"{dans} : sorte inconnue « {s} »")

    def _grandeur(self, b):
        if not isinstance(b, dict):
            return None
        if b.get("sorte") == "degre":
            return b.get("forme") if _entier(b.get("forme")) else None
        if b.get("sorte") == "nombre":
            return valeur_d_un_nombre(b)
        return None

    def degre(self, f, ch, dans):
        if _virgule(f):
            self.add(REFUS, "RF-11", ch, f"{dans} : degré {f} : jamais de virgule")
        elif _entier(f) and f in (6, 8):
            self.add(REFUS, "RD-01", ch, f"{dans} : degré {f} : un degré est une forme première, il n'y a ni degré 6 ni degré 8")
        elif not _entier(f) or f not in T.FORMES_PREMIERES:
            self.add(REFUS, "RD-01", ch, f"{dans} : degré {f!r} : un degré est une des formes premières 1, 2, 3, 4, 5, 7, 9 (le vide et le plein ont leur sorte)")

    def nombre(self, v, ch, dans):
        formes = v.get("formes")
        if not isinstance(formes, list) or not formes:
            self.add(REFUS, "format 2.4", ch, f"{dans} : « formes » est une liste non vide")
            return
        bonnes = True
        for f in formes:
            if _virgule(f):
                self.add(REFUS, "RF-11", ch, f"{dans} : forme {f} : jamais de virgule")
                bonnes = False
            elif _entier(f) and f in (6, 8):
                self.add(REFUS, "RF-01, RF-03", ch, f"{dans} : {f} n'est pas une forme première ; {f} se trace {'3 + 3' if f == 6 else '4 + 4'}")
                bonnes = False
            elif not _entier(f) or f not in T.FORMES_PREMIERES:
                self.add(REFUS, "RF-01", ch, f"{dans} : {f!r} n'est pas une forme première (1, 2, 3, 4, 5, 7, 9)")
                bonnes = False
        op = v.get("operation")
        if op not in ("somme", "produit"):
            self.add(REFUS, "RF-02, format 2.4", ch, f"{dans} : « operation » vaut « somme » ou « produit »")
            return
        if len(formes) > 5:
            self.add(REFUS, "charte NB-06 (RF-04 ter)", ch, f"{dans} : {len(formes)} formes : jamais plus de cinq formes dans un nombre")
        for f, n in Counter(x for x in formes if _entier(x)).items():
            if n > 2:
                self.add(REFUS, "charte NB-06 (RF-04 ter)", ch, f"{dans} : la forme {f} est tracée {n} fois : jamais plus de deux fois la même forme")
        if op == "produit" and len(formes) == 1:
            self.add(REFUS, "format 2.4", ch, f"{dans} : un produit d'une seule forme : « un nombre d'une seule forme s'écrit operation: somme »")
        exc = v.get("exception")
        if "exception" in v:
            if not isinstance(exc, dict):
                self.add(REFUS, "RA-17 (Q17)", ch, f"{dans} : l'exception s'écrit {{\"forme\": une des formes du nombre, \"mot\": \"ajout\" | \"fois\"}}")
                bonnes = False
            else:
                if set(k for k in exc if not str(k).startswith("_")) - {"forme", "mot"}:
                    self.add(REFUS, "format", ch, f"{dans} : l'exception n'a que « forme » et « mot »")
                mot = T.norm(exc.get("mot")) if isinstance(exc.get("mot"), str) else None
                if _virgule(exc.get("forme")):
                    self.add(REFUS, "RF-11", ch, f"{dans} : forme de l'exception {exc.get('forme')} : jamais de virgule")
                    bonnes = False
                elif exception_valide(v) is None:
                    self.add(REFUS, "RA-17 (Q17)", ch, f"{dans} : l'exception s'écrit {{\"forme\": une des formes du nombre, \"mot\": \"ajout\" | \"fois\"}}")
                    bonnes = False
                elif len(formes) < 2:
                    self.add(REFUS, "RA-17", ch, f"{dans} : une exception ne se pose que dans un nombre de plusieurs formes")
                    bonnes = False
                elif mot == "AJOUT" and op != "produit":
                    self.add(REFUS, "RA-17, RF-10", ch, f"{dans} : « ajout » marque une forme exclue d'un PRODUIT (7 × 3 + 2)")
                    bonnes = False
                elif mot == "FOIS" and op != "somme":
                    self.add(REFUS, "RA-17", ch, f"{dans} : « fois » sur une seule forme marque une SOMME multipliée ((7 + 3) × 2)")
                    bonnes = False
        if not bonnes:
            return
        exc = exception_valide(v)
        total = valeur_d_un_nombre(v)
        if total == 6 and not (sorted(formes) == [3, 3] and op == "somme" and exc is None):
            self.add(REFUS, "RF-03", ch, f"{dans} : 6 se trace 3 + 3, toujours (trouvé : {self._ecrit(formes, op, exc)})")
        if total == 8 and not (sorted(formes) == [4, 4] and op == "somme" and exc is None):
            self.add(REFUS, "RF-03", ch, f"{dans} : 8 se trace 4 + 4, toujours (trouvé : {self._ecrit(formes, op, exc)})")
        if total in T.FORMES_PREMIERES and len(formes) > 1:
            self.add(AVERT, "RF-04 bis", ch, f"{dans} : {self._ecrit(formes, op, exc)} vaut {total}, qu'une seule forme écrit (« le moins de formes possible »)")
        # RF-04 bis (réponses du 22 décembre, 20 h 11) : cinq nombres ont leur tracé fixé ; pour les autres, « quand une addition sans 9
        # existe avec le même nombre de formes, on la prend » : le contrôle le signale, l'auteur choisit
        for t_, (voulu, op_) in TRACES_FIXES.items():
            if total == t_ and not (sorted(formes, reverse=True) == voulu and op == op_ and exc is None):
                ecrit = (" + " if op_ == "somme" else " × ").join(map(str, voulu))
                self.add(AVERT, "RF-04 bis", ch, f"{dans} : {t_} s'écrit {ecrit} (trouvé : {self._ecrit(formes, op, exc)})")
        if op == "somme" and 9 in formes and exc is None and total not in TRACES_FIXES:
            autres = sommes_sans_neuf(total, len(formes))
            if autres:
                self.add(AVERT, "RF-04 bis", ch, f"{dans} : {self._ecrit(formes, op, exc)} : une addition sans 9 existe avec le même nombre de formes "
                                                 f"({' ; '.join(' + '.join(map(str, a)) for a in autres)})")
        if op == "produit" and 1 in formes and (exc is None or exc["forme"] != 1):
            self.add(AVERT, "RF-04 bis", ch, f"{dans} : un trait (1) dans un produit ne multiplie rien")

    @staticmethod
    def _ecrit(formes, op, exc=None):
        reste = list(formes)
        if exc:
            reste.remove(exc["forme"])
        corps = (" × " if op == "produit" else " + ").join(str(f) for f in reste)
        if not exc:
            return corps
        return f"{corps} + {exc['forme']}" if op == "produit" else f"({corps}) × {exc['forme']}"

    # ------------------------------------------------------------ les mots (lexique fermé)
    def un_mot(self, mot, ch, ou):
        if not isinstance(mot, str) or not mot.strip():
            self.add(REFUS, "format 2.3", ch, f"{ou} : mot vide ou qui n'est pas un texte ({mot!r})")
            return None
        if " " in mot.strip():
            self.add(REFUS, "charte G-27", ch, f"{ou} : « {mot} » : un mot par entrée (le lexique écrit « tantque », « mortvivant »)")
            return None
        n = T.norm(mot)
        if n in T.PROVISOIRES_ABSENTS:
            self.add(PROV, "annexe B", ch, f"{ou} : « {mot} » est absent du lexique, admis pour l'essai (refonte du lexique)")
        elif n not in T.LEXIQUE:
            self.add(REFUS, "charte G-27, RP-04", ch, f"{ou} : « {mot} » n'est pas l'un des 1 001 mots du lexique")
        else:
            if "-" in mot or "'" in mot:
                self.add(AVERT, "charte G-27", ch, f"{ou} : « {mot} » est écrit autrement qu'au lexique (« {n.lower()} »)")
            if n in T.PROVISOIRES_A_CHOISIR:
                self.add(PROV, "annexe B", ch, f"{ou} : {T.PROVISOIRES_A_CHOISIR[n]}")
        if n in alde_v3.HOMOGRAPHES:
            autres = ", ".join(f"« {x.lower()} »" for x in alde_v3.HOMOGRAPHES[n])
            self.add(AVERT, "RG-16 bis", ch, f"{ou} : « {mot} » a le même dessin en Alde que {autres} (transcription provisoire)")
        return n

    def mots(self, o):
        d, ch = o.donnees, o.chemin
        mots = d.get("mots", [])
        if not isinstance(mots, list):
            self.add(REFUS, "format 2.3", ch, "« mots » doit être une liste")
            mots = []
        ns = [self.un_mot(m, ch, "mots") for m in mots]
        if all(x in ns for x in T.ANCRAGE_SENS):
            self.add(PROV, "annexe B", ch, "« sens · psyché » : le mot de l'ancrage d'un sens, à choisir")
        self.marques(o, ns)
        if "unite" in d:
            self.un_mot(d["unite"], ch, "unité")
        if "mesure" in d:
            n = self.un_mot(d["mesure"], ch, "mesure")
            if n is not None and n not in T.MESURES:
                self.add(AVERT, "RC-13", ch, f"mesure « {d['mesure']} » hors de la liste du format (diamètre, côté, longueur, distance, hauteur) : RC-13 admet « une autre mesure si besoin »")

    def marques(self, o, ns):
        """Les marques que lisent les programmes : mots approchés (RC-30, LX-08), portée d'une Condition (RC-25)."""
        d, ch = o.donnees, o.chemin
        for a in self.doit_etre_liste(d, "approches", "RC-30, charte LX-08", ch, nom="un mot approché"):
            if not isinstance(a, dict):
                continue
            exact, mots = a.get("exact"), a.get("mots")
            if set(a) - {"reste"} != {"mots", "exact"} or not isinstance(mots, list) or not mots or not isinstance(exact, str) or not exact.strip():
                self.add(REFUS, "RC-30, charte LX-08", ch, "un mot approché s'écrit {\"mots\": [les mots du cercle], \"exact\": \"le mot attendu\"}, avec \"reste\": true si le mot écrit reste vrai à côté du mot exact")
                continue
            for m in mots:
                if T.norm(m) not in ns:
                    self.add(REFUS, "RC-30, charte LX-08", ch, f"mot approché « {m} » : il n'est pas dans les mots du cercle")
            if T.norm(exact) in T.LEXIQUE:
                self.add(REFUS, "RC-30, charte LX-08", ch, f"mot approché : le mot exact « {exact} » est au lexique, il faut l'écrire")
        for champ in ("au_lancement", "tenue"):
            if champ not in d:
                continue
            if o.critere != "condition":
                self.add(REFUS, "RC-25", ch, f"« {champ} » ne se dit que d'une Condition")
            for m in self.doit_etre_liste(d, champ, "RC-25", ch, objets=False):
                if not isinstance(m, str) or T.norm(m) not in ns:
                    self.add(REFUS, "RC-25", ch, f"« {champ} » cite « {m} », qui n'est pas dans les mots du cercle")

    # ------------------------------------------------------------ les symboles (RX-01 à RX-06, charte SY-23)
    def symboles(self, o):
        d, ch, crit = o.donnees, o.chemin, o.critere
        if "symboles" in d and not isinstance(d["symboles"], list):
            self.add(REFUS, "format 2.5", ch, "« symboles » doit être une liste")
            return
        primaires, energies = 0, 0
        for s in liste(d.get("symboles")):
            if not isinstance(s, dict) or (("element" in s) == ("face" in s)):
                self.add(REFUS, "format 2.5", ch, "un symbole s'écrit {\"element\": …, \"maniere\"?: …} ou {\"face\": …}")
                continue
            if "element" in s:
                p = T.symboles_primaires(s["element"]) if isinstance(s["element"], str) else None
                if p is None:
                    self.add(REFUS, "RX-02, charte SY-07", ch, f"élément « {s['element']} » : ni un des quatre éléments ni une des 35 combinaisons")
                if crit != "impact":
                    self.add(REFUS, "RX-04", ch, f"symbole d'élément « {s['element']} » hors d'un Impact : le mot reste")
                primaires += len(p or [])
                energies += 1
                if "maniere" in s:
                    self.un_mot(s["maniere"], ch, "manière du symbole")
            else:
                if "maniere" in s:
                    self.add(REFUS, "format 2.5", ch, "une face n'a pas de manière")
                if not isinstance(s["face"], str) or T.norm(s["face"]) not in T.FACES:
                    self.add(REFUS, "RX-05, RX-06", ch, f"face « {s['face']} » : lumineux ou ténébreux")
                if crit not in ("impact", "cible"):
                    self.add(REFUS, "RX-05, RX-06 (C14)", ch, "un symbole de face se pose sur un Impact ou sur une Cible")
        if crit == "impact" and primaires > 4:
            self.add(REFUS, "charte SY-23", ch, f"{primaires} symboles d'éléments sur un Impact : quatre au plus")
        if energies > 1:
            self.add(AVERT, "charte SY-09", ch, f"{energies} énergies sur un même Impact : « si l'effet nomme plusieurs énergies, chacune prend son propre cercle »")

    # ------------------------------------------------------------ les annotations de valeur (section 6)
    def angles(self, o):
        d, ch = o.donnees, o.chemin
        if "angles" in d and not isinstance(d["angles"], list):
            self.add(REFUS, "format 2.6", ch, "« angles » doit être une liste")
            return
        v = d.get("valeur") if isinstance(d.get("valeur"), dict) else {}
        sorte = v.get("sorte")
        n = len(formes_tracees(v))
        mots = []
        for a in liste(d.get("angles")):
            if not isinstance(a, dict):
                self.add(REFUS, "format 2.6", ch, "une annotation de valeur s'écrit {\"mot\": …, \"porte\": cercle|forme}")
                continue
            m = T.norm(a.get("mot")) if isinstance(a.get("mot"), str) else None
            mots.append(m)
            if m not in T.MOTS_D_ANGLE:
                self.add(REFUS, "RA-11 à RA-15", ch, f"« {a.get('mot')} » n'est pas un mot d'annotation de valeur")
                continue
            if a.get("porte") not in ("cercle", "forme"):
                self.add(REFUS, "format 2.6", ch, "« porte » vaut « cercle » ou « forme »")
            if m == "FOIS":
                self.add(REFUS, "format 2.6, RA-11", ch, "« fois » ne s'écrit pas : le moteur le pose seul sur un produit, et l'exception d'une somme passe par « exception »")
            elif m == "AJOUT":
                self.add(REFUS, "RA-17, RF-10", ch, "« ajout » s'écrit par « exception » dans le nombre, pas en angle")
            elif m == "PLANCHER":
                self.add(REFUS, "RA-19", ch, "« plancher » ne s'écrit qu'avec un plafond : la valeur est alors de la sorte « bornes »")
            elif m == "PLAFOND" and sorte == "bornes":
                self.add(REFUS, "RA-19 (Q18)", ch, "sur des « bornes », le moteur pose seul « plancher » et « plafond »")
            if sorte not in ("vide", "plein") and a.get("porte") == "cercle" and n == 1:
                self.add(REFUS, "RA-02, RA-07 (Q10)", ch, f"« {a.get('mot')} » : une seule forme porte un arc dans chacun de ses angles (porte : forme)")
            if sorte not in ("vide", "plein") and a.get("porte") == "forme" and n > 1:
                self.add(REFUS, "RA-06, RA-07 (Q10)", ch, f"« {a.get('mot')} » : plusieurs formes portent un satellite d'angle complet (porte : cercle) ; une exception passe par « exception »")
        if "ASSURE" in mots and "IMPARABLE" in mots:
            self.add(AVERT, "RA-12, RA-13", ch, "« assuré » et « imparable » ensemble : l'un dit la moitié garantie, l'autre le tout")

    # ------------------------------------------------------------ le sous-glyphe (RS-12 à RS-14, RL-06)
    def sous_glyphe(self, o):
        d, ch = o.donnees, o.chemin
        gl = d.get("glyphe")
        if not isinstance(gl, dict):
            self.add(REFUS, "format 2.9", ch, "« glyphe » absent ou mal écrit : un sous-glyphe est un glyphe entier")
            return
        self.noyau(gl.get("noyau"), ch + " › noyau", regle="RS-14")
        if not isinstance(gl.get("etages"), list) or not gl.get("etages"):
            self.add(REFUS, "format 2.9", ch, "le sous-glyphe porte une liste d'étages, non vide")
        self.doit_etre_liste(gl, "liens", "format 2.9", ch)
        lien = d.get("lien")
        if not isinstance(lien, dict) or "de" not in lien or "mot" not in lien:
            self.add(REFUS, "format 2.9 (Q6)", ch, "« lien » s'écrit {\"de\": id, \"mot\": …}")
            return
        dep = self.obj(lien["de"])
        if dep is None:
            self.add(REFUS, "format 2.9", ch, f"le lien part de {lien['de']!r}, qui ne désigne aucun cercle")
        elif not (dep.genre == "cercle" and dep.critere == "impact" and dep.sous_glyphe is None and not dep.parents
                  and dep.place in ("anneau", "orbite", "ancrage")):
            self.add(REFUS, "RL-06", ch, "le lien d'un sous-glyphe part de l'Impact du glyphe principal qui le tient en réserve")
        self.un_mot(lien["mot"], ch, "mot du lien")

    # ------------------------------------------------------------ les liens (8.1)
    def liens(self, porteur, sg, chemin):
        """Les liens d'un glyphe (le principal si sg est None, sinon le sous-glyphe sg) : leurs deux bouts sont dans ce glyphe."""
        for k, l in enumerate(liste(porteur.get("liens"))):
            ch = f"{chemin} › lien {k + 1}"
            if not isinstance(l, dict):
                self.add(REFUS, "format 2.8", ch, "un lien s'écrit {\"de\": id, \"vers\": id, \"mot\": …}")
                continue
            bouts = {}
            for bout in ("de", "vers"):
                o = self.obj(l.get(bout))
                if o is None or o.genre in ("complexe", "sous_glyphe"):
                    self.add(REFUS, "format 2.8, RL-04", ch, f"« {bout} » : {l.get(bout)!r} ne désigne aucun cercle")
                elif o.sous_glyphe != sg:
                    self.add(REFUS, "format 2.8, RS-12", ch, f"« {bout} » : « {o.id} » est dans un autre glyphe : un lien relie deux cercles d'un même glyphe")
                else:
                    bouts[bout] = o
            m = T.norm(l.get("mot")) if isinstance(l.get("mot"), str) else None
            if m not in T.MOTS_DE_LIEN:
                self.add(REFUS, "RL-08 à RL-10", ch, f"« {l.get('mot')} » n'est pas un mot de lien (contre, choix, hasard)")
            if "egaux" in l and not isinstance(l["egaux"], bool):
                self.add(REFUS, "format 2.8", ch, "« egaux » vaut true ou false")
            de, vers = bouts.get("de"), bouts.get("vers")
            if de is None or vers is None:
                continue
            if de is vers:
                self.add(REFUS, "format 2.8", ch, f"le lien part de « {de.id} » et y revient : un lien relie deux cercles")
                continue
            if de.place in ("anneau", "ancrage", "anneau_complexe"):
                self.add(REFUS, "RL-06", ch, f"le lien part de l'anneau « {de.id} » : il part d'un satellite ou d'un cercle d'orbite")
            if l.get("egaux") is True and not (de.genre == "satellite" and vers.genre == "satellite" and de.porteur is vers.porteur):
                self.add(REFUS, "RL-07, RL-05", ch, "« egaux » vaut pour un lien entre deux satellites égaux d'un même cercle")
            if m in ("CHOIX", "HASARD") and l.get("egaux") is not True:
                if vers.place != "ancrage":
                    self.add(REFUS, "RE-07, RE-08", ch, f"un lien « {l.get('mot')} » va de l'orbite vers l'Impact d'ancrage (« l'ancrage est nécessaire »)")
                elif de.place != "orbite" or de.etage != vers.etage:
                    self.add(REFUS, "RE-07", ch, f"un lien « {l.get('mot')} » relie un cercle de l'orbite à l'ancrage de son étage")

    # ------------------------------------------------------------ les indications (2.10, Q22)
    def indications(self):
        for k, ind in enumerate(liste(self.g.get("indications"))):
            ch = f"glyphe › indication {k + 1}"
            if not isinstance(ind, dict) or self.obj(ind.get("id")) is None or ind.get("place") not in T.PLACES_D_INDICATION:
                self.add(REFUS, "format 2.10 (Q22)", ch, f"une indication s'écrit {{\"id\": un id du glyphe, \"place\": {' | '.join(T.PLACES_D_INDICATION)}}}")
                continue
            self.add(INDIC, "format 2.10", ch, f"« {ind['id']} » : {ind['place']} (dernier recours : le moteur signalera son emploi)")

    # ------------------------------------------------------------ les clauses (2.11, Q24, Q25)
    def clauses(self):
        cites, numeros = set(), Counter()
        for k, c in enumerate(liste(self.g.get("clauses"))):
            ch = f"clause {c.get('n') if isinstance(c, dict) and _entier(c.get('n')) else k + 1}"
            if not isinstance(c, dict):
                self.add(REFUS, "format 2.11", ch, "une clause s'écrit {\"n\", \"texte\", \"devenir\", …}")
                continue
            if not _entier(c.get("n")):
                self.add(REFUS, "format 2.11", ch, "« n » est un numéro entier")
            else:
                numeros[c["n"]] += 1
            if not isinstance(c.get("texte"), str) or not c["texte"].strip():
                self.add(REFUS, "format 2.11", ch, "« texte » absent ou vide")
            dev = c.get("devenir")
            if dev is None or dev == "" or dev == []:
                self.add(REFUS, "format 2.11", ch, "clause sans devenir (écrite, non écrite ou manque)")
                continue
            if isinstance(dev, list):
                if len(dev) > 1:
                    self.add(REFUS, "format 2.11", ch, f"deux devenirs ({', '.join(map(str, dev))}) : « chaque clause a un devenir et un seul »")
                else:
                    self.add(REFUS, "format 2.11", ch, "le devenir s'écrit en texte, pas en liste : « écrite », « non écrite » ou « manque »")
                continue
            if dev not in DEVENIRS:
                self.add(REFUS, "format 2.11", ch, f"devenir {dev!r} : « écrite », « non écrite » ou « manque », écrit ainsi")
                continue
            marques = {"écrite": "cercles" in c, "non écrite": "regle" in c, "manque": "manque" in c}
            autres = [k_ for k_, oui in marques.items() if oui and k_ != dev]
            if autres:
                noms = {"écrite": "écrite (cercles)", "non écrite": "non écrite (regle)", "manque": "manque"}
                self.add(REFUS, "format 2.11", ch, f"deux devenirs : « {dev} » et {', '.join(noms[a] for a in autres)} : « chaque clause a un devenir et un seul »")
            if dev == "écrite":
                ids = c.get("cercles")
                if not isinstance(ids, list):
                    self.add(REFUS, "format 2.11", ch, "clause écrite : « cercles » est la liste des ids qui la portent")
                    continue
                if not ids:
                    self.add(REFUS, "format 2.11", ch, "clause écrite sans cercle")
                    continue
                for i in ids:
                    if self.obj(i) is None:
                        self.add(REFUS, "format 2.11", ch, f"cite {i!r}, qui ne désigne aucun cercle")
                    else:
                        cites.add(i)
            elif dev == "non écrite":
                self.regle_de_non_ecriture(c.get("regle"), ch)
            else:
                if not isinstance(c.get("manque"), str) or not c["manque"].strip():
                    self.add(REFUS, "format 2.11", ch, "clause « manque » sans dire ce qui empêche de l'écrire")
                else:
                    self.add(AVERT, "RM-07 (Q25)", ch, f"clause non écrite faute de moyen : {c['manque']}")
                for m in self.doit_etre_liste(c, "absents", "RC-30", ch, objets=False):
                    if not isinstance(m, str) or not m.strip():
                        self.add(REFUS, "RC-30", ch, f"« absents » : {m!r} n'est pas un mot")
                    elif T.norm(m) in T.LEXIQUE:
                        self.add(REFUS, "RC-30", ch, f"« absents » : « {m} » est au lexique")
        for n_, fois in numeros.items():
            if fois > 1:
                self.add(REFUS, "format 2.11", "clauses", f"le numéro {n_} est donné à {fois} clauses")
        for o in self.objets:
            if not isinstance(o.id, str) or o.id in cites:
                continue
            v = o.donnees.get("valeur")
            if (o.genre == "cercle" and o.critere == "interaction" and o.place == "anneau" and not o.parents
                    and o.sous_glyphe is None and isinstance(v, dict) and v.get("sorte") == "attente"):
                continue            # l'Interaction en attente du glyphe principal n'est pas dans le texte du sort (Q24)
            self.add(REFUS, "format 2.11 (Q24)", o.chemin, f"« {o.id} » n'est cité par aucune clause : le glyphe dirait ce que le texte ne dit pas")

    NUMERO = re.compile(r"(?<![\w-])(R?[A-Z]{1,3}-\w+(?: [Bb][Ii][Ss]| [Tt][Ee][Rr])*|[Pp]rincipe \d+)(?![\w-])")

    def regle_de_non_ecriture(self, regle, ch):
        if not isinstance(regle, str) or not regle.strip():
            self.add(REFUS, "format 2.11", ch, "clause non écrite sans numéro de règle")
            return
        trouves = self.NUMERO.findall(regle)
        if not trouves:
            self.add(REFUS, "format 2.11", ch, f"« {regle} » : aucun numéro de règle (RN-01, NE-01, principe 8…)")
        for t in trouves:
            if t.startswith("Principe "):
                t = "p" + t[1:]             # la charte écrit « Principe 8 » ; la liste relevée, « principe 8 »
            if t not in T.NUMEROS_DE_REGLES["refonte"] and t not in T.NUMEROS_DE_REGLES["charte"]:
                self.add(REFUS, "format 2.11 (C14)", ch, f"« {t} » n'est ni une règle de la refonte ni un article de la charte")


def controler(g):
    """Liste des constats d'un glyphe (dict). Le glyphe passe s'il n'y a aucun REFUS."""
    return Controle(g).run()


def passe(constats):
    return not any(c.niveau == REFUS for c in constats)


def main(argv):
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(errors="backslashreplace")   # un caractère inaffichable ne doit pas arrêter le contrôle
        except (AttributeError, ValueError):
            pass
    en_json = "--json" in argv
    fichiers = [a for a in argv if a != "--json"]
    sortie, code = {}, 0
    for f in fichiers:
        try:
            g = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError, RecursionError) as e:
            print(f"{f} : illisible ({type(e).__name__} : {e})")
            code = 1
            continue
        try:
            cs = controler(g)
        except Exception as e:                    # le contrôle ne doit jamais s'arrêter sur un fichier
            cs = [Constat(REFUS, "contrôle", "glyphe", f"erreur interne du contrôle ({type(e).__name__} : {e}) : à signaler")]
        ok = passe(cs)
        code = code or (0 if ok else 1)
        if en_json:
            sortie[f] = {"passe": ok, "constats": [asdict(c) for c in cs]}
        else:
            print(f"== {os.path.basename(f)} : {'ACCEPTÉ' if ok else 'REFUSÉ'}"
                  f" ({sum(c.niveau == REFUS for c in cs)} refus, {len(cs)} constats)")
            for c in cs:
                print("   " + str(c))
    if en_json:
        print(json.dumps(sortie, ensure_ascii=False, indent=1))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
