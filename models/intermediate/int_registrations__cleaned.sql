-- Immatriculations nettoyées + contrôle du grain (code technique x pays x mois).
with registrations as (

    select * from {{ ref('stg_euroreg__registrations') }}

),

with_country as (

    select
        r.*,
        c.country_code
    from registrations as r
    left join {{ ref('ref_countries') }} as c
        on r.country_raw = upper(c.country_code)
        or r.country_raw = upper(c.country_name_en)

),

flagged as (

    select
        *,
        row_number() over (
            partition by type_code, country_code, registration_month
            order by registrations desc, registration_month_raw, country_raw
        ) > 1                                      as is_duplicate,
        -- mois illisible ou hors de la période d'étude (2020-2025)
        coalesce(registration_month not between date '2020-01-01' and date '2025-12-01', true)
                                                   as is_invalid_month,
        country_code is null                       as is_unknown_country,
        coalesce(registrations <= 0, true)         as is_non_positive,
        -- volume plausible max ~4 300 par version / pays / mois
        coalesce(registrations > 10000, false)     as is_volume_outlier
    from with_country

)

select
    *,
    not (is_duplicate or is_invalid_month or is_unknown_country
         or is_non_positive or is_volume_outlier) as is_valid
from flagged
