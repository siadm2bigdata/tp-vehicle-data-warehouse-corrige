"""Validation automatique de bout en bout (à lancer avant chaque séance).

    uv run python tooling/validate.py            # vérifie tout
    uv run python tooling/validate.py --update   # régénère expected/expected_results.json

Étapes :
 1. régénère les données et vérifie qu'elles sont identiques (déterminisme / empreintes SHA-256) ;
 2. dbt build du corrigé : 0 WARN, 0 ERROR ;
 3. compare les indicateurs métier à expected/expected_results.json ;
 4. génère le dépôt étudiant dans un dossier temporaire et vérifie l'état de départ attendu ;
 5. génère les points de reprise ex1 -> ex4 et vérifie que les avertissements disparaissent un à un.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = ROOT / "expected" / "expected_results.json"

STATS_SQL = {
    "rows_autospecs": "select count(*) from staging.stg_autospecs__vehicles",
    "rows_carcatalog": "select count(*) from staging.stg_carcatalog__vehicles",
    "rows_registrations_raw": "select count(*) from staging.stg_euroreg__registrations",
    "carcatalog_null_power_kw": "select count(*) from staging.stg_carcatalog__vehicles where power_kw is null",
    "carcatalog_null_launch_date": "select count(*) from staging.stg_carcatalog__vehicles where launch_date is null",
    "carcatalog_null_price": "select count(*) from staging.stg_carcatalog__vehicles where list_price_eur is null",
    "records_deduplicated": "select count(*) from intermediate.int_vehicle_records__matched",
    "match_method_counts": "select match_method, count(*) from intermediate.int_vehicle_records__matched group by 1 order by 1",
    "dim_vehicle_rows": "select count(*) from marts.dim_vehicle",
    "vehicles_multi_source": "select count(*) from marts.dim_vehicle where is_multi_source",
    "vehicles_with_conflict": "select count(*) from marts.dim_vehicle where has_conflict",
    "fct_registrations_rows": "select count(*) from marts.fct_registrations",
    "fct_registrations_total": "select sum(registrations) from marts.fct_registrations",
    "fct_registrations_unknown_vehicle": "select sum(registrations) from marts.fct_registrations where vehicle_key = '-1'",
    "fct_vehicle_records_rows": "select count(*) from marts.fct_vehicle_records",
    "registrations_by_year_family": """
        select d.year, v.energy_family, sum(f.registrations)
        from marts.fct_registrations f join marts.dim_date d using (date_key) join marts.dim_vehicle v using (vehicle_key)
        group by all order by all""",
    "leader_by_country_2025": """
        with t as (select c.country_code, v.make, sum(registrations) r from marts.fct_registrations f
                   join marts.dim_vehicle v using (vehicle_key) join marts.dim_country c using (country_key)
                   join marts.dim_date d using (date_key) where d.year = 2025 and vehicle_key <> '-1' group by all)
        select country_code, make, r from t qualify row_number() over (partition by country_code order by r desc) = 1
        order by 1""",
    "weighted_avg_price_by_year": """
        select d.year, round(sum(revenue_eur) / sum(registrations)) from marts.fct_registrations f
        join marts.dim_date d using (date_key) group by 1 order by 1""",
}


def dbt_build(project: Path) -> dict:
    exe = Path(sys.executable).parent / ("dbt.exe" if os.name == "nt" else "dbt")
    proc = subprocess.run([str(exe), "build", "--quiet"], cwd=project, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    results = json.loads((project / "target" / "run_results.json").read_text(encoding="utf-8"))["results"]
    statuses = {"warn": [], "error": [], "fail": [], "skipped": []}
    for r in results:
        s = str(r["status"]).lower()
        if s in statuses:
            statuses[s].append(r["unique_id"].split(".")[2])
    return {"success": proc.returncode == 0, **{k: sorted(v) for k, v in statuses.items()}}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compute_stats(db: Path) -> dict:
    con = duckdb.connect(str(db), read_only=True)
    out = {}
    for k, q in STATS_SQL.items():
        rows = con.sql(q).fetchall()
        out[k] = rows[0][0] if len(rows) == 1 and len(rows[0]) == 1 else [list(r) for r in rows]
    con.close()
    return json.loads(json.dumps(out, default=str))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    args = ap.parse_args()
    errors: list[str] = []

    # 1. déterminisme
    raw = ROOT / "data" / "raw"
    before = {p.name: sha(p) for p in sorted(raw.glob("*.csv"))}
    subprocess.run([sys.executable, str(ROOT / "generator" / "generate_data.py")], check=True,
                   stdout=subprocess.DEVNULL)
    after = {p.name: sha(p) for p in sorted(raw.glob("*.csv"))}
    print("1. Déterminisme des données :", "OK" if before == after else "DIFFÉRENT (données régénérées)")

    # 2. corrigé
    sol = dbt_build(ROOT)
    ok = sol["success"] and not (sol["warn"] or sol["error"] or sol["fail"])
    print("2. dbt build corrigé :", "OK" if ok else sol)
    if not ok:
        errors.append("le corrigé ne passe pas proprement")

    # 3. indicateurs
    stats = compute_stats(ROOT / "vehicle_dw.duckdb")
    stats["data_sha256"] = after
    if args.update or not EXPECTED.exists():
        EXPECTED.parent.mkdir(exist_ok=True)
        EXPECTED.write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
        print("3. Résultats attendus enregistrés dans", EXPECTED.relative_to(ROOT))
    else:
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        diffs = [k for k in expected if expected[k] != stats.get(k)]
        print("3. Indicateurs métier :", "OK" if not diffs else f"DIFFÉRENCES {diffs}")
        if diffs:
            errors.append(f"indicateurs différents : {diffs}")

    # 4-5. dépôt étudiant et points de reprise
    expected_warns = {
        "": {"ex1_all_energies_are_mapped", "ex1_carcatalog_conversions", "ex2_carcatalog_match_rate",
             "assert_registrations_positive"},
        "ex1": {"ex2_carcatalog_match_rate", "assert_registrations_positive"},
        "ex1,ex2": {"assert_registrations_positive"},
        "ex1,ex2,ex3": set(),
        "ex1,ex2,ex3,ex4": set(),
    }
    tmp = Path(tempfile.mkdtemp(prefix="tpvdw_"))
    try:
        for solved, warns_expected in expected_warns.items():
            dest = tmp / ("starter" if not solved else "checkpoint_" + solved.replace(",", "_"))
            subprocess.run([sys.executable, str(ROOT / "tooling" / "build_public.py"), str(dest), "--solved", solved],
                           check=True, stdout=subprocess.DEVNULL)
            res = dbt_build(dest)
            warns = {w for w in res["warn"] if not w.startswith("accepted_values_int_vehicle_records__matched")}
            good = not res["error"] and not res["fail"] and not res["skipped"] and warns == warns_expected
            label = solved or "dépôt étudiant (départ)"
            print(f"4. {label:<28} WARN={len(res['warn'])} ERROR={len(res['error'])} SKIP={len(res['skipped'])} ->",
                  "OK" if good else f"INATTENDU {res}")
            if not good:
                errors.append(f"état inattendu pour {label}")
            if solved == "ex1,ex2,ex3,ex4":
                final = compute_stats(dest / "vehicle_dw.duckdb")
                diff_keys = [k for k in STATS_SQL if final[k] != stats[k]]
                same = not diff_keys
                print("5. Dépôt étudiant complété == corrigé :", "OK" if same else f"DIFFÉRENT {diff_keys}")
                if not same:
                    errors.append("le dépôt étudiant complété diffère du corrigé")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\nRÉSULTAT :", "TOUT EST VERT" if not errors else "ÉCHECS -> " + " ; ".join(errors))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
