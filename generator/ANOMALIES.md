# Générateur de données — règles, hypothèses et statistiques

Script : `generate_data.py` (bibliothèque standard uniquement, graine `SEED = 20261207`, une graine dérivée par
source pour que la modification d'une source ne change pas les autres). Exécution : ~2 s.
Sorties : `data/raw/*.csv` (publiés) et `generator/output/` (vérité + statistiques, privés).

## 1. Référentiel « vérité »

- 13 marques, 57 modèles réels (noms publics), 4 catégories (Citadine, Compacte, Familiale, SUV).
- Une génération tous les 3 ans à partir de l'année de lancement (≤ 2025) ; chaque génération décline
  chaque énergie du modèle en 3 versions (Base, Confort, Premium).
- **945 versions**, chacune avec un code technique unique `TVC-xxxxxx`.
- Clé composite (marque, modèle, version, année de lancement, énergie) **unique par construction** (assertion).
- Puissance (kW) = base(catégorie, énergie) + bonus(version) + 5 kW par génération.
- Prix catalogue = base(catégorie) × facteur marque × facteur énergie × facteur version × 1,035^(année − 2019), arrondi « …90 ».
- Conversion ch ↔ kW : `ch = round(kW / 0,7355)` ; on vérifie que `round(ch × 0,7355) = kW` (conversion retour exacte).
- Cohérence : aucune immatriculation avant le mois de lancement ni après la fin de génération (sauf anomalie).

## 2. Fournisseurs

| | AutoSpecs Europe | CarCatalog France |
|---|---|---|
| Couverture | ≈ 90 % des versions | ≈ 75 % des versions |
| Format | `,` · anglais · kW · ISO | `;` · français · ch · JJ/MM/AAAA · virgule décimale |

### Anomalies injectées (probabilités)

**AutoSpecs** : code technique absent 4 % · espaces superflus dans la marque 3 % · puissance absente 1 % ·
prix absent 2 % · prix ×100 0,4 % · doublons exacts 1 %.

**CarCatalog** : marque en majuscules 25 %, alias (VW, MERCEDES, Mercedes Benz, CITROEN, Citroen, B.M.W.) 15 % ·
espaces autour de la marque 5 % · modèle en majuscules 20 % · version en majuscules 20 % · catégorie en minuscules 10 % ·
16 libellés d'énergie différents · énergie contradictoire (hybride déclaré « Essence ») 4 % des hybrides ·
énergie absente 1,5 % · code technique absent 20 %, mal formaté (`tvc004512`, `TVC 4512`) 50 % des présents,
**faux code** (code d'un autre véhicule) 0,8 % · puissance absente 2 %, ×10 0,5 % · année de lancement ±1 3 % ·
date absente 1 % · prix absent 3 %, ÷100 0,4 % · doublons exacts 2 %.

## 3. Immatriculations (EuroReg)

- 6 pays (FR, DE, IT, ES, BE, NL), mois de janvier 2020 à décembre 2025.
- Disponibilité d'une version dans un pays : 90 % sur le marché domestique / marques favorisées, 45 % ailleurs.
- Volume = 40 % du marché mensuel du pays (panel) × saisonnalité × creux COVID (mars-mai 2020) × tendance
  par énergie (diesel ↘, hybride ↗, électrique ↗↗) × affinités pays (NL électrique, IT diesel) × préférence nationale.
- Prix de transaction = catalogue × facteur pays × (1 − remise 2-12 %) × 1,01^(années depuis lancement).
- Sous-échantillonnage déterministe à 70 % des lignes (≈ 49 000 lignes).

Anomalies : format du mois `MM/AAAA` 15 % et `AAAA-MM-JJ` 10 % · pays en minuscules 3 %, nom anglais 2 % ·
code en minuscules 8 % · volume négatif 0,08 % · volume ×1000 (≥ 12 000) 0,08 % · mois décalé 2 à 8 mois avant le
lancement 0,2 % · codes inconnus `TVC-9xxxxx` 0,3 % · doublons exacts 0,5 %.

## 4. Statistiques générées (extrait de `output/generation_stats.json`)

| | Valeur |
|---|---|
| Versions (vérité) | 945 |
| Lignes AutoSpecs / CarCatalog / immatriculations | 849 / 734 / 49 118 |
| Immatriculations « vraies » (avant anomalies) | voir `reg_true_registrations` |

Les valeurs attendues après transformation (corrigé dbt) sont dans `expected/expected_results.json`
et vérifiées par `tooling/validate.py`.

## 5. Hypothèses métier (documentées côté étudiants dans `docs/data_dictionary.md`)

Code technique = identifiant le plus fiable ; priorité AutoSpecs > CarCatalog ; puissance hors [30 ; 400] kW et
prix hors [5 000 ; 200 000] € aberrants ; volume > 10 000 aberrant ; immatriculation avant lancement = erreur ;
le flux couvre un panel (pas 100 % du marché).
