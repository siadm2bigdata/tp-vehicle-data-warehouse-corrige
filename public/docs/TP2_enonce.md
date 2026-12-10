# TP2 — Exploiter le Vehicle Data Warehouse avec Power BI

**Durée : 2 h** (1 h de cours avec manipulations guidées + 1 h de construction du tableau de bord)
**Livrable** : `TP2_PowerBI_NOM_Prenom_GROUPE.pbix` avec `GROUPE` = `G1-INFO` ou `G2-MATHS`
(ex. `TP2_PowerBI_DUPONT_Marie_G1-INFO.pbix`), à envoyer par e-mail à **merouane.bennaceur@ext.uca.fr** (objet : `TP2 - NOM Prenom - GROUPE`).
**Date limite : dimanche 13 décembre 2026 à 23h59** (exercices à terminer à la maison ; aucun rendu accepté après).
**Travail individuel** : deux rendus identiques (ou quasi identiques) = **0 pour les deux étudiants**.
Parcours Service : `TP2_PowerBI_NOM_Prenom_GROUPE.pdf` (*Exporter › PDF*) + lien du rapport.

## Contexte

Votre entrepôt est construit (TP1). La direction d'AutoLens Data veut maintenant **un tableau de bord** pour
répondre elle-même à ses questions, sans écrire de SQL. Vous allez :

1. charger les tables du schéma en étoile dans Power BI et les préparer avec **Power Query** ;
2. construire le **modèle sémantique** (relations, table de dates, colonnes masquées) ;
3. écrire les **mesures DAX** qui traduisent les indicateurs métier ;
4. construire un tableau de bord **lisible et orienté décision** de 3 pages.

## Données

| Option | Dossier | Quand l'utiliser |
|---|---|---|
| Vos données | `powerbi/data_from_my_dbt/` (créé par `uv run python scripts/export_powerbi.py`) | votre TP1 passe avec `WARN=0` |
| Données de secours | `powerbi/data/` | TP1 inachevé, ou en cas de doute |

Six fichiers CSV (UTF-8, séparateur virgule, montants entiers) : `dim_vehicle`, `dim_country`, `dim_date`,
`dim_provider`, `fct_registrations`, `fct_vehicle_records`.

## Choisir son parcours (Windows / macOS / Linux)

| Parcours | Pour qui | Ce qui change |
|---|---|---|
| **A — Power BI Desktop** (recommandé) | Windows 10/11, ou poste Windows de la salle | parcours complet décrit ci-dessous |
| **B — Power BI Service** (navigateur) | macOS / Linux, avec un compte universitaire Microsoft 365 donnant accès à Power BI | voir l'annexe B ; certaines options diffèrent |
| **C — Binôme** | aucun des deux possible | travaillez sur le poste Windows d'un camarade, chacun rend son fichier |

> ⚠️ Power BI Desktop n'existe **que sous Windows**. Power BI Service n'est **pas** un équivalent complet :
> il permet Power Query, les relations, les mesures DAX et les rapports dans le navigateur, mais son accès dépend
> de la licence et des paramètres du compte universitaire. **Testez la connexion à
> [app.powerbi.com](https://app.powerbi.com) avant la séance.**

---

## Heure 1 — Cours et manipulations guidées

### Manip A — Importer et préparer les données (Power Query) ≈ 12 min

1. Ouvrir Power BI Desktop → *Fichier › Options et paramètres › Options › Fichier actif › Chargement des données* :
   **décocher « Date/heure automatique »** (on utilisera notre propre table de dates).
2. *Accueil › Obtenir des données › Texte/CSV* → `dim_vehicle.csv` → **Transformer les données**.
   Répéter pour les 6 fichiers (ou : *Nouvelle source › Texte/CSV* depuis Power Query).
3. Pour chaque table, vérifier l'origine du fichier : **65001 : Unicode (UTF-8)** (sinon `Électrique` devient `Ã‰lectrique`).
4. Types de données (icône à gauche du nom de colonne) :
   - toutes les colonnes `*_key` : **Texte**, sauf `date_key` : **Nombre entier** ;
   - `date`, `launch_date` : **Date** ;
   - `registrations`, `revenue_eur`, `avg_price_eur`, `list_price_eur`, `power_kw` : **Nombre entier** ;
   - `is_multi_source`, `has_conflict`, `is_matched_other_provider`, `has_quality_issue` : **Vrai/Faux**.
   > 💡 Si une conversion échoue, utilisez *Modifier le type › Utilisation des paramètres régionaux… › Anglais (États-Unis)* :
   > les fichiers sont au format international.
5. Renommer en langage métier : dans `dim_vehicle` : `make` → **Marque**, `category` → **Catégorie**,
   `energy_family` → **Famille d'énergie** ; dans `dim_country` : `country_name` → **Pays** ;
   dans `dim_provider` : `provider_name` → **Fournisseur** ; dans `dim_date` : `year` → **Année**, `month_name` → **Mois**.
6. Dans `dim_vehicle` : *Ajouter une colonne › Colonne conditionnelle* **Tranche de prix** :
   `list_price_eur` < 25000 → `1. < 25 k€` ; < 40000 → `2. 25-40 k€` ; sinon `3. ≥ 40 k€`.
7. **Fermer et appliquer**.

✅ Attendu : 6 tables chargées ; `fct_registrations` = **48 697** lignes ; `dim_vehicle` = **929** lignes.

### Manip B — Construire le modèle sémantique ≈ 8 min

1. *Vue Modèle* : supprimer les relations détectées automatiquement si elles sont fausses.
2. Créer les relations **plusieurs-à-un (*:1), filtrage unique** depuis les faits vers les dimensions :

   | De (plusieurs) | Vers (un) |
   |---|---|
   | `fct_registrations[vehicle_key]` | `dim_vehicle[vehicle_key]` |
   | `fct_registrations[country_key]` | `dim_country[country_key]` |
   | `fct_registrations[date_key]` | `dim_date[date_key]` |
   | `fct_vehicle_records[vehicle_key]` | `dim_vehicle[vehicle_key]` |
   | `fct_vehicle_records[provider_key]` | `dim_provider[provider_key]` |

3. `dim_date` : clic droit › **Marquer comme table de dates** › colonne `date`.
4. `dim_date[Mois]` : *Trier par colonne* › `month`.
5. Masquer (clic droit › *Masquer dans la vue rapport*) toutes les colonnes `*_key` des tables de faits.
6. Créer une table vide pour ranger les mesures : *Accueil › Entrer des données* › nommer la table **_Mesures** › Charger.

✅ Attendu : un schéma en étoile (constellation) identique à celui du TP1.

### Manip C — Premières mesures DAX ≈ 7 min

Sélectionner la table `_Mesures` › *Nouvelle mesure* :

```DAX
Immatriculations = SUM ( fct_registrations[registrations] )
Chiffre d'affaires = SUM ( fct_registrations[revenue_eur] )
Prix moyen pondéré = DIVIDE ( [Chiffre d'affaires], [Immatriculations] )
Prix moyen (faux) = AVERAGE ( fct_registrations[avg_price_eur] )
```

Placez les 4 mesures dans un visuel *Carte (plusieurs lignes)* et un segment sur `dim_date[Année]`.

✅ Attendu (toutes années) : **11 372 951** immatriculations ; prix moyen pondéré ≈ **35 765 €** ;
le « prix moyen (faux) » affiche ≈ 40 363 €. **Pourquoi cet écart ?**

---

## Heure 2 — Construire le tableau de bord

### Exercice 1 — Les mesures métier (≈ 15 min)

Écrivez les mesures suivantes (noms imposés). Les indices DAX sont en fin de document.

| Mesure | Définition métier |
|---|---|
| `Immatriculations rattachées` | immatriculations dont le véhicule est connu (`vehicle_key` ≠ "-1") |
| `Taux de rattachement` | immatriculations rattachées / immatriculations |
| `Immatriculations électriques` | immatriculations de la famille d'énergie « Électrique » |
| `Part électrique` | immatriculations électriques / immatriculations **rattachées** |
| `Part de marché` | immatriculations / immatriculations rattachées **toutes marques confondues** (même pays, même période) |
| `Immatriculations N-1` | immatriculations de la même période l'année précédente |
| `Évolution N-1 (%)` | (immatriculations − N-1) / N-1 |
| `Lignes reçues` | nombre de lignes de `fct_vehicle_records` |
| `% lignes en anomalie` | lignes avec `has_quality_issue` = vrai / lignes reçues |
| `Taux de rapprochement` | lignes avec `is_matched_other_provider` = vrai / lignes reçues |

Formats : pourcentages avec 1 décimale ; euros sans décimale ; séparateur de milliers.

**Valeurs de contrôle** (segment Année = 2025, aucun autre filtre) :

| Mesure | Valeur attendue |
|---|---|
| Immatriculations | 2 101 029 |
| Prix moyen pondéré | 41 893 € |
| Part électrique | 32,3 % |
| Taux de rattachement | 93,7 % |
| Évolution N-1 (%) | -1,0 % |

### Exercice 2 — Page « Marché » (≈ 15 min)

Question : *quels constructeurs dominent, et comment évolue le marché ?*

- 4 cartes : Immatriculations, Chiffre d'affaires, Prix moyen pondéré, Part électrique ;
- histogramme : Immatriculations par **Marque** (exclure « Inconnu » via le volet Filtres) ;
- matrice : **Marque** × **Pays** avec la mesure **Part de marché** + mise en forme conditionnelle (échelle de couleurs) ;
- segments : Année, Pays, Catégorie.

✅ Contrôle : en 2025, en Allemagne, la marque leader a une part de marché ≈ 30 %.

### Exercice 3 — Page « Transition énergétique » (≈ 12 min)

Question : *l'électrique progresse-t-il, où, et avec quel effet sur les prix ?*

- histogramme empilé 100 % : Immatriculations par **Année** et **Famille d'énergie** ;
- graphique à barres : **Part électrique** par **Pays** ;
- graphique en courbes : **Prix moyen pondéré** par **Année** ;
- titre de page rédigé comme une **conclusion** (ex. « L'électrique triple entre 2021 et 2025 »).

### Exercice 4 — Page « Qualité des données » (≈ 12 min)

Question : *peut-on faire confiance aux chiffres ? quel fournisseur pose problème ?*

- cartes : Taux de rattachement, Taux de rapprochement, % lignes en anomalie ;
- histogramme groupé : `% lignes en anomalie` et `Taux de rapprochement` par **Fournisseur** ;
- tableau : par Fournisseur, somme de `is_duplicate`, `is_missing_type_code`, `is_missing_price`, `is_power_outlier`.

✅ Contrôle : CarCatalog ≈ 32 % de lignes en anomalie, AutoSpecs ≈ 7,5 %.

### Exercice 5 — Conclure (≈ 5 min)

Ajoutez sur chaque page une zone de texte de **2 phrases** : ce qu'un directeur doit retenir et la décision possible.

### Bonus

- Info-bulle personnalisée (page *Info-bulle*) sur l'histogramme des marques ;
- **Extraction** (drill-through) d'une marque vers une page de détail de ses modèles ;
- **Signets** : bascule « Volumes » / « Parts » ;
- mesure `Top marque` renvoyant la marque leader du contexte (`TOPN` ou `MAXX`) ;
- thème personnalisé (*Affichage › Thèmes › Personnaliser*).

## Grille de relecture de votre tableau de bord

- [ ] Chaque page répond à **une** question, écrite en titre.
- [ ] Pas plus de 6-7 visuels par page ; alignements propres.
- [ ] Les nombres ont un format (milliers, €, %).
- [ ] Aucune moyenne de moyennes ; les parts sont calculées avec `DIVIDE`.
- [ ] Le membre « Inconnu » est traité explicitement (exclu ou affiché comme indicateur de qualité).
- [ ] Les couleurs ont un sens (même couleur = même famille d'énergie sur toutes les pages).

---

## Annexe B — Parcours Power BI Service (macOS / Linux)

> À vérifier avant la séance : connexion à [app.powerbi.com](https://app.powerbi.com) avec votre compte universitaire,
> présence de « Mon espace de travail », possibilité de créer un modèle sémantique.

1. *Mon espace de travail › + Nouvel élément › Modèle sémantique* (ou *Créer › Obtenir des données*).
2. Connecteur **Texte/CSV** › *Charger un fichier* › sélectionner les CSV un par un (ou les déposer sur OneDrive
   et utiliser le connecteur OneDrive).
3. Power Query Online : mêmes étapes de typage, renommage et colonne conditionnelle que la Manip A.
4. Choisir **Créer un modèle sémantique uniquement**, puis *Ouvrir le modèle sémantique* › **mode Édition** :
   relations (glisser une colonne sur une autre ou *Gérer les relations*), *Marquer comme table de dates*,
   *Nouvelle mesure* (DAX identique).
5. *Nouveau rapport* : construire les 3 pages comme dans les exercices. Les modifications du modèle sont
   enregistrées automatiquement (pas d'annulation possible : soyez prudent).

Différences notables avec Desktop : pas de fichier `.pbix` local (le livrable est le lien du rapport ou une capture PDF
via *Exporter › PDF*), quelques options de modélisation absentes, dépendance au réseau et au compte.

## Annexe — Indices DAX

<details><summary>Filtrer une mesure</summary>

`CALCULATE ( [Mesure], Table[Colonne] = "valeur" )`
</details>
<details><summary>Ignorer un filtre (part de marché)</summary>

`REMOVEFILTERS ( dim_vehicle )` dans un `CALCULATE` supprime les filtres de la marque, du modèle, etc.
</details>
<details><summary>Période précédente</summary>

`SAMEPERIODLASTYEAR ( dim_date[date] )` — nécessite une table de dates marquée.
</details>
<details><summary>Division sûre</summary>

`DIVIDE ( numérateur, dénominateur )` renvoie vide au lieu d'une erreur si le dénominateur est 0.
</details>
