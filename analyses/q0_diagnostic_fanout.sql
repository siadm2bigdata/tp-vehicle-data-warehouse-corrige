-- Q0 - DIAGNOSTIC (obligatoire)
-- Un collègue veut le nombre total d'immatriculations de véhicules connus des fournisseurs.
-- Sa requête ci-dessous renvoie un total bien supérieur à sum(registrations) de fct_registrations.
-- 1) Exécutez-la et comparez au vrai total.
-- 2) Expliquez pourquoi le total est faux (pensez au GRAIN des deux tables).
-- 3) Proposez une requête correcte.

select sum(f.registrations) as total_registrations
from {{ ref('fct_registrations') }} as f
inner join {{ ref('fct_vehicle_records') }} as r
    on f.vehicle_key = r.vehicle_key

-- @solution-begin ex4
-- Réponse : jointure fait-fait sur vehicle_key, clé NON unique dans fct_vehicle_records
-- (1 ligne par enregistrement fournisseur : 2 lignes pour un véhicule multi-source,
-- des dizaines pour le membre inconnu '-1'). Chaque immatriculation est donc comptée
-- plusieurs fois (« fan-out »). Correction : passer par la dimension (clé unique)
-- ou agréger chaque fait au même grain avant de joindre.
--
-- select sum(f.registrations) as total_registrations
-- from {{ ref('fct_registrations') }} as f
-- where f.vehicle_key <> '-1'   -- véhicules connus d'au moins un fournisseur
-- @solution-end
