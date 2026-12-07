# Installation et dépannage

Objectif : un poste prêt en **10 minutes**, sans compte cloud, sans Docker, sans droits administrateur.

| Outil | Rôle | Obligatoire |
|---|---|---|
| git | cloner le dépôt | oui (sinon : bouton *Code > Download ZIP* sur GitHub) |
| uv | installe Python 3.12 et les dépendances verrouillées | recommandé |
| VS Code | éditeur (extension conseillée : *dbt Power User*, facultative) | conseillé |
| Power BI Desktop | TP2 uniquement, Windows uniquement | voir [TP2](TP2_enonce.md) |

Versions testées : Python 3.12 · dbt-core 1.11.17 · dbt-duckdb 1.11.1 · duckdb 2.0.1.
Python 3.11 à 3.13 fonctionne (duckdb 2.x exige Python ≥ 3.11).

---

## 1. Installer uv

**Windows 10 / 11 (PowerShell, sans droits admin)**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
# fermer puis rouvrir le terminal, puis :
uv --version
```

**Linux (Ubuntu...) et macOS (Intel et Apple Silicon)**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
# fermer puis rouvrir le terminal, puis :
uv --version
```

Alternative si le script est bloqué : `pip install uv` (ou `brew install uv` sur macOS).

## 2. Récupérer le projet et installer les dépendances

```bash
git clone https://github.com/siadm2bigdata/tp-vehicle-data-warehouse.git
cd tp-vehicle-data-warehouse
uv sync
uv run python scripts/check_env.py
```

`uv sync` télécharge si besoin Python 3.12 puis installe exactement les versions de `uv.lock`
(environ 1 minute, ~150 Mo). Tout est installé dans le dossier `.venv/` du projet : rien n'est modifié
sur le reste de votre machine. Pour tout désinstaller : supprimer le dossier du projet.

## 3. Vérifier dbt

```bash
uv run dbt debug     # doit se terminer par « All checks passed! »
uv run dbt build     # 1er lancement : WARN=5 attendus (exercices), ERROR=0
```

---

## Plan B — sans uv : environnement virtuel classique

Nécessite Python 3.11, 3.12 ou 3.13 déjà installé.

**Windows (PowerShell)**
```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1          # si refusé : Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
python scripts/check_env.py
dbt debug
```

**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/check_env.py
dbt debug
```

Avec ce plan B, tapez les commandes **sans** le préfixe `uv run` (l'environnement est activé).

## Plan C — aucune installation possible sur votre poste

1. **Binôme** : travaillez sur le poste d'un camarade (le parcours est conçu pour être fait à deux).
2. **GitHub Codespaces** (navigateur, compte GitHub gratuit) : bouton *Code > Codespaces > Create codespace*.
   Le dépôt contient une configuration `.devcontainer` qui installe tout automatiquement ; tapez ensuite
   `uv run dbt build` dans le terminal du navigateur.

---

## Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `uv` n'est pas reconnu | terminal ouvert avant l'installation | fermer / rouvrir le terminal ; sinon `python -m pip install uv` puis `python -m uv sync` |
| `dbt` n'est pas reconnu | environnement non activé | utiliser `uv run dbt ...` |
| `.venv\Scripts\Activate.ps1 cannot be loaded` | politique d'exécution PowerShell | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` ou utiliser `uv run` |
| `IO Error: Could not set lock on file vehicle_dw.duckdb` | la base est ouverte ailleurs (2e terminal, DBeaver, script) | fermer l'autre programme puis relancer |
| `Could not find profile named 'vehicle_dw'` | commande lancée hors de la racine du projet | `cd` dans le dossier qui contient `dbt_project.yml` |
| `No such file or directory: data/raw/...` | idem (chemins relatifs) | lancer dbt depuis la racine du projet |
| caractères bizarres (`Ã©`) dans le terminal Windows | encodage de la console | sans conséquence sur les données ; `chcp 65001` corrige l'affichage |
| erreurs aléatoires de verrouillage sous OneDrive | synchronisation OneDrive | cloner dans un dossier local, ex. `C:\tp\` |
| `uv sync` bloqué (proxy / Wi-Fi) | réseau universitaire | réessayer sur eduroam / partage de connexion ; sinon plan B ou C |
| `Python 3.14` détecté avec le plan B | version trop récente | installer Python 3.12 ou utiliser uv |
| Mac : `xcrun: error: invalid active developer path` lors de `git` | outils Xcode absents | `xcode-select --install` |

Toujours bloqué ? Lancez `uv run python scripts/check_env.py` et montrez le résultat à l'enseignant.
