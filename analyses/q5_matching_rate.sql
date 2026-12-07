-- Q5 (bonus) - Quel est le taux de rapprochement ?
-- Attendu : (a) % de véhicules présents chez les 2 fournisseurs ;
--           (b) % des immatriculations rattachées à un véhicule connu.
-- Question : pourquoi certaines immatriculations ne sont-elles pas rattachées ?

-- @solution-begin ex4
select
    (select round(100.0 * avg(cast(is_multi_source as integer)), 1)
     from {{ ref('dim_vehicle') }} where vehicle_key <> '-1')            as pct_vehicles_multi_source,
    (select round(100.0 * sum(registrations) filter (where vehicle_key <> '-1')
                  / sum(registrations), 1)
     from {{ ref('fct_registrations') }})                                as pct_registrations_linked
-- Non rattachées : code inconnu des 2 catalogues (véhicule absent ou sans code technique)
-- ou code erroné dans le flux d'immatriculations.
-- @solution-end
-- @starter:select 'à compléter' as todo
