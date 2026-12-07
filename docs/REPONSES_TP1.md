# Réponses attendues — TP1

## Manip 3 (profilage)

1. 16 écritures non vides de l'énergie chez CarCatalog : Essence, ESSENCE, essence, Sans plomb → PETROL ; Gazole,
   GAZOLE, Diesel → DIESEL ; Hybride, HYBRIDE, Hybride non rechargeable → HYBRID ; Hybride rechargeable, PHEV →
   PLUGIN_HYBRID ; Electrique, Électrique, 100% électrique, ELEC → ELECTRIC (+ valeurs vides).
2. VW / VOLKSWAGEN / Volkswagen ; Citroen / CITROEN / CITROËN / Citroën ; MERCEDES / Mercedes Benz / MERCEDES-BENZ ;
   B.M.W. / BMW ; espaces autour.
3. Trois formats de mois : `2024-03`, `03/2024`, `2024-03-01`.
4. Doublons ; puissances ×10 (> 700 ch) ; prix ÷100 (ex. 234,90) ; codes techniques absents ou mal formés ;
   dates manquantes ; casse du modèle ; pays en minuscules / en anglais ; volumes négatifs ou ×1000 ; codes inconnus.

## Exercice 1

- Seed : ajouter `sans plomb, gazole, hybride non rechargeable, phev, électrique, 100% électrique, elec`
  (en minuscules ; la jointure se fait sur `lower(trim(carburant))`).
- **Seed plutôt que `case when`** : maintenable par le métier sans toucher au SQL, versionné, testable, réutilisable
  par d'autres modèles ; un nouveau libellé = une ligne CSV.

## Exercice 2

1. Le code technique est unique par construction ; la clé composite peut produire des faux négatifs (année ±1,
   énergie contradictoire) ou des faux positifs (deux véhicules homonymes, peu probable ici).
2. Conflits (`has_conflict`, 20 véhicules) : énergie ou année différente entre fournisseurs, ou faux code technique
   CarCatalog. Règle : priorité AutoSpecs (`ref_providers.priority`), décision **documentée** et signalée.

## Exercice 3

1. Membre inconnu : conserver le total des ventes exact (sinon −7,6 %) et rendre le problème visible.
2. `avg_price_eur` est non additif ; `revenue_eur` est additif. On stocke les deux : le prix moyen correct se recalcule
   à n'importe quel niveau = Σ revenue / Σ registrations.
3. Une table de dates continue au jour est exigée par Power BI pour l'intelligence temporelle ; le fait pointe sur le
   1er du mois (grain mensuel conservé).

## Exercice 4

| Q | Réponse |
|---|---|
| Q0 | 33 383 407 au lieu de 10 509 639 : jointure **fait-fait** sur `vehicle_key`, non unique dans `fct_vehicle_records` (2 lignes par véhicule multi-source, des centaines pour `-1`) → chaque immatriculation est comptée plusieurs fois (*fan-out*). Correction : filtrer via la dimension ou agréger au même grain avant de joindre. |
| Q1 | 2025 : DE Volkswagen 29,9 % · FR Peugeot 38,9 % · IT Fiat 35,3 % · ES Toyota 24,2 % · NL Tesla 33,6 % · BE Peugeot 22,2 %. Message : les marques nationales dominent leur marché (sauf NL, où Tesla mène). |
| Q2 | Part électrique : 3,5 % (2020) → 7,8 % → 17,9 % → 21,4 % → 22,2 % → 32,3 % (2025) ; le thermique passe sous l'hybride en 2025. |
| Q3 | Prix pondéré 29 119 € → 41 893 € ; la moyenne simple (35 551 € → 45 979 €) surestime car les versions chères ont beaucoup de lignes à faibles volumes. |
| Q4 | CarCatalog : 32,3 % de lignes avec au moins une anomalie (15 doublons, 170 codes absents) contre 7,5 % pour AutoSpecs. Message : exiger de CarCatalog des codes techniques systématiques. |
| Q5 | 67,9 % des véhicules sont présents chez les 2 fournisseurs ; 92,4 % des immatriculations sont rattachées. Non rattachées : véhicules absents des deux catalogues ou sans code technique, codes inconnus. |

## Bonus

- B2 : `tests/generic/positive_values.sql` :
  ```sql
  {% test positive_values(model, column_name) %}
  select * from {{ model }} where {{ column_name }} <= 0
  {% endtest %}
  ```
  puis `data_tests: [positive_values]` sur `registrations`.
- B3 : copier `analyses/q4_provider_quality.sql` dans `models/marts/rpt_provider_quality.sql`.
