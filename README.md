# tp-vehicle-data-warehouse-corrige — PRIVÉ

Dépôt **privé** de l'enseignant (Merouane Bennaceur) : corrigés complets des TP de M1 Entrepôts de données
2026-2027 (UCA / ISIMA). **Ne jamais rendre public.** Le dépôt étudiant est généré automatiquement depuis
celui-ci.

## Contenu

| Élément | Emplacement |
|---|---|
| Projet dbt **entièrement corrigé** (marqueurs `@solution` / `@starter` = sans effet sur dbt) | `models/`, `seeds/`, `macros/`, `tests/`, `dbt_project.yml` |
| Réponses SQL aux questions métier | `analyses/q0…q5` |
| Générateur de données (graine fixe) + règles d'anomalies + statistiques | `generator/` |
| Résultats attendus (empreintes des données + indicateurs) | `expected/expected_results.json` |
| Génération du dépôt étudiant + contrôle anti-fuite | `tooling/build_public.py` |
| Validation automatique de bout en bout | `tooling/validate.py` |
| Corrigés distribuables TP1 / TP2 (dépôts `-corrige-tp1` / `-corrige-tp2`) | `tooling/build_corrections.py` |
| Corrigé Power BI : DAX, Power Query, modèle, tableau de bord, procédure | `powerbi/` |
| Réponses aux questions de réflexion, barème | `docs/` |
| Contenu publié tel quel côté étudiant (README, énoncés, données de secours) | `public/` |
| Fichiers remplaçant la solution côté étudiant (seed incomplet) | `starter_overrides/` |

Les supports PowerPoint et le guide enseignant ne sont **pas** versionnés (conservés en local).

## Commandes

```bash
uv sync
uv run dbt build                                   # PASS=53 WARN=0 ERROR=0
uv run python tooling/validate.py                  # déterminisme, corrigé, dépôt étudiant, points de reprise
python generator/generate_data.py                  # régénère data/raw (identique, graine 20261207)
python tooling/build_public.py ../tp-vehicle-data-warehouse            # régénère le dépôt étudiant
python tooling/build_public.py ../reprise_ex2 --solved ex1,ex2         # point de reprise (fin Ex2)
uv run python scripts/export_powerbi.py --out public/powerbi/data      # données de secours du TP2
```

## Fichiers intermédiaires « fin de chaque heure »

| Moment | Comment l'obtenir |
|---|---|
| Fin TP1 heure 1 | dépôt étudiant tel quel (`build_public.py`), `dbt build` → WARN=5 |
| Fin Ex1 / Ex2 / Ex3 | `build_public.py <dest> --solved ex1` / `ex1,ex2` / `ex1,ex2,ex3` |
| Fin TP1 heure 2 | ce dépôt (corrigé complet) |
| Fin TP2 heure 1 | `powerbi/` : Manip A/B/C (requêtes M + relations + 4 mesures) |
| Fin TP2 heure 2 | `powerbi/` : mesures complètes + spécification des 3 pages |

## Mettre à jour le dépôt étudiant

```bash
python tooling/build_public.py ../tp-vehicle-data-warehouse
cd ../tp-vehicle-data-warehouse && git add -A && git commit -m "Mise à jour" && git push
```
Le script échoue si une solution (empreinte connue) ou un marqueur se retrouve dans le dépôt étudiant.
