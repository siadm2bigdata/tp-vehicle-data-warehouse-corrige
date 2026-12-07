-- Staging CarCatalog : même structure de sortie que stg_autospecs__vehicles.
-- Exercice 1 : compléter les conversions marquées TODO.
with source as (

    select * from {{ source('raw', 'carcatalog_vehicles') }}

),

renamed as (

    select
        'CARCATALOG'                                    as provider_code,
        ref_carcat                                      as provider_vehicle_id,
        nullif(trim(code_type), '')                     as type_code_raw,
        trim(marque)                                    as make_raw,
        trim(modele)                                    as model,
        trim(finition)                                  as version,
        -- 'suv' -> 'SUV', 'citadine' -> 'Citadine'
        case
            when upper(trim(categorie)) = 'SUV' then 'SUV'
            else upper(left(trim(categorie), 1)) || lower(substr(trim(categorie), 2))
        end                                             as category,
        nullif(trim(carburant), '')                     as energy_raw,
-- @solution-begin ex1
        -- 1 ch = 0,7355 kW
        cast(round(try_cast(puissance_ch as integer) * 0.7355) as integer) as power_kw,
        cast(try_strptime(date_lancement, '%d/%m/%Y') as date)            as launch_date,
        try_cast(replace(prix_catalogue, ',', '.') as decimal(12, 2))     as list_price_eur
-- @solution-end
-- @starter:        -- TODO Ex1.b : convertir la puissance (en ch) en kW (entier). Indice : 1 ch = 0,7355 kW
-- @starter:        cast(null as integer)                           as power_kw,
-- @starter:        -- TODO Ex1.c : convertir 'JJ/MM/AAAA' en date. Indice : try_strptime(texte, format)
-- @starter:        cast(null as date)                              as launch_date,
-- @starter:        -- TODO Ex1.d : convertir '23490,00' en nombre décimal. Indice : replace() puis try_cast()
-- @starter:        cast(null as decimal(12, 2))                    as list_price_eur
    from source

)

select * from renamed
