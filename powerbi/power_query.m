// =====================================================================
// TP2 — Requêtes Power Query (M) du corrigé.
// Créer d'abord un paramètre texte DataFolder, ex. :
//   C:\tp\tp-vehicle-data-warehouse\powerbi\data\      (avec la barre finale)
// Puis une requête vide par table (Accueil › Nouvelle source › Requête vide › Éditeur avancé).
// Le typage utilise la culture "en-US" : les fichiers sont au format international,
// ce qui évite tout problème de séparateur décimal avec un Power BI en français.
// =====================================================================

// ---------- dim_vehicle ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_vehicle.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"vehicle_key", type text}, {"vehicle_id", type text}, {"type_code", type text},
        {"make", type text}, {"model", type text}, {"version", type text}, {"category", type text},
        {"energy_code", type text}, {"energy", type text}, {"energy_family", type text},
        {"power_kw", Int64.Type}, {"power_hp", Int64.Type}, {"launch_date", type date},
        {"launch_year", Int64.Type}, {"list_price_eur", Int64.Type}, {"nb_records", Int64.Type},
        {"nb_providers", Int64.Type}, {"is_multi_source", type logical}, {"has_conflict", type logical},
        {"match_method", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {
        {"make", "Marque"}, {"category", "Catégorie"}, {"energy_family", "Famille d'énergie"}}),
    PriceBand = Table.AddColumn(Renamed, "Tranche de prix", each
        if [list_price_eur] = null then "Non renseigné"
        else if [list_price_eur] < 25000 then "1. < 25 k€"
        else if [list_price_eur] < 40000 then "2. 25-40 k€"
        else "3. ≥ 40 k€", type text)
in
    PriceBand

// ---------- dim_country ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_country.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"country_key", type text}, {"country_code", type text},
        {"country_name", type text}, {"country_name_en", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"country_name", "Pays"}})
in
    Renamed

// ---------- dim_provider ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_provider.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"provider_key", type text}, {"provider_code", type text},
        {"provider_name", type text}, {"priority", Int64.Type}, {"description", type text}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"provider_name", "Fournisseur"}})
in
    Renamed

// ---------- dim_date ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_date.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"date_key", Int64.Type}, {"date", type date},
        {"year", Int64.Type}, {"quarter", Int64.Type}, {"quarter_label", type text}, {"month", Int64.Type},
        {"month_name", type text}, {"year_month", type text}, {"month_start_date", type date}}, "en-US"),
    Renamed = Table.RenameColumns(Typed, {{"year", "Année"}, {"month_name", "Mois"}})
in
    Renamed

// ---------- fct_registrations ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "fct_registrations.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"registration_key", type text}, {"vehicle_key", type text},
        {"country_key", type text}, {"date_key", Int64.Type}, {"type_code", type text},
        {"registrations", Int64.Type}, {"avg_price_eur", Int64.Type}, {"revenue_eur", Int64.Type}}, "en-US")
in
    Typed

// ---------- fct_vehicle_records ----------
let
    Source = Csv.Document(File.Contents(DataFolder & "fct_vehicle_records.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Promoted, {{"record_key", type text}, {"provider_key", type text},
        {"vehicle_key", type text}, {"provider_vehicle_id", type text}, {"match_method", type text},
        {"is_matched_other_provider", type logical}, {"is_duplicate", Int64.Type},
        {"is_missing_type_code", Int64.Type}, {"is_missing_energy", Int64.Type}, {"is_missing_power", Int64.Type},
        {"is_missing_price", Int64.Type}, {"is_missing_launch_date", Int64.Type}, {"is_power_outlier", Int64.Type},
        {"is_price_outlier", Int64.Type}, {"nb_quality_issues", Int64.Type}, {"has_quality_issue", type logical}},
        "en-US")
in
    Typed
