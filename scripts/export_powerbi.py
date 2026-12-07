"""Exporte les tables des marts vers des CSV lisibles par Power BI (TP2).

Usage :  uv run python scripts/export_powerbi.py  [--out powerbi/data_from_my_dbt]

Les CSV sont en UTF-8, séparateur virgule, montants en euros entiers (aucun problème
de séparateur décimal avec un Power BI en français).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TABLES = ["dim_vehicle", "dim_country", "dim_provider", "dim_date", "fct_registrations", "fct_vehicle_records"]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "powerbi" / "data_from_my_dbt"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    db = ROOT / "vehicle_dw.duckdb"
    if not db.exists():
        raise SystemExit("Base introuvable : lancez d'abord 'dbt build'.")
    con = duckdb.connect(str(db), read_only=True)
    for t in TABLES:
        target = (out / f"{t}.csv").as_posix()
        con.sql(f"copy (select * from marts.{t} order by all) to '{target}' (header, delimiter ',')")
        n = con.sql(f"select count(*) from marts.{t}").fetchall()[0][0]
        print(f"{t:<22} {n:>7} lignes -> {target}")


if __name__ == "__main__":
    main()
