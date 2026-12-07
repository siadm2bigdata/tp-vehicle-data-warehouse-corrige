-- Q3 (bonus) - Comment évolue le prix moyen des véhicules immatriculés ?
-- Attendu : 1 ligne par année avec le prix moyen PONDÉRÉ par les volumes.
-- Question : pourquoi avg(avg_price_eur) donne-t-il un résultat faux ?

-- @solution-begin ex4
-- avg_price_eur est NON additif : faire la moyenne des moyennes donne le même poids
-- à une ligne de 3 immatriculations qu'à une ligne de 3 000. Il faut sommer le
-- chiffre d'affaires (additif) et le diviser par le volume.
select
    d.year,
    round(sum(f.revenue_eur) / sum(f.registrations))    as weighted_avg_price_eur,
    round(avg(f.avg_price_eur))                         as wrong_simple_avg_eur
from {{ ref('fct_registrations') }} as f
inner join {{ ref('dim_date') }} as d on f.date_key = d.date_key
group by d.year
order by d.year
-- @solution-end
-- @starter:select 'à compléter' as todo
