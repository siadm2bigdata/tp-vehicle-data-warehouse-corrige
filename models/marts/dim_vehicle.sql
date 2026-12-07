-- Dimension véhicule : 1 ligne = 1 véhicule « golden » (version consolidée entre fournisseurs).
-- Règle de survie : les attributs descriptifs viennent du fournisseur le plus prioritaire,
-- les valeurs numériques sont la médiane des valeurs valides.
with matched as (

    select * from {{ ref('int_vehicle_records__matched') }}

),

golden as (

    select *
    from matched
    qualify row_number() over (
        partition by vehicle_id
        order by provider_priority, provider_vehicle_id
    ) = 1

),

stats as (

    select
        vehicle_id,
        count(*)                                                     as nb_records,
        count(distinct provider_code)                                as nb_providers,
        count(distinct energy_code) > 1
            or count(distinct launch_year) > 1                       as has_conflict,
        cast(median(power_kw) filter (where not is_power_outlier) as integer)    as power_kw,
        cast(median(list_price_eur) filter (where not is_price_outlier) as integer) as list_price_eur
    from matched
    group by vehicle_id

),

vehicles as (

    select
        md5(g.vehicle_id)                                            as vehicle_key,
        g.vehicle_id,
        case when g.vehicle_id like 'TVC-%' then g.vehicle_id end    as type_code,
        g.make,
        g.model,
        g.version,
        coalesce(g.category, 'Non renseignée')                       as category,
        g.energy_code,
        coalesce(e.energy_label, 'Non renseignée')                   as energy,
        coalesce(e.energy_family, 'Non renseignée')                  as energy_family,
        s.power_kw,
        cast(round(s.power_kw / 0.7355) as integer)                  as power_hp,
        g.launch_date,
        g.launch_year,
        s.list_price_eur,
        s.nb_records,
        s.nb_providers,
        s.nb_providers >= 2                                          as is_multi_source,
        s.has_conflict,
        g.match_method
    from golden as g
    inner join stats as s
        on g.vehicle_id = s.vehicle_id
    left join {{ ref('ref_energies') }} as e
        on g.energy_code = e.energy_code

),

unknown_member as (

    select
        '-1'              as vehicle_key,
        'UNKNOWN'         as vehicle_id,
        null              as type_code,
        'Inconnu'         as make,
        'Inconnu'         as model,
        'Inconnu'         as version,
        'Inconnue'        as category,
        null              as energy_code,
        'Inconnue'        as energy,
        'Inconnue'        as energy_family,
        null              as power_kw,
        null              as power_hp,
        null              as launch_date,
        null              as launch_year,
        null              as list_price_eur,
        0                 as nb_records,
        0                 as nb_providers,
        false             as is_multi_source,
        false             as has_conflict,
        'unknown_member'  as match_method

)

select * from vehicles
union all by name
select * from unknown_member
