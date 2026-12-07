"""Génère les deux corrigés DISTRIBUABLES aux étudiants (à publier après chaque TP).

    python tooling/build_corrections.py            # -> ../tp-vehicle-data-warehouse-corrige-tp1 et -tp2

- corrigé TP1 : le dépôt étudiant avec les exercices 1 à 4 résolus + docs/CORRIGE_TP1.md (réponses).
- corrigé TP2 : mesures DAX, requêtes Power Query, modèle, tableau de bord, valeurs attendues.
Exclus : générateur, vérité terrain, barème, outillage enseignant, notes et guides.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
DEST1 = SRC.parent / "tp-vehicle-data-warehouse-corrige-tp1"
DEST2 = SRC.parent / "tp-vehicle-data-warehouse-corrige-tp2"
FORBIDDEN = ["generator", "tooling", "starter_overrides", "BAREME", "truth_vehicle_versions", "GUIDE"]


def clean_dir(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for child in dest.iterdir():
        if child.name in (".git", ".venv"):
            continue
        shutil.rmtree(child) if child.is_dir() else child.unlink()


def check(dest: Path) -> None:
    for p in dest.rglob("*"):
        if ".git" in p.parts or ".venv" in p.parts:
            continue
        if any(f.lower() in p.as_posix().lower() for f in FORBIDDEN):
            sys.exit(f"Élément enseignant présent : {p}")
        if p.is_file() and p.suffix in {".md", ".sql", ".yml", ".py", ".dax", ".m"}:
            t = p.read_text(encoding="utf-8", errors="ignore")
            if "@solution" in t or "@starter" in t or re.search(r"bar[èe]me", t, re.I):
                sys.exit(f"Contenu enseignant dans {p}")


def build_tp1() -> None:
    subprocess.run([sys.executable, str(SRC / "tooling" / "build_public.py"), str(DEST1), "--solved", "ex1,ex2,ex3,ex4"],
                   check=True, stdout=subprocess.DEVNULL)
    answers = (SRC / "docs" / "REPONSES_TP1.md").read_text(encoding="utf-8")
    answers = answers.replace("# Réponses attendues — TP1", "# Corrigé TP1 — réponses commentées")
    (DEST1 / "docs" / "CORRIGE_TP1.md").write_text(answers, encoding="utf-8")
    readme = (DEST1 / "README.md").read_text(encoding="utf-8")
    banner = ("> ✅ **CORRIGÉ DU TP1** — tous les exercices sont résolus (`uv run dbt build` → `WARN=0 ERROR=0`).\n"
              "> Réponses commentées : [docs/CORRIGE_TP1.md](docs/CORRIGE_TP1.md). Les lignes modifiées sont repérables "
              "par comparaison avec le dépôt de départ.\n\n")
    readme = re.sub(r"^(# .+\n)", lambda m: m.group(1) + "\n" + banner, readme, count=1)
    readme = readme.replace("Au premier `dbt build`, il est **normal** d'obtenir `WARN=5` : ce sont les tests des exercices.\n"
                            "Votre objectif en fin de TP1 : **`WARN=0`, `ERROR=0`**.",
                            "Résultat attendu : **`PASS=53 WARN=0 ERROR=0`**.")
    (DEST1 / "README.md").write_text(readme, encoding="utf-8")
    check(DEST1)


def build_tp2() -> None:
    clean_dir(DEST2)
    (DEST2 / "powerbi").mkdir()
    for f in ["measures.dax", "power_query.m"]:
        shutil.copy2(SRC / "powerbi" / f, DEST2 / "powerbi" / f)
    doc = (SRC / "powerbi" / "README.md").read_text(encoding="utf-8")
    doc = doc.split("## 6. Fichier PBIX / PBIP")[0].rstrip() + "\n"
    doc = re.sub(r"\n> \*\*Fichier PBIX\*\*.*\n", "\n", doc)
    doc = doc.replace("# Corrigé TP2 — Power BI", "# Corrigé TP2 — Power BI (modèle, DAX, Power Query, tableau de bord)")
    doc = re.sub(r"\*\*Non testé\*\*.*?\n", "\n", doc, flags=re.S)
    (DEST2 / "README.md").write_text(doc.replace("`powerbi/`", "`powerbi/`"), encoding="utf-8")
    (DEST2 / ".gitattributes").write_text("* text=auto eol=lf\n", encoding="utf-8")
    check(DEST2)


if __name__ == "__main__":
    build_tp1()
    build_tp2()
    print(f"OK : {DEST1.name} et {DEST2.name} générés, aucun contenu enseignant détecté.")
