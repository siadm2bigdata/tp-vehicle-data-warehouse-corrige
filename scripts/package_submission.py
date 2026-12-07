"""Prépare l'archive de rendu du TP1 avec un nom normalisé.

Usage (à la racine du projet) :
    uv run python scripts/package_submission.py --nom DUPONT --prenom Marie --groupe G1-INFO
    uv run python scripts/package_submission.py --nom MARTIN --prenom Paul --groupe G2-MATHS

Crée  rendus/TP1_DUPONT_Marie_G1-INFO.zip  contenant votre code (models, seeds, tests, analyses, macros, YAML)
et un résumé du dernier `dbt build`. Les dossiers lourds (.venv, target, base DuckDB) sont exclus.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = ["models", "seeds", "tests", "analyses", "macros", "dbt_project.yml", "profiles.yml"]
GROUPS = ["G1-INFO", "G2-MATHS"]


def clean(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9-]", "", text.replace(" ", "-"))


def build_summary() -> str:
    rr = ROOT / "target" / "run_results.json"
    if not rr.exists():
        return "Aucun dbt build trouvé (lancez `uv run dbt build` avant de rendre).\n"
    data = json.loads(rr.read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    lines = []
    for r in data.get("results", []):
        status = str(r["status"]).lower()
        counts[status] = counts.get(status, 0) + 1
        if status in ("warn", "error", "fail"):
            lines.append(f"  {status.upper():5} {r['unique_id']}")
    head = " ".join(f"{k.upper()}={v}" for k, v in sorted(counts.items()))
    return f"Dernier dbt build : {data['metadata']['generated_at']}\n{head}\n" + "\n".join(lines) + "\n"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--nom", required=True)
    ap.add_argument("--prenom", required=True)
    ap.add_argument("--groupe", required=True, choices=GROUPS)
    args = ap.parse_args()

    name = f"TP1_{clean(args.nom).upper()}_{clean(args.prenom).capitalize()}_{args.groupe}"
    out_dir = ROOT / "rendus"
    out_dir.mkdir(exist_ok=True)
    target = out_dir / f"{name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for item in INCLUDE:
            p = ROOT / item
            files = [p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file())
            for f in files:
                z.write(f, f"{name}/{f.relative_to(ROOT).as_posix()}")
        z.writestr(f"{name}/RESULTATS_DBT.txt", build_summary())
        z.writestr(f"{name}/INFOS.txt", f"{args.nom} {args.prenom} - {args.groupe} - {datetime.now():%Y-%m-%d %H:%M}\n")
    print(f"Archive prête : {target}  ({target.stat().st_size // 1024} Ko)")
    print(f"Envoyez ce fichier par e-mail à merouane.bennaceur@ext.uca.fr (objet : TP1 - {args.nom} {args.prenom} - {args.groupe}).")


if __name__ == "__main__":
    main()
