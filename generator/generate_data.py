"""Générateur reproductible des données synthétiques du TP « Vehicle Data Warehouse ».

Entreprise fictive : AutoLens Data. Toutes les données sont inventées.
Seuls les noms de marques et de modèles sont réels (information publique) ;
identifiants techniques, prix, volumes et fournisseurs sont fictifs.

Usage (depuis la racine du projet) :
    python generator/generate_data.py

Seule la bibliothèque standard est utilisée : même résultat sur Windows, Linux et macOS
(graine fixe, aucune dépendance à l'heure système).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

SEED = 20261207
FIRST_YEAR, LAST_YEAR = 2020, 2025  # fenêtre des immatriculations
KW_PER_HP = 0.7355  # 1 ch = 0,7355 kW

ENERGY = {"P": "PETROL", "D": "DIESEL", "H": "HYBRID", "X": "PLUGIN_HYBRID", "E": "ELECTRIC"}
VERSIONS = ["Base", "Confort", "Premium"]
VERSION_POWER_BONUS = [0, 15, 40]       # kW
VERSION_PRICE_FACTOR = [1.0, 1.1, 1.25]
VERSION_WEIGHT = [0.45, 0.35, 0.20]

# catégorie : puissance de base (kW) par énergie, prix de base (€)
CATEGORY = {
    "Citadine": ({"P": 70, "D": 70, "H": 85, "X": 110, "E": 70}, 15000),
    "Compacte": ({"P": 96, "D": 96, "H": 103, "X": 140, "E": 110}, 25000),
    "Familiale": ({"P": 130, "D": 110, "H": 135, "X": 165, "E": 200}, 36000),
    "SUV": ({"P": 110, "D": 96, "H": 120, "X": 165, "E": 150}, 31000),
}
ENERGY_PRICE = {"P": 1.0, "D": 1.08, "H": 1.12, "X": 1.35, "E": 1.45}

# marque : (pays d'origine, facteur prix, modèles)
# modèle : (nom, catégorie, énergies, année de lancement, popularité, dernière année ou None)
MAKES = {
    "Renault": ("FR", 1.0, [("Clio", "Citadine", "PDH", 2019, 10, None), ("Captur", "SUV", "PHX", 2020, 8, None),
                            ("Megane E-Tech", "Compacte", "E", 2022, 4, None), ("Austral", "SUV", "PH", 2022, 5, None),
                            ("Scenic E-Tech", "SUV", "E", 2024, 3, None)]),
    "Peugeot": ("FR", 1.03, [("208", "Citadine", "PDE", 2019, 10, None), ("2008", "SUV", "PDE", 2020, 8, None),
                             ("308", "Compacte", "PDXE", 2021, 6, None), ("3008", "SUV", "PDXE", 2020, 7, None),
                             ("508", "Familiale", "PX", 2019, 2, None)]),
    "Citroën": ("FR", 0.95, [("C3", "Citadine", "PD", 2019, 7, None), ("C4", "Compacte", "PDE", 2021, 4, None),
                             ("C5 Aircross", "SUV", "PDX", 2019, 4, None)]),
    "Dacia": ("RO", 0.7, [("Sandero", "Citadine", "P", 2019, 10, None), ("Duster", "SUV", "PDH", 2019, 8, None),
                          ("Jogger", "Familiale", "PH", 2022, 3, None), ("Spring", "Citadine", "E", 2021, 4, None)]),
    "Volkswagen": ("DE", 1.08, [("Polo", "Citadine", "P", 2019, 6, None), ("Golf", "Compacte", "PDX", 2019, 9, None),
                                ("T-Roc", "SUV", "PD", 2019, 7, None), ("Tiguan", "SUV", "PDX", 2019, 7, None),
                                ("ID.3", "Compacte", "E", 2020, 4, None), ("ID.4", "SUV", "E", 2021, 4, None),
                                ("Passat", "Familiale", "PDX", 2019, 3, None)]),
    "BMW": ("DE", 1.45, [("1 Series", "Compacte", "PD", 2019, 3, None), ("3 Series", "Familiale", "PDX", 2019, 4, None),
                         ("X1", "SUV", "PDX", 2019, 3, None), ("i4", "Familiale", "E", 2022, 2, None),
                         ("iX1", "SUV", "E", 2023, 2, None)]),
    "Mercedes-Benz": ("DE", 1.5, [("A-Class", "Compacte", "PDX", 2019, 4, None),
                                  ("C-Class", "Familiale", "PDX", 2019, 3, None),
                                  ("GLA", "SUV", "PDX", 2020, 3, None), ("EQA", "SUV", "E", 2021, 1.5, None)]),
    "Toyota": ("JP", 1.02, [("Yaris", "Citadine", "PH", 2020, 8, None), ("Yaris Cross", "SUV", "H", 2021, 6, None),
                            ("Corolla", "Compacte", "H", 2019, 5, None), ("C-HR", "SUV", "HX", 2019, 5, None),
                            ("RAV4", "SUV", "HX", 2019, 4, None), ("bZ4X", "SUV", "E", 2022, 1, None)]),
    "Fiat": ("IT", 0.9, [("500", "Citadine", "PHE", 2019, 7, None), ("Panda", "Citadine", "PH", 2019, 8, None),
                         ("Tipo", "Compacte", "PD", 2019, 3, 2024), ("600", "SUV", "HE", 2023, 2, None)]),
    "Kia": ("KR", 0.98, [("Picanto", "Citadine", "P", 2019, 3, None), ("Ceed", "Compacte", "PDX", 2019, 3, None),
                         ("Niro", "SUV", "HXE", 2019, 4, None), ("Sportage", "SUV", "PDHX", 2019, 5, None),
                         ("EV6", "SUV", "E", 2021, 2, None)]),
    "Hyundai": ("KR", 0.98, [("i20", "Citadine", "PH", 2020, 3, None), ("Tucson", "SUV", "PDHX", 2021, 5, None),
                             ("Kona", "SUV", "PHE", 2019, 4, None), ("Ioniq 5", "SUV", "E", 2021, 2.5, None)]),
    "Tesla": ("US", 1.15, [("Model 3", "Familiale", "E", 2019, 5, None), ("Model Y", "SUV", "E", 2021, 8, None)]),
    "MG": ("CN", 0.88, [("MG4", "Compacte", "E", 2022, 4, None), ("ZS", "SUV", "PHE", 2019, 3, None),
                        ("HS", "SUV", "PX", 2019, 2, None)]),
}

COUNTRIES = {  # code : (taille du marché mensuel, affinité électrique, affinité diesel, facteur prix)
    "FR": (145000, 1.1, 1.0, 1.00), "DE": (230000, 1.1, 1.1, 1.03), "IT": (135000, 0.5, 1.4, 0.97),
    "ES": (80000, 0.6, 1.1, 0.95), "BE": (37000, 1.4, 0.9, 1.01), "NL": (30000, 2.0, 0.5, 1.04),
}
COUNTRY_NAMES = {"FR": "France", "DE": "Germany", "IT": "Italy", "ES": "Spain", "BE": "Belgium", "NL": "Netherlands"}
HOME_BOOST = {"FR": {"Renault": 2.4, "Peugeot": 2.4, "Citroën": 2.2, "Dacia": 1.6},
              "DE": {"Volkswagen": 2.0, "BMW": 1.8, "Mercedes-Benz": 1.8},
              "IT": {"Fiat": 3.0}, "ES": {"Dacia": 1.3, "Toyota": 1.2},
              "BE": {"BMW": 1.2}, "NL": {"Tesla": 2.0, "Kia": 1.4}}
ENERGY_TREND = {"P": [1.0, 1.0, 0.95, 0.9, 0.85, 0.8], "D": [1.0, 0.8, 0.6, 0.45, 0.35, 0.28],
                "H": [0.6, 0.8, 1.0, 1.15, 1.3, 1.45], "X": [0.5, 0.8, 1.0, 1.0, 0.9, 0.95],
                "E": [0.3, 0.5, 0.75, 1.0, 1.1, 1.35]}
SEASON = [0.85, 0.9, 1.25, 0.95, 1.0, 1.1, 0.95, 0.7, 1.15, 1.0, 0.95, 1.05]
YEAR_MARKET = {2020: 0.8, 2021: 0.85, 2022: 0.82, 2023: 0.95, 2024: 0.97, 2025: 0.96}
COVID = {(2020, 3): 0.45, (2020, 4): 0.25, (2020, 5): 0.6}

# Variantes « sales » du fournisseur CarCatalog
MAKE_ALIASES_CC = {"Volkswagen": ["VW", "VOLKSWAGEN"], "Mercedes-Benz": ["MERCEDES", "Mercedes Benz"],
                   "Citroën": ["CITROEN", "Citroen"], "BMW": ["B.M.W."]}
ENERGY_CC = {"P": ["Essence", "ESSENCE", "essence", "Sans plomb"], "D": ["Diesel", "Gazole", "GAZOLE"],
             "H": ["Hybride", "HYBRIDE", "Hybride non rechargeable"], "X": ["Hybride rechargeable", "PHEV"],
             "E": ["Electrique", "Électrique", "100% électrique", "ELEC"]}


def build_truth(rng: random.Random) -> list[dict]:
    versions, used = [], set()
    for make, (home, mfactor, models) in MAKES.items():
        for model, cat, energies, launch, pop, end_year in models:
            # une génération tous les 3 ans (restylage)
            gens = [y for y in (launch, launch + 3, launch + 6) if y <= LAST_YEAR and (end_year is None or y < end_year)]
            for g_idx, g_year in enumerate(gens):
                g_month = rng.randint(1, 9)
                end = (gens[g_idx + 1], 12) if g_idx + 1 < len(gens) else ((end_year, 12) if end_year else None)
                if end and g_idx + 1 < len(gens):
                    end = (gens[g_idx + 1] - 1, 12)
                for e in energies:
                    for v_idx, version in enumerate(VERSIONS):
                        while True:
                            code = f"TVC-{rng.randint(1, 899999):06d}"
                            if code not in used:
                                used.add(code)
                                break
                        kw = CATEGORY[cat][0][e] + VERSION_POWER_BONUS[v_idx] + 5 * g_idx
                        price = (CATEGORY[cat][1] * mfactor * ENERGY_PRICE[e] * VERSION_PRICE_FACTOR[v_idx]
                                 * 1.035 ** (g_year - 2019))
                        versions.append({
                            "type_code": code, "make": make, "model": model, "version": version, "energy": e,
                            "category": cat, "power_kw": kw, "launch_year": g_year, "launch_month": g_month,
                            "end": end, "list_price_eur": int(round(price / 100.0)) * 100 - 10, "home": home,
                            "weight": pop * VERSION_WEIGHT[v_idx] / len(energies) ** 0.5,
                        })
    keys = Counter((v["make"], v["model"], v["version"], v["launch_year"], v["energy"]) for v in versions)
    assert max(keys.values()) == 1, "la clé composite doit être unique"
    return versions


class Log:
    def __init__(self):
        self.c = Counter()

    def hit(self, rng, p, name):
        if rng.random() < p:
            self.c[name] += 1
            return True
        return False


def to_hp(kw: int) -> int:
    hp = int(round(kw / KW_PER_HP))
    assert int(round(hp * KW_PER_HP)) == kw  # la conversion retour doit être exacte
    return hp


def autospecs(truth, rng, log):
    """Fournisseur A : plutôt propre, anglais, puissance en kW, dates ISO."""
    rows = []
    sample = [v for v in truth if rng.random() < 0.9]
    log.c["as_versions_covered"] = len(sample)
    rng.shuffle(sample)
    for i, v in enumerate(sample, start=1):
        r = {"as_vehicle_id": f"AS{i:05d}",
             "type_code": "" if log.hit(rng, 0.04, "as_missing_type_code") else v["type_code"],
             "make": v["make"] + ("  " if log.hit(rng, 0.03, "as_trailing_spaces") else ""),
             "model": v["model"], "version": v["version"], "energy": ENERGY[v["energy"]],
             "power_kw": "" if log.hit(rng, 0.01, "as_missing_power") else v["power_kw"],
             "category": v["category"],
             "launch_date": f"{v['launch_year']}-{v['launch_month']:02d}-01",
             "list_price_eur": v["list_price_eur"]}
        if log.hit(rng, 0.02, "as_missing_price"):
            r["list_price_eur"] = ""
        elif log.hit(rng, 0.004, "as_price_outlier"):
            r["list_price_eur"] = v["list_price_eur"] * 100
        rows.append(r)
    rows.extend([dict(r) for r in rows if log.hit(rng, 0.01, "as_exact_duplicates")])
    rng.shuffle(rows)
    return rows


def carcatalog(truth, rng, log):
    """Fournisseur B : français, puissance en ch, dates JJ/MM/AAAA, nombreuses incohérences."""
    rows = []
    all_codes = [v["type_code"] for v in truth]
    sample = [v for v in truth if rng.random() < 0.75]
    log.c["cc_versions_covered"] = len(sample)
    rng.shuffle(sample)
    for i, v in enumerate(sample, start=1):
        make = v["make"]
        roll = rng.random()
        if roll < 0.25:
            make = make.upper()
            log.c["cc_make_uppercase"] += 1
        elif roll < 0.40 and make in MAKE_ALIASES_CC:
            make = rng.choice(MAKE_ALIASES_CC[make])
            log.c["cc_make_alias"] += 1
        if log.hit(rng, 0.05, "cc_make_padded"):
            make = f" {make} "
        model = v["model"].upper() if log.hit(rng, 0.2, "cc_model_uppercase") else v["model"]
        version = v["version"].upper() if log.hit(rng, 0.2, "cc_version_uppercase") else v["version"]
        e = v["energy"]
        energy = rng.choice(ENERGY_CC[e])
        if e == "H" and log.hit(rng, 0.04, "cc_energy_contradiction"):
            energy = "Essence"
        if log.hit(rng, 0.015, "cc_missing_energy"):
            energy = ""
        code = ""
        if rng.random() < 0.80:
            code = v["type_code"]
            if log.hit(rng, 0.008, "cc_wrong_type_code"):
                code = rng.choice(all_codes)
            digits = code[4:]
            roll = rng.random()
            if roll >= 0.5:
                log.c["cc_messy_type_code"] += 1
                code = ("tvc" + digits) if roll < 0.75 else ("TVC " + str(int(digits)))
        else:
            log.c["cc_missing_type_code"] += 1
        power = to_hp(v["power_kw"])
        if log.hit(rng, 0.02, "cc_missing_power"):
            power = ""
        elif log.hit(rng, 0.005, "cc_power_outlier"):
            power = power * 10
        year = v["launch_year"]
        if log.hit(rng, 0.03, "cc_launch_year_contradiction"):
            year += rng.choice([-1, 1])
        date = "" if log.hit(rng, 0.01, "cc_missing_date") else f"{rng.randint(1, 28):02d}/{v['launch_month']:02d}/{year}"
        price = f"{v['list_price_eur']},00"
        if log.hit(rng, 0.03, "cc_missing_price"):
            price = ""
        elif log.hit(rng, 0.004, "cc_price_outlier"):
            price = f"{v['list_price_eur'] / 100:.2f}".replace(".", ",")
        category = v["category"].lower() if log.hit(rng, 0.1, "cc_category_lowercase") else v["category"]
        rows.append({"ref_carcat": f"CC-{i:05d}", "code_type": code, "marque": make, "modele": model,
                     "finition": version, "categorie": category, "carburant": energy, "puissance_ch": power,
                     "date_lancement": date, "prix_catalogue": price})
    rows.extend([dict(r) for r in rows if log.hit(rng, 0.02, "cc_exact_duplicates")])
    rng.shuffle(rows)
    return rows


def registrations(truth, rng, log):
    """Immatriculations mensuelles par code type x pays x mois (flux fictif « EuroReg »)."""
    avail = {}
    for v in truth:
        for c in COUNTRIES:
            p = 0.9 if (v["home"] == c or v["make"] in HOME_BOOST.get(c, {})) else 0.45
            avail[(v["type_code"], c)] = rng.random() < p
    clean = []
    for c, (size, bev_aff, die_aff, pfac) in COUNTRIES.items():
        for y in range(FIRST_YEAR, LAST_YEAR + 1):
            for m in range(1, 13):
                active = []
                for v in truth:
                    if not avail[(v["type_code"], c)] or (y, m) < (v["launch_year"], v["launch_month"]):
                        continue
                    if v["end"] and (y, m) > v["end"]:
                        continue
                    w = v["weight"] * ENERGY_TREND[v["energy"]][y - FIRST_YEAR]
                    w *= HOME_BOOST.get(c, {}).get(v["make"], 1.0)
                    w *= bev_aff if v["energy"] == "E" else (die_aff if v["energy"] == "D" else 1.0)
                    active.append((v, w))
                total_w = sum(w for _, w in active)
                # le flux ne couvre qu'environ 40 % du marché (échantillon de concessionnaires partenaires)
                market = 0.4 * size * SEASON[m - 1] * YEAR_MARKET[y] * COVID.get((y, m), 1.0)
                for v, w in active:
                    n = int(round(market * w / total_w * rng.uniform(0.75, 1.25)))
                    if n <= 0:
                        continue
                    price = v["list_price_eur"] * pfac * (1 - rng.uniform(0.02, 0.12)) * 1.01 ** (y - v["launch_year"])
                    clean.append({"y": y, "m": m, "country": c, "type_code": v["type_code"], "n": n,
                                  "price": int(round(price / 10.0)) * 10, "launch": (v["launch_year"], v["launch_month"])})
    clean = [r for r in clean if rng.random() < 0.7]
    log.c["reg_true_rows"] = len(clean)
    log.c["reg_true_registrations"] = sum(r["n"] for r in clean)

    out = []
    for r in clean:
        y, m = r["y"], r["m"]
        if log.hit(rng, 0.002, "reg_before_launch"):
            idx = r["launch"][0] * 12 + r["launch"][1] - 1 - rng.randint(2, 8)
            y, m = idx // 12, idx % 12 + 1
        roll = rng.random()
        if roll < 0.75:
            month = f"{y}-{m:02d}"
        elif roll < 0.9:
            month = f"{m:02d}/{y}"
            log.c["reg_month_format_mm_yyyy"] += 1
        else:
            month = f"{y}-{m:02d}-01"
            log.c["reg_month_format_yyyy_mm_dd"] += 1
        country = r["country"]
        roll = rng.random()
        if roll < 0.03:
            country = country.lower()
            log.c["reg_country_lowercase"] += 1
        elif roll < 0.05:
            country = COUNTRY_NAMES[country]
            log.c["reg_country_full_name"] += 1
        code = r["type_code"]
        if log.hit(rng, 0.08, "reg_type_code_lowercase"):
            code = code.lower()
        n = r["n"]
        if log.hit(rng, 0.0008, "reg_negative_count"):
            n = -rng.randint(1, 50)
        elif log.hit(rng, 0.0008, "reg_count_outlier"):
            n = max(n, 12) * 1000
        out.append({"registration_month": month, "country": country, "type_code": code,
                    "registrations": n, "avg_price_eur": r["price"]})
    for _ in range(int(len(out) * 0.003)):
        log.c["reg_unknown_type_code"] += 1
        out.append(dict(rng.choice(out), type_code=f"TVC-9{rng.randint(0, 99999):05d}"))
    out.extend([dict(r) for r in out if log.hit(rng, 0.005, "reg_exact_duplicates")])
    rng.shuffle(out)
    return out


def write_csv(path: Path, rows: list[dict], delimiter=","):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter=delimiter, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    root = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(root / "data" / "raw"))
    ap.add_argument("--truth-out", default=str(root / "generator" / "output"))
    args = ap.parse_args()
    out, truth_out = Path(args.out), Path(args.truth_out)

    log = Log()
    truth = build_truth(random.Random(SEED))
    as_rows = autospecs(truth, random.Random(SEED + 1), log)
    cc_rows = carcatalog(truth, random.Random(SEED + 2), log)
    reg_rows = registrations(truth, random.Random(SEED + 3), log)

    write_csv(out / "autospecs_vehicles.csv", as_rows)
    write_csv(out / "carcatalog_vehicles.csv", cc_rows, delimiter=";")
    write_csv(out / "registrations.csv", reg_rows)

    truth_rows = []
    for v in truth:
        truth_rows.append({"type_code": v["type_code"], "make": v["make"], "model": v["model"],
                           "version": v["version"], "energy": ENERGY[v["energy"]], "category": v["category"],
                           "power_kw": v["power_kw"], "launch_year": v["launch_year"],
                           "launch_month": v["launch_month"],
                           "end_month": f"{v['end'][0]}-{v['end'][1]:02d}" if v["end"] else "",
                           "list_price_eur": v["list_price_eur"]})
    write_csv(truth_out / "truth_vehicle_versions.csv", truth_rows)

    by_energy = defaultdict(int)
    for v in truth:
        by_energy[ENERGY[v["energy"]]] += 1
    stats = {
        "seed": SEED,
        "truth": {"versions": len(truth), "makes": len(MAKES),
                  "models": sum(len(m[2]) for m in MAKES.values()), "versions_by_energy": dict(sorted(by_energy.items()))},
        "rows": {"autospecs_vehicles": len(as_rows), "carcatalog_vehicles": len(cc_rows),
                 "registrations": len(reg_rows)},
        "injected_anomalies": dict(sorted(log.c.items())),
    }
    (truth_out / "generation_stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
