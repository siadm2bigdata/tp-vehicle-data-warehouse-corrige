# Dictionnaire de données

Toutes les données sont **fictives** et générées de façon reproductible. Seuls les noms de marques et de
modèles sont réels (information publique) ; identifiants, prix, volumes et fournisseurs sont inventés.

## Mini-glossaire (pas besoin de connaître les voitures)

| Terme | Explication simple | Exemple |
|---|---|---|
| Marque (*make*) | le constructeur | Renault, Toyota |
| Modèle (*model*) | le nom commercial d'une voiture | Clio, Yaris |
| Version / finition (*version*) | niveau d'équipement d'un modèle : ici toujours **Base**, **Confort** ou **Premium** | Clio Confort |
| Énergie (*energy*) | ce qui fait avancer la voiture | Essence, Diesel, Hybride, Hybride rechargeable, Électrique |
| Famille d'énergie | regroupement en 3 familles | Thermique (essence, diesel), Hybride (les deux hybrides), Électrique |
| Puissance | « force » du moteur, en **kW** (kilowatts) ou en **ch** (chevaux) | 100 kW = 136 ch ; **1 ch = 0,7355 kW** |
| Catégorie | taille / type de voiture | Citadine (petite), Compacte, Familiale, SUV |
| Date / année de lancement | début de commercialisation de la version | 2022 |
| Code technique (*type_code*) | identifiant unique d'une version, comme un code-barres | `TVC-004512` |
| Prix catalogue | prix officiel affiché | 23 490 € |
| Immatriculation | enregistrement officiel d'une voiture neuve : c'est notre mesure des **ventes** | 312 Clio Confort essence en France en mars 2024 |
| Prix de transaction | prix réellement payé (souvent inférieur au catalogue, remises) | 21 900 € |

**Version de véhicule** = la combinaison *marque + modèle + version + énergie + année de lancement*.
Exemple : *Peugeot 208 Confort Électrique lancée en 2022*. C'est le niveau de détail de nos catalogues.

## Les sources (`data/raw/`)

### `autospecs_vehicles.csv` — fournisseur AutoSpecs Europe
Séparateur `,` · ~850 lignes · 1 ligne = 1 version de véhicule · anglais · puissance en kW · dates ISO.

| Colonne | Description | Exemple |
|---|---|---|
| as_vehicle_id | identifiant interne AutoSpecs | AS00042 |
| type_code | code technique (parfois vide) | TVC-004512 |
| make | marque | Renault |
| model | modèle | Clio |
| version | finition | Confort |
| energy | code énergie | PETROL, DIESEL, HYBRID, PLUGIN_HYBRID, ELECTRIC |
| power_kw | puissance en kW | 85 |
| category | catégorie | Citadine |
| launch_date | date de lancement (AAAA-MM-JJ) | 2022-03-01 |
| list_price_eur | prix catalogue en € | 23490 |

### `carcatalog_vehicles.csv` — fournisseur CarCatalog France
Séparateur `;` · ~730 lignes · 1 ligne = 1 version de véhicule · français · puissance en ch · dates JJ/MM/AAAA.

| Colonne | Description | Exemple |
|---|---|---|
| ref_carcat | identifiant interne CarCatalog | CC-00123 |
| code_type | code technique **saisi à la main** | TVC-004512, tvc004512, TVC 4512 |
| marque | marque (casse et alias variables) | RENAULT, VW, Citroen |
| modele | modèle | CLIO |
| finition | version | CONFORT |
| categorie | catégorie | suv |
| carburant | énergie en texte libre | Essence, Gazole, 100% électrique |
| puissance_ch | puissance en chevaux | 116 |
| date_lancement | date de lancement | 15/03/2022 |
| prix_catalogue | prix avec virgule décimale | 23490,00 |

### `registrations.csv` — flux d'immatriculations EuroReg
Séparateur `,` · ~49 000 lignes · 6 pays (FR, DE, IT, ES, BE, NL) · janvier 2020 à décembre 2025.

| Colonne | Description | Exemple |
|---|---|---|
| registration_month | mois (plusieurs formats !) | 2024-03, 03/2024, 2024-03-01 |
| country | pays (code ou nom anglais) | FR, fr, France |
| type_code | code technique de la version immatriculée | TVC-004512 |
| registrations | nombre d'immatriculations du mois | 312 |
| avg_price_eur | prix moyen de transaction en € | 21900 |

**Grain attendu** : 1 ligne = 1 code technique × 1 pays × 1 mois.

## Relations entre sources

```mermaid
flowchart LR
    A[AutoSpecs<br/>type_code] -- "même code technique<br/>(après normalisation)" --- B[CarCatalog<br/>code_type]
    A -- "ou clé composite<br/>marque|modèle|version|année|énergie" --- B
    R[EuroReg<br/>type_code] -- "code technique" --> V[(véhicule consolidé)]
    A --> V
    B --> V
```

- Un même véhicule peut être présent chez **les deux** fournisseurs, chez **un seul**, ou chez **aucun**.
- Le flux d'immatriculations ne connaît que le **code technique** : un véhicule sans code connu ne peut pas être rattaché.
- Les deux fournisseurs peuvent être **en désaccord** (énergie, année...) : il faut une règle de priorité.

## Hypothèses métier

1. Le code technique, quand il est présent et bien formé, est l'identifiant le plus fiable.
2. AutoSpecs est prioritaire sur CarCatalog pour les attributs descriptifs (seed `ref_providers`).
3. Une puissance hors de [30 ; 400] kW ou un prix hors de [5 000 ; 200 000] € est considéré comme aberrant.
4. Un volume mensuel d'immatriculations > 10 000 pour une version dans un pays est aberrant (maximum plausible ≈ 4 300).
5. Une immatriculation antérieure au mois de lancement du véhicule est une erreur.
6. Le flux EuroReg couvre un panel de concessionnaires, pas 100 % du marché réel.

## Seeds (`seeds/`)

| Seed | Rôle |
|---|---|
| ref_make_aliases | variantes de marques en majuscules → marque standard (`VW` → `Volkswagen`) |
| ref_energy_mapping | libellés d'énergie bruts en minuscules → code standard (`gazole` → `DIESEL`) |
| ref_energies | code énergie → libellé français et famille |
| ref_countries | pays : code, nom français, nom anglais |
| ref_providers | fournisseurs et ordre de priorité |
