{{ config(severity='warn') }}
-- Exercice 2 : au moins 85 % des enregistrements CarCatalog doivent être rattachés
-- à un code technique (directement ou via la clé composite).
select
    count(*)                                                                  as nb_records,
    avg(case when vehicle_id like 'TVC-%' then 1.0 else 0 end)                as share_with_code
from {{ ref('int_vehicle_records__matched') }}
where provider_code = 'CARCATALOG'
having avg(case when vehicle_id like 'TVC-%' then 1.0 else 0 end) < 0.85
