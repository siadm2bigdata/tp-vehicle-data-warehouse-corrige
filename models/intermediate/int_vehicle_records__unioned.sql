-- Union des deux fournisseurs + standardisation commune + indicateurs qualité.
-- Grain : 1 ligne = 1 ligne brute d'un fournisseur (les doublons sont conservés et signalés).
with unioned as (

    select * from {{ ref('stg_autospecs__vehicles') }}
    union all by name
    select * from {{ ref('stg_carcatalog__vehicles') }}

),

standardized as (

    select
        u.provider_code,
        p.priority                                         as provider_priority,
        u.provider_vehicle_id,
        u.type_code_raw,
        {{ normalize_type_code('u.type_code_raw') }}       as type_code,
        u.make_raw,
        m.make,
        u.model,
        u.version,
        u.category,
        u.energy_raw,
        e.energy_code,
        u.power_kw,
        u.launch_date,
        year(u.launch_date)                                as launch_year,
        u.list_price_eur
    from unioned as u
    left join {{ ref('ref_providers') }} as p
        on u.provider_code = p.provider_code
    left join {{ ref('ref_make_aliases') }} as m
        on upper(u.make_raw) = m.raw_make
    left join {{ ref('ref_energy_mapping') }} as e
        on lower(trim(u.energy_raw)) = e.raw_energy

),

flagged as (

    select
        *,
        row_number() over (
            partition by provider_code, provider_vehicle_id
            order by provider_vehicle_id
        ) > 1                                                       as is_duplicate,
        type_code is null                                           as is_missing_type_code,
        energy_code is null                                         as is_missing_energy,
        power_kw is null                                            as is_missing_power,
        list_price_eur is null                                      as is_missing_price,
        launch_date is null                                         as is_missing_launch_date,
        coalesce(power_kw not between 30 and 400, false)            as is_power_outlier,
        coalesce(list_price_eur not between 5000 and 200000, false) as is_price_outlier
    from standardized

)

select
    *,
    cast(is_duplicate as integer)
    + cast(is_missing_type_code as integer)
    + cast(is_missing_energy as integer)
    + cast(is_missing_power as integer)
    + cast(is_missing_price as integer)
    + cast(is_missing_launch_date as integer)
    + cast(is_power_outlier as integer)
    + cast(is_price_outlier as integer)                             as nb_quality_issues
from flagged
