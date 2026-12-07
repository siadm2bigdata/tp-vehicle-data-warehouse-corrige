-- Dimension calendrier : 1 ligne = 1 jour (2020-01-01 -> 2025-12-31).
-- Les faits mensuels pointent sur le 1er jour du mois.
with days as (

    select cast(d as date) as date_day
    from generate_series(date '2020-01-01', date '2025-12-31', interval 1 day) as t(d)

)

select
    cast(strftime(date_day, '%Y%m%d') as integer)       as date_key,
    date_day                                            as date,
    year(date_day)                                      as year,
    quarter(date_day)                                   as quarter,
    'T' || quarter(date_day)                            as quarter_label,
    month(date_day)                                     as month,
    ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 'Juillet', 'Août',
     'Septembre', 'Octobre', 'Novembre', 'Décembre'][month(date_day)] as month_name,
    strftime(date_day, '%Y-%m')                         as year_month,
    cast(date_trunc('month', date_day) as date)         as month_start_date
from days
