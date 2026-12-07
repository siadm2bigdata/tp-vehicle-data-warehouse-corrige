-- Dimension fournisseur : 1 ligne = 1 fournisseur de données.
select
    provider_code    as provider_key,
    provider_code,
    provider_name,
    priority,
    description
from {{ ref('ref_providers') }}
