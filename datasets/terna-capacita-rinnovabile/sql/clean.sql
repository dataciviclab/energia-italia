with base as (
    select
        cast_int("Anno") as anno,
        normalize_string("Tipo capacità") as tipo_capacita,
        normalize_string("Regione") as regione,
        normalize_string("Provincia") as provincia,
        normalize_string("Fonti") as fonti,
        cast_double("Potenza efficiente (MW)") as potenza_mw
    from raw_input
    where cast_int("Anno") is not null
      and normalize_string("Regione") is not null
      and normalize_string("Provincia") is not null
)
-- La fonte può ripetere la stessa combinazione anno×tipo×regione×provincia×fonte
-- (valori NULL o duplicati): `occorrenza` è un identificativo tecnico di riga,
-- non un ranking, e preserva tutte le righe della fonte.
select *,
    ROW_NUMBER() OVER (PARTITION BY anno, tipo_capacita, regione, provincia, fonti) as occorrenza
from base
