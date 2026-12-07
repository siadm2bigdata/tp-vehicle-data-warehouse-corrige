-- Q4 (obligatoire) - Quel fournisseur présente le plus de problèmes de qualité ?
-- Attendu : 1 ligne par fournisseur avec le nombre de lignes reçues, le nombre de doublons,
--           le % de lignes avec au moins un problème et le % de lignes rapprochées
--           avec l'autre fournisseur.
-- Indice : fct_vehicle_records contient des indicateurs 0/1 -> sum() et avg() suffisent.

-- @solution-begin ex4
select
    p.provider_name,
    count(*)                                                    as nb_rows,
    sum(f.is_duplicate)                                         as nb_duplicates,
    sum(f.is_missing_type_code)                                 as nb_missing_type_code,
    sum(f.is_power_outlier + f.is_price_outlier)                as nb_outliers,
    round(100.0 * avg(cast(f.has_quality_issue as integer)), 1)         as pct_rows_with_issue,
    round(100.0 * avg(cast(f.is_matched_other_provider as integer)), 1) as pct_matched_other_provider
from {{ ref('fct_vehicle_records') }} as f
inner join {{ ref('dim_provider') }} as p on f.provider_key = p.provider_key
group by p.provider_name
order by pct_rows_with_issue desc
-- @solution-end
-- @starter:select 'à compléter' as todo
