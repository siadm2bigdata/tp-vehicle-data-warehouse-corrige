"""Vérifie que le poste est prêt pour le TP (Windows / Linux / macOS).

Usage :  uv run python scripts/check_env.py      (ou  python scripts/check_env.py  dans le venv)
"""
from __future__ import annotations

import importlib.metadata as md
import os
import platform
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {"dbt-core": "1.11.17", "dbt-duckdb": "1.11.1", "duckdb": "2.0.1"}
DATA_FILES = ["autospecs_vehicles.csv", "carcatalog_vehicles.csv", "registrations.csv"]

results: list[tuple[str, bool, str]] = []


def check(label: str, ok: bool, detail: str = "", warn_only: bool = False, info: str = "") -> None:
    status = "OK" if ok else ("!!" if warn_only else "KO")
    results.append((label, status, info if ok else detail))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"Système : {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python  : {sys.version.split()[0]}  ->  {sys.executable}")
    print(f"Projet  : {ROOT}\n")

    v = sys.version_info
    check("Python 3.11 à 3.13", (3, 11) <= (v.major, v.minor) <= (3, 13), f"version détectée {v.major}.{v.minor}")
    in_venv = sys.prefix != sys.base_prefix
    check("Environnement virtuel actif", in_venv, "lancez via 'uv run ...' ou activez .venv", warn_only=True)

    for pkg, expected in EXPECTED.items():
        try:
            got = md.version(pkg)
            check(f"Paquet {pkg}=={expected}", got == expected, f"installé : {got}", warn_only=True)
        except md.PackageNotFoundError:
            check(f"Paquet {pkg}=={expected}", False, "non installé -> uv sync")

    dbt_exe = shutil.which("dbt")
    check("Commande dbt disponible", dbt_exe is not None, "dbt introuvable dans le PATH (venv non activé ?)",
          warn_only=True)

    for f in DATA_FILES:
        p = ROOT / "data" / "raw" / f
        check(f"Fichier data/raw/{f}", p.exists() and p.stat().st_size > 1000, "fichier manquant ou vide")

    for f in ["dbt_project.yml", "profiles.yml"]:
        check(f"Fichier {f}", (ROOT / f).exists(), "lancez le script depuis la racine du dépôt cloné")

    try:
        with tempfile.NamedTemporaryFile(dir=ROOT, delete=True):
            pass
        check("Droits d'écriture dans le dossier du projet", True)
    except OSError as exc:
        check("Droits d'écriture dans le dossier du projet", False, str(exc))

    root_str = str(ROOT)
    check("Chemin sans OneDrive", "onedrive" not in root_str.lower(),
          "OneDrive peut verrouiller la base DuckDB : préférez un dossier local (ex. C:\\tp)", warn_only=True)
    check("Chemin sans caractères accentués", root_str.isascii(),
          "un chemin avec accents peut gêner certains outils", warn_only=True)

    try:
        import duckdb

        con = duckdb.connect()
        n = con.sql(f"select count(*) from read_csv('{(ROOT / 'data' / 'raw' / 'registrations.csv').as_posix()}')").fetchall()[0][0]
        check("DuckDB lit les CSV", n > 1000, "lecture incomplète", info=f"{n} lignes lues dans registrations.csv")
    except Exception as exc:  # noqa: BLE001
        check("DuckDB lit les CSV", False, str(exc)[:200])

    width = max(len(r[0]) for r in results) + 2
    for label, status, detail in results:
        print(f"[{status}] {label.ljust(width)} {detail}")
    failed = [r for r in results if r[1] == "KO"]
    print("\n" + ("Tout est prêt : lancez 'dbt debug' puis 'dbt build'." if not failed
                  else f"{len(failed)} problème(s) bloquant(s) : voir docs/installation.md (section Dépannage)."))
    if os.name == "nt" and not failed:
        print("Astuce Windows : si 'dbt' n'est pas reconnu, utilisez 'uv run dbt ...'.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
