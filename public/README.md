# TP Entrepôts de données — Vehicle Data Warehouse

**Master 1 — Université Clermont Auvergne / ISIMA — 2026-2027**
Intervenant : Merouane Bennaceur

Vous êtes data engineer chez **AutoLens Data**, une entreprise (fictive) qui vend des analyses sur le marché
automobile européen. Elle achète des catalogues de véhicules à deux fournisseurs et reçoit un flux mensuel
d'immatriculations. Problème : les fournisseurs ne parlent pas la même langue, les données sont sales, et
personne ne sait répondre de façon fiable à des questions simples comme *« Quelle marque domine le marché
italien ? »* ou *« La part de l'électrique progresse-t-elle ? »*.

Votre mission sur deux TP :

| TP | Outil | Ce que vous construisez |
|----|-------|-------------------------|
| **TP1** | dbt + DuckDB | l'entrepôt de données : nettoyage, rapprochement des fournisseurs, schéma en étoile, tests |
| **TP2** | Power BI | le tableau de bord décisionnel branché sur votre entrepôt |

> Aucune connaissance automobile n'est nécessaire : un mini-glossaire est fourni dans
> [docs/data_dictionary.md](docs/data_dictionary.md). Toutes les données sont **fictives**.

---

## Démarrage rapide (10 minutes)

Prérequis : **git** et **uv** ([installation détaillée par système](docs/installation.md)).

```bash
git clone https://github.com/siadm2bigdata/tp-vehicle-data-warehouse.git
cd tp-vehicle-data-warehouse
uv sync                                   # installe Python 3.12 + dbt + DuckDB dans .venv
uv run python scripts/check_env.py        # vérifie votre poste
uv run dbt debug                          # vérifie la connexion dbt -> DuckDB
uv run dbt build                          # construit l'entrepôt et lance les tests
```

Les commandes sont **identiques sous Windows (PowerShell), Linux et macOS**. Préfixer par `uv run`
évite d'avoir à activer l'environnement virtuel.

Au premier `dbt build`, il est **normal** d'obtenir `WARN=5` : ce sont les tests des exercices.
Votre objectif en fin de TP1 : **`WARN=0`, `ERROR=0`**.

---

## Architecture

```mermaid
flowchart LR
    subgraph raw["data/raw (CSV)"]
        A[autospecs_vehicles.csv]
        B[carcatalog_vehicles.csv]
        C[registrations.csv]
    end
    subgraph stg["staging : typer / renommer"]
        SA[stg_autospecs__vehicles]
        SB[stg_carcatalog__vehicles]
        SC[stg_euroreg__registrations]
    end
    subgraph int["intermediate : règles métier"]
        U[int_vehicle_records__unioned]
        M[int_vehicle_records__matched]
        R[int_registrations__cleaned]
    end
    subgraph marts["marts : schéma en étoile"]
        DV[dim_vehicle]
        DC[dim_country]
        DD[dim_date]
        DP[dim_provider]
        F1[fct_registrations]
        F2[fct_vehicle_records]
    end
    A --> SA --> U
    B --> SB --> U
    U --> M --> DV
    C --> SC --> R --> F1
    DV --> F1
    U --> F2
    DV --> F2
```

```mermaid
erDiagram
    fct_registrations }o--|| dim_vehicle : vehicle_key
    fct_registrations }o--|| dim_country : country_key
    fct_registrations }o--|| dim_date : date_key
    fct_vehicle_records }o--|| dim_vehicle : vehicle_key
    fct_vehicle_records }o--|| dim_provider : provider_key
```

## Organisation du dépôt

| Dossier / fichier | Contenu |
|---|---|
| `data/raw/` | fichiers sources (déjà « ingérés » : dbt ne fait pas l'ingestion) |
| `seeds/` | petites tables de référence versionnées (alias de marques, énergies, pays...) |
| `models/staging/` | 1 modèle par source : typage, renommage, nettoyage simple |
| `models/intermediate/` | union des fournisseurs, rapprochement, contrôles qualité |
| `models/marts/` | dimensions et faits utilisés par Power BI |
| `tests/` | tests SQL spécifiques (dont les tests de validation des exercices) |
| `analyses/` | requêtes métier de l'exercice 4 |
| `macros/` | fonctions Jinja réutilisables |
| `scripts/` | `check_env.py`, `query.py` (requêter l'entrepôt), `export_powerbi.py` |
| `powerbi/` | matériel du TP2 (données de secours, consignes) |
| `docs/` | énoncés, installation, dictionnaire de données |

## Slides du cours

- [TP1 — slides (PDF)](slides/TP1_Vehicle_Data_Warehouse_dbt_DuckDB.pdf)
- [TP2 — slides (PDF)](slides/TP2_Vehicle_Data_Warehouse_Power_BI.pdf)

## Rendus

Par e-mail à **merouane.bennaceur@ext.uca.fr** : `TP1_NOM_Prenom_GROUPE.zip` et `TP2_PowerBI_NOM_Prenom_GROUPE.pbix`, avec `GROUPE` = `G1-INFO` ou `G2-MATHS` (détails dans chaque énoncé).
**TP2 : date limite dimanche 13 décembre 2026 à 23h59.** Travail individuel : deux rendus identiques = 0.

## Énoncés

- [TP1 — Construire le Vehicle Data Warehouse avec dbt et DuckDB](docs/TP1_enonce.md)
- [TP2 — Exploiter l'entrepôt avec Power BI](docs/TP2_enonce.md)
- [Installation et dépannage (Windows / Linux / macOS)](docs/installation.md)
- [Dictionnaire de données et glossaire](docs/data_dictionary.md)

## Aide-mémoire

| Je veux... | Commande |
|---|---|
| tout construire et tester | `uv run dbt build` |
| reconstruire un seul modèle et ses tests | `uv run dbt build -s stg_carcatalog__vehicles` |
| reconstruire un modèle et tout ce qui en dépend | `uv run dbt build -s stg_carcatalog__vehicles+` |
| recharger les seeds | `uv run dbt seed` |
| voir le résultat d'un modèle / d'une analyse | `uv run dbt show -s dim_vehicle --limit 10` |
| lancer une requête SQL libre | `uv run python scripts/query.py "select * from marts.dim_country"` |
| exécuter un fichier SQL d'analyses/ | `uv run python scripts/query.py -f analyses/q1_market_leaders.sql` |
| lister les tables de l'entrepôt | `uv run python scripts/query.py --tables` |
| documentation + lignage | `uv run dbt docs generate` puis `uv run dbt docs serve` |
| exporter les marts pour Power BI | `uv run python scripts/export_powerbi.py` |
| préparer le rendu du TP1 (nom normalisé) | `uv run python scripts/package_submission.py --nom DUPONT --prenom Marie --groupe G1-INFO` |

Versions testées : Python 3.12, dbt-core 1.11.17, dbt-duckdb 1.11.1, duckdb 2.0.1 (verrouillées dans `uv.lock`).
