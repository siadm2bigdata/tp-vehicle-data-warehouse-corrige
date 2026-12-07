-- Fait immatriculations.
-- Grain : 1 ligne = 1 code technique x 1 pays x 1 mois.
-- Exercice 3 : filtrer les lignes invalides, rattacher le véhicule, écarter les immatriculations
--              antérieures à la commercialisation, puis écrire les tests dans _marts.yml.
with registrations as (

    select * from {{ ref('int_registrations__cleaned') }}
-- @solution-begin ex3
    where is_valid
-- @solution-end
-- @starter:    -- TODO Ex3.a : ne garder que les lignes valides (colonne is_valid)

),

vehicles as (

    select vehicle_key, type_code, launch_date
    from {{ ref('dim_vehicle') }}
    where type_code is not null

),

joined as (

    select
        md5(r.type_code || '|' || r.country_code || '|' || cast(r.registration_month as varchar))
                                                                  as registration_key,
-- @solution-begin ex3
        coalesce(v.vehicle_key, '-1')                             as vehicle_key,
-- @solution-end
-- @starter:        -- TODO Ex3.b : rattacher le véhicule ; '-1' (membre inconnu) si le code est introuvable
-- @starter:        '-1'                                                      as vehicle_key,
        r.country_code                                            as country_key,
        cast(strftime(r.registration_month, '%Y%m%d') as integer) as date_key,
        r.type_code,
        r.registrations,
        r.avg_price_eur,
        cast(r.registrations as bigint) * r.avg_price_eur         as revenue_eur,
-- @solution-begin ex3
        coalesce(r.registration_month < date_trunc('month', v.launch_date), false)
-- @solution-end
-- @starter:        false
                                                                  as is_before_launch
    from registrations as r
-- @solution-begin ex3
    left join vehicles as v
        on r.type_code = v.type_code
-- @solution-end
-- @starter:    -- TODO Ex3.b (suite) : ajouter ici la jointure (left join) avec le CTE vehicles sur type_code

)

select * exclude (is_before_launch)
from joined
-- @solution-begin ex3
where not is_before_launch
-- @solution-end
-- @starter:-- TODO Ex3.c : écarter les immatriculations antérieures à la date de lancement
