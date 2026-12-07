-- Dimension pays : 1 ligne = 1 pays.
select
    country_code     as country_key,
    country_code,
    country_name,
    country_name_en
from {{ ref('ref_countries') }}
