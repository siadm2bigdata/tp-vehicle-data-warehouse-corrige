{{ config(severity='warn') }}
-- Exercice 3 : un fait doit avoir des volumes strictement positifs.
select registration_key, registrations
from {{ ref('fct_registrations') }}
where registrations <= 0
