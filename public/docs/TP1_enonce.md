# TP1 — Construire le Vehicle Data Warehouse avec dbt et DuckDB

**Durée : 2 h** (1 h de cours avec manipulations guidées + 1 h d'exercices) · travail seul ou en binôme

## Contexte

AutoLens Data reçoit trois fichiers (voir [dictionnaire de données](data_dictionary.md)) :

- deux **catalogues de véhicules** (AutoSpecs en anglais/kW, CarCatalog en français/ch), qui décrivent souvent les mêmes voitures... mais pas de la même façon ;
- un **flux mensuel d'immatriculations** (ventes) par code technique, pays et mois.

La direction veut répondre à ces questions :

1. Quels constructeurs dominent les différents marchés ?
2. Comment évoluent les immatriculations par énergie ? Quelle est la part de l'électrique ?
3. Quelles catégories de véhicules se vendent le plus ?
4. Comment évolue le prix moyen des véhicules vendus ?
5. Quel fournisseur de données pose le plus de problèmes de qualité ?
6. Quel est le taux de rapprochement des véhicules entre fournisseurs ?

Vous construisez l'entrepôt qui permettra d'y répondre (TP1), puis le tableau de bord (TP2).

## Objectifs pédagogiques

À la fin du TP1, vous savez :

- expliquer une architecture **ELT** et le rôle de dbt et de DuckDB ;
- distinguer les couches **staging / intermediate / marts** ;
- nettoyer et **standardiser** des données hétérogènes (unités, formats, libellés) ;
- **rapprocher** des enregistrements de deux fournisseurs avec des règles simples ;
- définir le **grain** d'une table de faits, ses **clés** et ses **dimensions** ;
- **tester** les données (unicité, non-nullité, intégrité référentielle) ;
- diagnostiquer une erreur classique de double comptage.

---

## Heure 1 — Cours et manipulations guidées

Suivez l'enseignant : les manipulations s'intercalent entre les explications.

### Manip 1 — Installer et vérifier (≈ 10 min)

```bash
git clone https://github.com/siadm2bigdata/tp-vehicle-data-warehouse.git
cd tp-vehicle-data-warehouse
uv sync
uv run python scripts/check_env.py
uv run dbt debug
```
✅ Attendu : `All checks passed!`. En cas de problème : [installation.md](installation.md), section Dépannage.

### Manip 2 — Premier build et exploration (≈ 10 min)

```bash
uv run dbt build
uv run python scripts/query.py --tables
uv run dbt show -s dim_country
```

✅ Attendu : `PASS=40 WARN=5 ERROR=0 SKIP=0`. Les 5 avertissements correspondent aux exercices de l'heure 2.

Ouvrez `models/staging/stg_autospecs__vehicles.sql` : repérez `source()`, puis dans
`models/intermediate/int_vehicle_records__unioned.sql` repérez `ref()`. Quelle est la différence ?

### Manip 3 — Profiler les données brutes (≈ 10 min)

Avant de transformer, on **regarde** les données. DuckDB lit directement les CSV :

```bash
uv run python scripts/query.py "select carburant, count(*) as n from read_csv('data/raw/carcatalog_vehicles.csv', delim=';', all_varchar=true) group by 1 order by 2 desc"
uv run python scripts/query.py "select marque, count(*) as n from read_csv('data/raw/carcatalog_vehicles.csv', delim=';', all_varchar=true) group by 1 order by 1"
uv run python scripts/query.py "select registration_month, country, type_code from read_csv('data/raw/registrations.csv', all_varchar=true) using sample 15 rows"
```

> 💡 **Windows PowerShell** : copiez les commandes telles quelles (guillemets doubles à l'extérieur,
> simples à l'intérieur). Si une commande longue pose problème, écrivez la requête dans un fichier
> `ma_requete.sql` et lancez `uv run python scripts/query.py -f ma_requete.sql`.

**Questions** (notez vos réponses, elles serviront à l'heure 2) :

1. Combien d'écritures différentes de l'énergie trouvez-vous chez CarCatalog ? Lesquelles désignent la même chose ?
2. Citez trois façons dont une même marque est écrite.
3. Combien de formats de mois coexistent dans `registrations.csv` ?
4. Trouvez au moins **cinq** autres anomalies (doublons, valeurs manquantes, unités, valeurs aberrantes...).
   Indice : `select * from read_csv('data/raw/carcatalog_vehicles.csv', delim=';', all_varchar=true) where puissance_ch is null or try_cast(puissance_ch as int) > 700`

---

## Heure 2 — Exercices

**Règle du jeu** : chaque exercice est validé par des tests dbt. Après chaque modification :

```bash
uv run dbt build
```

et regardez la ligne finale : le nombre de `WARN` doit **diminuer**. Objectif final : `WARN=0 ERROR=0`.

Parcours obligatoire : **Ex1 → Ex2 → Ex3 → Ex4 (Q0, Q1, Q4)**. Le reste est bonus.

---

### Exercice 1 — Standardiser le fournisseur CarCatalog (≈ 15 min)

**Contexte.** CarCatalog exprime la puissance en chevaux, les dates en JJ/MM/AAAA, les prix avec une
virgule décimale, et écrit l'énergie de dix façons différentes. Pour comparer avec AutoSpecs, il faut
tout ramener au **même format**.

**Objectif.** `stg_carcatalog__vehicles` doit produire les mêmes unités et types que `stg_autospecs__vehicles`.

**Fichiers à modifier.**
- `seeds/ref_energy_mapping.csv`
- `models/staging/stg_carcatalog__vehicles.sql` (lignes `TODO Ex1`)

**Instructions.**

- **Ex1.a** — Complétez le seed `ref_energy_mapping.csv` (colonne `raw_energy` **en minuscules**) pour que
  toutes les valeurs de `carburant` soient reconnues. Le test `ex1_all_energies_are_mapped` vous liste
  ce qui manque :
  ```bash
  uv run dbt seed
  uv run dbt build -s ex1_all_energies_are_mapped
  uv run dbt show -s ex1_all_energies_are_mapped --limit 20
  ```
- **Ex1.b** — Convertissez `puissance_ch` en kW (entier). *1 ch = 0,7355 kW.*
- **Ex1.c** — Convertissez `date_lancement` (texte `JJ/MM/AAAA`) en date.
- **Ex1.d** — Convertissez `prix_catalogue` (`23490,00`) en nombre décimal.

**Commandes utiles.**
```bash
uv run dbt build -s stg_carcatalog__vehicles+
uv run dbt show -s stg_carcatalog__vehicles --limit 10
```

**Résultat attendu (sans la solution).**
- tests `ex1_all_energies_are_mapped` et `ex1_carcatalog_conversions` : `PASS` ;
- dans `stg_carcatalog__vehicles` : 734 lignes, dont **19** sans puissance, **11** sans date, **23** sans prix
  (ce sont des valeurs réellement absentes à la source, pas des erreurs de conversion) ;
- une Peugeot 208 Base essence doit avoir une puissance de l'ordre de 70 kW.

**Critères de validation.** `WARN` passe de 5 à 3.

<details><summary>Indice 1</summary>

DuckDB : `try_cast(x as integer)` renvoie `null` au lieu d'une erreur si la conversion échoue.
Pour arrondir : `round(...)`, puis `cast(... as integer)`.
</details>
<details><summary>Indice 2</summary>

Dates : `try_strptime(texte, '%d/%m/%Y')` renvoie un *timestamp* ; entourez-le de `cast(... as date)`.
</details>
<details><summary>Indice 3</summary>

Prix : remplacez la virgule par un point avec `replace(texte, ',', '.')` avant le `try_cast(... as decimal(12, 2))`.
</details>

**Réflexion.** Pourquoi mettre la table de correspondance des énergies dans un **seed** plutôt que dans
un grand `case when` ? Qui pourrait la maintenir ?

---

### Exercice 2 — Rapprocher les véhicules des deux fournisseurs (≈ 12 min)

**Contexte.** Une même voiture peut être décrite par les deux fournisseurs. Pour ne pas la compter deux fois
et pour la relier aux immatriculations, il faut lui attribuer **un identifiant unique** : `vehicle_id`.

Deux règles, de la plus fiable à la moins fiable :

| Règle | Quand | Résultat |
|---|---|---|
| 1. Code technique | l'enregistrement a un code technique (normalisé) | `vehicle_id` = ce code |
| 2. Clé composite | pas de code, mais un autre enregistrement avec la même clé `MARQUE\|MODÈLE\|VERSION\|ANNÉE\|ÉNERGIE` a un code | `vehicle_id` = le code hérité |
| 3. Clé seule | pas de code, aucune correspondance avec code | `vehicle_id` = `'KEY\|' \|\| match_key` |
| 4. Rien | clé incomplète | `vehicle_id` = `'UNMATCHED\|' \|\| provider_code \|\| '\|' \|\| provider_vehicle_id` |

Exemple : CarCatalog décrit `RENAULT / CLIO / CONFORT / 2022 / HYBRID` sans code technique ;
AutoSpecs décrit `Renault / Clio / Confort / 2022 / HYBRID` avec le code `TVC-004512`.
→ les deux enregistrements reçoivent `vehicle_id = 'TVC-004512'`.

**Fichier à modifier.** `models/intermediate/int_vehicle_records__matched.sql` (lignes `TODO Ex2`).
Le CTE `code_by_key` (code technique disponible pour chaque clé composite) est déjà écrit : lisez-le.

**Instructions.**
- **Ex2.a** — Calculez `vehicle_id` selon les règles ci-dessus (une seule fonction SQL suffit).
- **Ex2.b** — Calculez `match_method` : `'technical_code'`, `'composite_key'`, `'composite_key_no_code'` ou `'not_matched'`.

**Résultat attendu.**
- répartition de `match_method` : 1 358 `technical_code`, 154 `composite_key`, 50 `composite_key_no_code`, 3 `not_matched` ;
- `dim_vehicle` : **929** lignes (928 véhicules + 1 membre « inconnu ») ;
- tests `ex2_carcatalog_match_rate` et `accepted_values_..._match_method` : `PASS`.

```bash
uv run dbt build -s int_vehicle_records__matched+
uv run python scripts/query.py "select match_method, count(*) from intermediate.int_vehicle_records__matched group by 1"
```

**Critères de validation.** `WARN` passe de 3 à 1.

<details><summary>Indice 1</summary>

`coalesce(a, b, c, d)` renvoie la première valeur non nulle.
</details>
<details><summary>Indice 2</summary>

Dans `match_method`, testez dans l'ordre : `k.type_code is not null`, puis `c.key_type_code is not null`,
puis `k.match_key is not null`.
</details>

**Réflexion.**
1. Pourquoi le code technique est-il plus fiable que la clé composite ? Donnez un cas où la clé composite se trompe.
2. `dim_vehicle.has_conflict` signale des véhicules sur lesquels les fournisseurs se contredisent. Regardez-en
   quelques-uns : quel fournisseur croire ? (voir seed `ref_providers`)

---

### Exercice 3 — Construire la table de faits des immatriculations (≈ 15 min)

**Contexte.** Le **grain** de `fct_registrations` est : *1 ligne = 1 code technique × 1 pays × 1 mois*.
Le flux brut contient des doublons, des volumes négatifs ou aberrants, des immatriculations antérieures
à la commercialisation, et des codes inconnus.

**Fichiers à modifier.**
- `models/marts/fct_registrations.sql` (lignes `TODO Ex3`)
- `models/marts/_marts.yml` (section `fct_registrations`, `TODO Ex3.d`)

**Instructions.**
- **Ex3.a** — Ne garder que les lignes valides (`is_valid`, calculé dans `int_registrations__cleaned`).
- **Ex3.b** — Rattacher chaque ligne à `dim_vehicle` via le code technique (jointure externe gauche) ;
  si le véhicule est introuvable, `vehicle_key = '-1'` (**membre inconnu**).
- **Ex3.c** — Écarter les immatriculations antérieures au mois de lancement du véhicule
  (`date_trunc('month', launch_date)`).
- **Ex3.d** — Écrire les tests qui garantissent le grain (`registration_key` unique et non nul) et
  l'intégrité référentielle (`relationships`) vers `dim_vehicle`, `dim_country` et `dim_date`.

**Résultat attendu.**
- `fct_registrations` : **48 697** lignes et **11 372 951** immatriculations au total ;
- 863 312 immatriculations (≈ 7,6 %) rattachées au membre inconnu `-1` ;
- votre `_marts.yml` ajoute au moins **8 tests** sur `fct_registrations`, tous `PASS` ;
- `WARN=0 ERROR=0`.

<details><summary>Indice 1</summary>

Pour Ex3.b et Ex3.c, ajoutez `left join vehicles as v on r.type_code = v.type_code`, puis
`coalesce(v.vehicle_key, '-1')`.
</details>
<details><summary>Indice 2</summary>

Une comparaison avec `null` donne `null` (ni vrai ni faux) : pensez à `coalesce(<votre comparaison>, false)`
pour les véhicules inconnus. Comparez le mois d'immatriculation au **premier jour du mois** de lancement.
</details>
<details><summary>Indice 3</summary>

Syntaxe d'un test `relationships` : regardez la section `fct_vehicle_records` du même fichier.
</details>

**Réflexion.**
1. Pourquoi un membre inconnu `-1` plutôt que supprimer les lignes non rattachées ?
2. `avg_price_eur` est-il additif ? Et `revenue_eur` ? Pourquoi stocke-t-on les deux ?
3. Pourquoi la dimension calendrier est-elle au jour alors que le fait est au mois ?

---

### Exercice 4 — Répondre aux questions métier (≈ 10 min)

Fichiers : `analyses/q*.sql`. Exécution :

```bash
uv run python scripts/query.py -f analyses/q0_diagnostic_fanout.sql
# ou
uv run dbt show -s q1_market_leaders
```

| Question | Fichier | Statut |
|---|---|---|
| Q0 — Diagnostiquer un total faux | `q0_diagnostic_fanout.sql` | **obligatoire** |
| Q1 — Constructeur dominant par pays en 2025 | `q1_market_leaders.sql` | **obligatoire** |
| Q2 — Évolution par famille d'énergie | `q2_energy_trend.sql` | bonus |
| Q3 — Prix moyen pondéré par année | `q3_avg_price_trend.sql` | bonus |
| Q4 — Qualité par fournisseur | `q4_provider_quality.sql` | **obligatoire** |
| Q5 — Taux de rapprochement | `q5_matching_rate.sql` | bonus |

**Repères pour vérifier** (sans donner la réponse) : le vrai total d'immatriculations rattachées à un
véhicule connu est 10 509 639 ; en Allemagne, la marque leader détient environ 30 % du marché en 2025.

**Interprétation.** Rédigez en 2 phrases la réponse « métier » à Q1 et à Q4, comme pour un directeur.

---

## Bonus (pour aller plus loin)

- **B1 — Documentation et lignage** : `uv run dbt docs generate` puis `uv run dbt docs serve`. Ouvrez le
  graphe de lignage (bouton en bas à droite) et retrouvez le chemin `carcatalog_vehicles.csv → fct_vehicle_records`.
- **B2 — Test générique** : créez `tests/generic/positive_values.sql` (un test générique paramétré par
  `model` et `column_name`) et appliquez-le à `registrations` dans `_marts.yml`.
- **B3 — Nouveau mart** : transformez `q4_provider_quality.sql` en modèle `models/marts/rpt_provider_quality.sql`.
- **B4 — Conflits** : listez les véhicules `has_conflict = true`. Quelles incohérences voyez-vous ?
- **B5 — Questions Q2, Q3, Q5**.

## Préparer le TP2

À la fin de la séance :

```bash
uv run dbt build
uv run python scripts/export_powerbi.py
```

Les CSV de vos marts sont créés dans `powerbi/data_from_my_dbt/`. Si votre entrepôt n'est pas terminé,
pas d'inquiétude : des données de secours sont fournies dans `powerbi/data/`.

## Rendre votre travail (TP1)

Nommage **obligatoire** : `TP1_NOM_Prenom_GROUPE.zip`, avec `GROUPE` = `G1-INFO` (informatique) ou `G2-MATHS`
(mathématiques). Le script ci-dessous crée l'archive au bon nom (sans `.venv` ni base de données) et y joint le
résumé de votre dernier `dbt build` :

```bash
uv run dbt build
uv run python scripts/package_submission.py --nom DUPONT --prenom Marie --groupe G1-INFO
# -> rendus/TP1_DUPONT_Marie_G1-INFO.zip
```

Envoyez ce fichier par e-mail à **merouane.bennaceur@ext.uca.fr** (objet : `TP1 - NOM Prenom - GROUPE`), **même si le TP n'est pas terminé**.
En binôme : un rendu chacun, en indiquant le nom de votre binôme dans le message d'envoi.
