# Corrigé TP2 — Power BI

| Fichier | Contenu |
|---|---|
| `measures.dax` | toutes les mesures (Manip C, Ex1, bonus) avec formats |
| `power_query.m` | requêtes M des 6 tables (paramètre `DataFolder`, culture en-US, renommages, colonne conditionnelle) |
| `README.md` | ce document : modèle, tableau de bord, valeurs attendues, procédure, parcours Service |

> **Fichier PBIX** : voir la section 6 (état de la vérification).

## 1. Modèle sémantique

| Table | Lignes | Rôle | Colonnes renommées |
|---|---|---|---|
| dim_vehicle | 929 | dimension | make → Marque, category → Catégorie, energy_family → Famille d'énergie (+ colonne « Tranche de prix ») |
| dim_country | 6 | dimension | country_name → Pays |
| dim_date | 2 192 | dimension (table de dates marquée, colonne `date`) | year → Année, month_name → Mois (trié par `month`) |
| dim_provider | 2 | dimension | provider_name → Fournisseur |
| fct_registrations | 48 697 | fait (grain code × pays × mois) | — |
| fct_vehicle_records | 1 583 | fait (grain ligne fournisseur) | — |
| _Mesures | 0 | table d'accueil des mesures | — |

Relations (toutes *:1, filtrage unique, actives) :
`fct_registrations[vehicle_key] → dim_vehicle[vehicle_key]` · `fct_registrations[country_key] → dim_country[country_key]` ·
`fct_registrations[date_key] → dim_date[date_key]` · `fct_vehicle_records[vehicle_key] → dim_vehicle[vehicle_key]` ·
`fct_vehicle_records[provider_key] → dim_provider[provider_key]`.
Options : Date/heure automatique **désactivée**. Colonnes `*_key` des faits masquées.

## 2. Tableau de bord (3 pages)

| Page | Visuels | Champs |
|---|---|---|
| **Marché** | 4 cartes · histogramme · matrice · 3 segments | Immatriculations, Chiffre d'affaires, Prix moyen pondéré, Part électrique ; Marque (filtre ≠ Inconnu) × Immatriculations ; Marque × Pays × Part de marché (échelle de couleurs) ; Année, Pays, Catégorie |
| **Transition énergétique** | histogramme empilé 100 % · barres · courbe | Année × Famille d'énergie × Immatriculations (filtre Famille ∉ {Inconnue, Non renseignée}) ; Pays × Part électrique ; Année × Prix moyen pondéré |
| **Qualité des données** | 3 cartes · histogramme groupé · tableau | Taux de rattachement, Taux de rapprochement, % lignes en anomalie ; Fournisseur × (% lignes en anomalie, Taux de rapprochement) ; Fournisseur × Σ is_duplicate, is_missing_type_code, is_missing_price, is_power_outlier |

Couleurs : Thermique `#5F6B7A` · Hybride `#1F9EA8` · Électrique `#27509B` · Qualité/inconnu `#F08A24`.
Titres-conclusions proposés : « Les marques nationales dominent leur marché » · « L'électrique quadruple depuis 2021
(7,8 % → 32,3 %) » · « CarCatalog concentre 4 fois plus d'anomalies qu'AutoSpecs ».

## 3. Valeurs attendues

| Mesure | Toutes années | 2025 |
|---|---|---|
| Immatriculations | 11 372 951 | 2 101 029 |
| Chiffre d'affaires | 406 749 262 830 € | 88 017 863 040 € |
| Prix moyen pondéré | 35 765 € | 41 893 € |
| Prix moyen (faux) | 40 363 € | 45 979 € |
| Taux de rattachement | 92,4 % | 93,7 % |
| Part électrique | — | 32,3 % |
| Évolution N-1 (%) | — | -1,0 % |
| % véhicules multi-sources | 67,9 % | |
| Véhicules en conflit | 20 | |

Par fournisseur : CarCatalog 734 lignes, 32,3 % en anomalie, 86,6 % rapprochées, 15 doublons ;
AutoSpecs 849 lignes, 7,5 %, 74,2 %, 3 doublons. Part de marché 2025 : DE Volkswagen 29,9 %, FR Peugeot 38,9 %,
IT Fiat 35,3 %, ES Toyota 24,2 %, NL Tesla 33,6 %, BE Peugeot 22,2 %. Part électrique 2025 par pays :
NL 58,6 %, FR 42,5 %, BE 40,4 %, DE 33,6 %, ES 23,1 %, IT 17,3 %.

Ces valeurs sont calculées en SQL sur l'entrepôt avec les mêmes définitions que les mesures DAX
(voir `analyses/` et `tooling/validate.py`).

## 4. Procédure de reconstruction (Power BI Desktop, ≈ 25 min)

1. Options › Fichier actif › Chargement des données : décocher Date/heure automatique.
2. Accueil › Transformer les données › Gérer les paramètres › Nouveau : `DataFolder` (Texte), valeur = chemin du dossier
   `powerbi\data\` **avec la barre finale**.
3. Pour chaque bloc de `power_query.m` : Nouvelle source › Requête vide › Éditeur avancé › coller › nommer la requête
   comme la table (`dim_vehicle`, …).
4. Accueil › Entrer des données › table vide `_Mesures`.
5. Fermer et appliquer. Vue Modèle : créer/contrôler les 5 relations ; marquer `dim_date` ; trier `Mois` par `month` ;
   masquer les clés.
6. Coller les mesures de `measures.dax` (une par une, dans `_Mesures`) et appliquer les formats indiqués.
7. Construire les 3 pages (section 2), vérifier les valeurs (section 3).

## 5. Parcours alternatif (Power BI Service)

Même modèle et mêmes mesures. Étapes : Mon espace de travail › Nouveau › Modèle sémantique (ou Créer › Obtenir des données)
› Texte/CSV › charger les 6 fichiers › Power Query Online (mêmes transformations, la culture se règle dans
*Options du projet › Paramètres régionaux*) › « Créer un modèle sémantique uniquement » › Ouvrir le modèle › mode
Édition › relations, table de dates, mesures › Nouveau rapport. Le paramètre `DataFolder` est inutile (fichiers chargés).
**Non testé** faute de compte UCA dans l'environnement de préparation : à valider sur le tenant universitaire
(licence, paramètre admin « Users can edit data models in the Power BI service »).

## 6. Fichier PBIX / PBIP

**État au 7 décembre 2026 : non fourni.** Aucun fichier `.pbix` n'a été généré sans pouvoir l'ouvrir et le
vérifier dans Power BI Desktop (pas de faux fichier). Le corrigé exploitable est constitué de `power_query.m`,
`measures.dax`, des sections 1 à 4 (reconstruction ≈ 25 min) et des valeurs de contrôle de la section 3,
toutes calculées et vérifiées sur l'entrepôt. Étape suivante prévue avant le TP2 : construction et vérification
d'un PBIX dans Power BI Desktop (2.152, installé sur le poste de préparation).
