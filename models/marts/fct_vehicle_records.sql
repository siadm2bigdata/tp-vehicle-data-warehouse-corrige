-- Fait qualité des fournisseurs.
-- Grain : 1 ligne = 1 ligne brute reçue d'un fournisseur (doublons compris).
with records as (

    select
        *,
        row_number() over (order by provider_code, provider_vehicle_id, is_duplicate) as record_seq
    from {{ ref('int_vehicle_records__unioned') }}

),

matched as (

    select provider_code, provider_vehicle_id, vehicle_id, match_method
    from {{ ref('int_vehicle_records__matched') }}

),

vehicles as (

    select vehicle_id, vehicle_key, nb_providers
    from {{ ref('dim_vehicle') }}

)

select
    md5(r.provider_code || '|' || r.provider_vehicle_id || '|' || r.record_seq) as record_key,
    r.provider_code                                         as provider_key,
    coalesce(v.vehicle_key, '-1')                           as vehicle_key,
    r.provider_vehicle_id,
    coalesce(m.match_method, 'duplicate')                   as match_method,
    coalesce(v.nb_providers >= 2, false)                    as is_matched_other_provider,
    cast(r.is_duplicate as integer)                         as is_duplicate,
    cast(r.is_missing_type_code as integer)                 as is_missing_type_code,
    cast(r.is_missing_energy as integer)                    as is_missing_energy,
    cast(r.is_missing_power as integer)                     as is_missing_power,
    cast(r.is_missing_price as integer)                     as is_missing_price,
    cast(r.is_missing_launch_date as integer)               as is_missing_launch_date,
    cast(r.is_power_outlier as integer)                     as is_power_outlier,
    cast(r.is_price_outlier as integer)                     as is_price_outlier,
    r.nb_quality_issues,
    r.nb_quality_issues > 0                                 as has_quality_issue
from records as r
left join matched as m
    on r.provider_code = m.provider_code
    and r.provider_vehicle_id = m.provider_vehicle_id
    and not r.is_duplicate
left join vehicles as v
    on m.vehicle_id = v.vehicle_id
