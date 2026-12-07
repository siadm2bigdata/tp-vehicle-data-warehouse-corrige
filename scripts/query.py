"""Exécute une requête SQL sur l'entrepôt DuckDB (lecture seule) et affiche le résultat.

Exemples :
    uv run python scripts/query.py "select count(*) from marts.dim_vehicle"
    uv run python scripts/query.py --file analyses/q01_market_leaders.sql
    uv run python scripts/query.py --tables          # liste les tables/vues disponibles

Pour les fichiers d'analyses/ contenant {{ ref('...') }}, le script remplace
ref('modele') par le nom qualifié (schema.modele) : pas besoin de compiler avec dbt.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "vehicle_dw.duckdb"


def resolve_refs(sql: str, con) -> str:
    """Remplace {{ ref('x') }} par schema.x en cherchant l'objet dans la base."""
    objects = dict(con.sql("select table_name, table_schema from information_schema.tables").fetchall())

    def repl(match):
        name = match.group(1)
        if name not in objects:
            raise SystemExit(f"Objet introuvable dans la base : {name}. Avez-vous lancé 'dbt build' ?")
        return f"{objects[name]}.{name}"

    return re.sub(r"\{\{\s*ref\(\s*['\"]([\w]+)['\"]\s*\)\s*\}\}", repl, sql)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # affichage correct sous Windows
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sql", nargs="?", help="requête SQL entre guillemets")
    ap.add_argument("--file", "-f", help="fichier .sql à exécuter")
    ap.add_argument("--tables", action="store_true", help="lister les tables et vues")
    ap.add_argument("--limit", type=int, default=50, help="nombre maximum de lignes affichées")
    args = ap.parse_args()
    if args.file:
        args.file = str(Path(args.file).resolve())

    if not DB.exists():
        raise SystemExit("Base introuvable : lancez d'abord 'dbt build' à la racine du projet.")
    os.chdir(ROOT)  # les vues de staging lisent data/raw/... en chemin relatif
    con = duckdb.connect(str(DB), read_only=True)

    if args.tables:
        sql = ("select table_schema as schema, table_name as name, table_type as type "
               "from information_schema.tables order by 1, 2")
    elif args.file:
        sql = Path(args.file).read_text(encoding="utf-8")
    elif args.sql:
        sql = args.sql
    else:
        ap.print_help()
        return

    sql = resolve_refs(sql, con).strip().rstrip(";")
    con.sql(sql).show(max_rows=args.limit, max_width=200)


if __name__ == "__main__":
    main()
