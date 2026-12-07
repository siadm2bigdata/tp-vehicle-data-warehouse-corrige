-- Staging AutoSpecs : renommer, typer, nettoyer les espaces. Aucune règle métier ici.
with source as (

    select * from {{ source('raw', 'autospecs_vehicles') }}

),

renamed as (

    select
        'AUTOSPECS'                                 as provider_code,
        as_vehicle_id                               as provider_vehicle_id,
        nullif(trim(type_code), '')                 as type_code_raw,
        trim(make)                                  as make_raw,
        trim(model)                                 as model,
        trim(version)                               as version,
        nullif(trim(category), '')                  as category,
        nullif(trim(energy), '')                    as energy_raw,
        try_cast(power_kw as integer)               as power_kw,
        try_cast(launch_date as date)               as launch_date,
        try_cast(list_price_eur as decimal(12, 2))  as list_price_eur
    from source

)

select * from renamed
