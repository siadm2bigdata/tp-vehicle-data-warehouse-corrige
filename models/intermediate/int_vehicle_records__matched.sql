-- Rapprochement (matching) des véhicules entre fournisseurs.
-- Règle 1 : même code technique normalisé  -> même véhicule.
-- Règle 2 : sans code technique, on cherche un enregistrement ayant la même clé composite
--           (marque | modèle | version | année de lancement | énergie) et on hérite de son code.
-- Exercice 2 : compléter le calcul de vehicle_id et de match_method.
with records as (

    select * from {{ ref('int_vehicle_records__unioned') }}
    where not is_duplicate

),

keyed as (

    select
        *,
        case
            when make is not null and model is not null and version is not null
                 and launch_year is not null and energy_code is not null
            then upper(make) || '|' || upper(model) || '|' || upper(version)
                 || '|' || launch_year || '|' || energy_code
        end as match_key
    from records

),

-- Pour chaque clé composite : le code technique du fournisseur le plus prioritaire
-- (en cas d'égalité, le plus petit code : le résultat doit être déterministe).
code_by_key as (

    select
        match_key,
        type_code as key_type_code
    from keyed
    where type_code is not null
      and match_key is not null
    qualify row_number() over (
        partition by match_key
        order by provider_priority, type_code
    ) = 1

)

select
    k.*,
-- @solution-begin ex2
    coalesce(
        k.type_code,
        c.key_type_code,
        'KEY|' || k.match_key,
        'UNMATCHED|' || k.provider_code || '|' || k.provider_vehicle_id
    ) as vehicle_id,
    case
        when k.type_code is not null then 'technical_code'
        when c.key_type_code is not null then 'composite_key'
        when k.match_key is not null then 'composite_key_no_code'
        else 'not_matched'
    end as match_method
-- @solution-end
-- @starter:    -- TODO Ex2.a : vehicle_id = le code technique, sinon le code hérité via la clé composite,
-- @starter:    --              sinon 'KEY|' || match_key, sinon 'UNMATCHED|' || provider_code || '|' || provider_vehicle_id
-- @starter:    coalesce(
-- @starter:        k.type_code,
-- @starter:        'UNMATCHED|' || k.provider_code || '|' || k.provider_vehicle_id
-- @starter:    ) as vehicle_id,
-- @starter:    -- TODO Ex2.b : indiquer la règle utilisée : 'technical_code', 'composite_key',
-- @starter:    --              'composite_key_no_code' ou 'not_matched'
-- @starter:    'TODO' as match_method
from keyed as k
left join code_by_key as c
    on k.match_key = c.match_key
