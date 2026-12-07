{{ config(severity='warn') }}
-- Exercice 1 : les conversions de CarCatalog doivent réussir sur au moins 95 % des lignes.
-- Le test renvoie les colonnes dont le taux de valeurs nulles est trop élevé.
with rates as (

    select 'power_kw' as column_name, avg(case when power_kw is null then 1.0 else 0 end) as null_rate
    from {{ ref('stg_carcatalog__vehicles') }}
    union all
    select 'launch_date', avg(case when launch_date is null then 1.0 else 0 end)
    from {{ ref('stg_carcatalog__vehicles') }}
    union all
    select 'list_price_eur', avg(case when list_price_eur is null then 1.0 else 0 end)
    from {{ ref('stg_carcatalog__vehicles') }}

)

select * from rates
where null_rate > 0.05
