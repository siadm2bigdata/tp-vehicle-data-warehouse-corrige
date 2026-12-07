"""Génère le dépôt ÉTUDIANT à partir du dépôt corrigé (source unique de vérité).

    python tooling/build_public.py ../tp-vehicle-data-warehouse
    python tooling/build_public.py ../checkpoint_ex1 --solved ex1         # point de reprise
    python tooling/build_public.py ../checkpoint_ex2 --solved ex1,ex2

Conventions de marqueurs dans les fichiers .sql / .yml :
    -- @solution-begin exN   ...code corrigé...   -- @solution-end      (retiré côté étudiant)
    -- @starter: <ligne>                                                 (décommenté côté étudiant)
(en YAML, '#' remplace '--').

Le contenu de public/ est copié tel quel à la racine ; starter_overrides/ remplace
les fichiers correspondants (ex. seed incomplet de l'exercice 1).
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]

COPY = ["pyproject.toml", "uv.lock", "requirements.txt", ".python-version", ".gitignore", ".gitattributes",
        "dbt_project.yml", "profiles.yml", "data/raw", "seeds", "models", "macros", "tests", "analyses",
        "scripts/check_env.py", "scripts/query.py", "scripts/export_powerbi.py", "scripts/package_submission.py", ".devcontainer"]
PROCESS_SUFFIXES = {".sql", ".yml", ".yaml"}
BEGIN = re.compile(r"^\s*(--|#)\s*@solution-begin\s+(\w+)\s*$")
END = re.compile(r"^\s*(--|#)\s*@solution-end\s*$")
STARTER = re.compile(r"^(--|#) ?@starter:(.*)$")
# empreintes de solution qui ne doivent JAMAIS apparaître dans le dépôt étudiant (sauf --solved)
FINGERPRINTS = {
    "ex1": ["try_strptime(date_lancement", "replace(prix_catalogue, ','", "puissance_ch as integer) * 0.7355"],
    "ex2": ["c.key_type_code,\n", "then 'composite_key'"],
    "ex3": ["    where is_valid", "registration_month < date_trunc('month', v.launch_date)",
            "data_tests: [unique, not_null]\n      - name: vehicle_key\n        data_tests:\n          - not_null"],
    "ex4": ["qualify row_number() over (partition by country_name", "sum(f.revenue_eur) / sum(f.registrations)"],
}


def transform(text: str, solved: set[str]) -> str:
    out, in_block, keep_block, skip_starter = [], False, False, False
    lines = text.splitlines(keepends=True)
    for line in lines:
        bare = line.rstrip("\r\n")
        m = BEGIN.match(bare)
        if m:
            in_block, keep_block = True, m.group(2) in solved
            skip_starter = keep_block
            continue
        if END.match(bare):
            in_block = False
            continue
        if in_block:
            if keep_block:
                out.append(line)
            continue
        s = STARTER.match(bare)
        if s:
            if not skip_starter:
                out.append(s.group(2) + "\n")
            continue
        skip_starter = False
        out.append(line)
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dest")
    ap.add_argument("--solved", default="", help="exercices à laisser résolus, ex. ex1,ex2")
    args = ap.parse_args()
    solved = {s.strip() for s in args.solved.split(",") if s.strip()}
    dest = Path(args.dest).resolve()
    if dest == SRC or SRC in dest.parents:
        sys.exit("La destination doit être en dehors du dépôt corrigé.")

    if dest.exists():
        for child in dest.iterdir():
            if child.name in (".git", ".venv"):
                continue
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    dest.mkdir(parents=True, exist_ok=True)

    for item in COPY:
        src = SRC / item
        if not src.exists():
            continue
        target = dest / item
        if src.is_dir():
            shutil.copytree(src, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)

    for path in list(dest.rglob("*")):
        if path.is_file() and path.suffix in PROCESS_SUFFIXES and ".git" not in path.parts:
            text = path.read_text(encoding="utf-8")
            if "@solution" in text or "@starter" in text:
                path.write_text(transform(text, solved), encoding="utf-8", newline="\n")

    if not solved >= {"ex1"}:
        shutil.copytree(SRC / "starter_overrides", dest, dirs_exist_ok=True)
    shutil.copytree(SRC / "public", dest, dirs_exist_ok=True)

    # contrôle anti-fuite
    leaks = []
    for path in dest.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.suffix not in {".sql", ".yml", ".md", ".py", ".csv"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "@solution" in text or "@starter" in text:
            leaks.append(f"marqueur restant : {path}")
        for ex, prints in FINGERPRINTS.items():
            if ex in solved:
                continue
            for fp in prints:
                if fp in text:
                    leaks.append(f"solution {ex} visible dans {path.relative_to(dest)} : {fp[:50]!r}")
    for forbidden in ["generator", "tooling", "starter_overrides", "teacher", "solutions"]:
        if (dest / forbidden).exists():
            leaks.append(f"dossier interdit présent : {forbidden}")
    if leaks:
        print("\n".join(leaks))
        sys.exit("ÉCHEC : fuite de solution détectée.")
    print(f"Dépôt étudiant généré dans {dest} (exercices résolus : {sorted(solved) or 'aucun'}). Aucune fuite détectée.")


if __name__ == "__main__":
    main()
