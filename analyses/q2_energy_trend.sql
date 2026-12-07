-- Q2 (bonus) - Comment évoluent les immatriculations par famille d'énergie ?
-- Attendu : 1 ligne par année, une colonne par famille (Thermique, Hybride, Électrique)
--           et la part de l'électrique en %.

-- @solution-begin ex4
select
    d.year,
    sum(f.registrations) filter (where v.energy_family = 'Thermique')   as thermique,
    sum(f.registrations) filter (where v.energy_family = 'Hybride')     as hybride,
    sum(f.registrations) filter (where v.energy_family = 'Électrique')  as electrique,
    round(100.0 * sum(f.registrations) filter (where v.energy_family = 'Électrique')
          / sum(f.registrations), 1)                                    as electrique_pct
from {{ ref('fct_registrations') }} as f
inner join {{ ref('dim_vehicle') }} as v on f.vehicle_key = v.vehicle_key
inner join {{ ref('dim_date') }} as d on f.date_key = d.date_key
where v.vehicle_key <> '-1'
group by d.year
order by d.year
-- @solution-end
-- @starter:select 'à compléter' as todo
