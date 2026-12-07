-- Q1 (obligatoire) - Quels constructeurs dominent chaque marché en 2025 ?
-- Attendu : 1 ligne par pays avec la marque n°1, son volume et sa part de marché (%).
-- Indices : joindre fct_registrations à dim_vehicle, dim_country et dim_date ;
--           exclure le membre inconnu (vehicle_key = '-1') ;
--           window function : row_number() over (partition by ... order by ...) + qualify.

-- @solution-begin ex4
with by_make as (

    select
        c.country_name,
        v.make,
        sum(f.registrations) as registrations
    from {{ ref('fct_registrations') }} as f
    inner join {{ ref('dim_vehicle') }} as v on f.vehicle_key = v.vehicle_key
    inner join {{ ref('dim_country') }} as c on f.country_key = c.country_key
    inner join {{ ref('dim_date') }} as d on f.date_key = d.date_key
    where d.year = 2025
      and v.vehicle_key <> '-1'
    group by c.country_name, v.make

)

select
    country_name,
    make,
    registrations,
    round(100.0 * registrations / sum(registrations) over (partition by country_name), 1) as market_share_pct
from by_make
qualify row_number() over (partition by country_name order by registrations desc) = 1
order by registrations desc
-- @solution-end
-- @starter:select 'à compléter' as todo
