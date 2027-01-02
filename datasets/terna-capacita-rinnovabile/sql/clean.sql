with raw_clean as (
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
),
base as (
    select
        anno,
        tipo_capacita,
        case
            when lower(regione) = 'valle d''aosta' then 'Valle d''Aosta'
            else regione
        end as regione,
        -- La fonte alterna grafie con "0" al posto del trattino:
        -- Olbia0tempio (Netta 2007-2016) e Verbano0cusio0ossola (Netta 2000-2009).
        case
            when lower(provincia) = 'olbia0tempio' then 'Olbia-Tempio'
            when lower(provincia) = 'verbano0cusio0ossola' then 'Verbano-Cusio-Ossola'
            else provincia
        end as provincia,
        fonti,
        potenza_mw
    from raw_clean
)
-- La fonte può ripetere la stessa combinazione anno×tipo×regione×provincia×fonte
-- (valori NULL o duplicati): `occorrenza` è un identificativo tecnico di riga,
-- non un ranking, e preserva tutte le righe della fonte.
select *,
    ROW_NUMBER() OVER (PARTITION BY anno, tipo_capacita, regione, provincia, fonti) as occorrenza
from base
