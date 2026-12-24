# Barème, étape 1 : les programmes du relevé

À part du moteur : ils lisent les sorts et la source, et n'écrivent que dans `sorties/`. Dans l'ordre :

    python -B bareme/releve_cercles.py
    python -B bareme/paires.py
    python -B bareme/separees.py
    python -B bareme/faire_releve.py

- `lectures/` : ce que des relecteurs ont lu dans la source (clauses, montants, exemples de degrés, paires de sorts jumeaux).
- `sorties/` : le rapport `releve_1.md`, ses annexes et les données.
- `comparer.py hold-person hold-monster` : deux sorts, cercle par cercle.
- `dossiers.py` : prépare les textes donnés aux lecteurs (dossier `dossiers/`, non gardé).
