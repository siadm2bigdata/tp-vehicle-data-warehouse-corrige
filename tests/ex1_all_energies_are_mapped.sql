{{ config(severity='warn') }}
-- Exercice 1 : toute valeur d'énergie brute doit être reconnue par le seed ref_energy_mapping.
-- Le test échoue s'il renvoie au moins une ligne : chaque ligne = une valeur à ajouter au seed.
select
    provider_code,
    energy_raw,
    count(*) as nb_rows
from {{ ref('int_vehicle_records__unioned') }}
where energy_raw is not null
  and energy_code is null
group by provider_code, energy_raw
