-- clean.sql - terna_hydro_power
-- Fonte: Terna Download Center (HydroPower)
-- Produzione idroelettrica per provincia e tipo di impianto.
-- "Impianto idrico" arriva come 'Bacino' / 'Fluente' / 'Serbatoio (compresi
-- eventuali pompaggi)': normalizzato a Bacino/Fluente/Serbatoio.

with base as (
    select
        cast_int("Anno") as anno,
        normalize_string("Tipo produzione") as tipo_produzione,
        normalize_string("Regione") as regione,
        normalize_string("Provincia") as provincia,
        case
            when normalize_string("Impianto idrico") like 'Serbatoio%' then 'Serbatoio'
            else normalize_string("Impianto idrico")
        end as tipo_impianto,
        cast_double("Produzione (GWh)") as produzione_gwh
    from raw_input
    where cast_int("Anno") is not null
      and normalize_string("Regione") is not null
      and normalize_string("Provincia") is not null
)
-- La fonte può avere più righe per la stessa combinazione (es. Serbatoio con
-- più bacini): `occorrenza` è un identificativo tecnico di riga, non un
-- ranking, e preserva tutte le righe della fonte.
select *,
    ROW_NUMBER() OVER (PARTITION BY anno, tipo_produzione, regione, provincia, tipo_impianto) as occorrenza
from base
