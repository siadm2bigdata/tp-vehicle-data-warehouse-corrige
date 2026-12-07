-- Staging EuroReg : typage et normalisation des formats. Le grain est vérifié plus loin.
with source as (

    select * from {{ source('raw', 'registrations') }}

),

renamed as (

    select
        registration_month                                  as registration_month_raw,
        -- trois formats coexistent : 2023-04 / 04/2023 / 2023-04-01
        cast(coalesce(
            try_strptime(registration_month, '%Y-%m-%d'),
            try_strptime(registration_month, '%Y-%m'),
            try_strptime(registration_month, '%m/%Y')
        ) as date)                                          as registration_month,
        upper(trim(country))                                as country_raw,
        {{ normalize_type_code('type_code') }}              as type_code,
        try_cast(registrations as integer)                  as registrations,
        try_cast(avg_price_eur as integer)                  as avg_price_eur
    from source

)

select * from renamed
