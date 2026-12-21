-- clean.sql - terna_electricity_by_source
-- Input: workbook XLSX, foglio Export
-- Obiettivo: normalizzare colonne e scartare la riga finale di testo "Applied filters..."

with base as (
    SELECT
        cast_int("Anno") AS anno,
        normalize_string("Tipo produzione") AS tipo_produzione,
        normalize_string("Regione") AS regione,
        normalize_string("Provincia") AS provincia,
        normalize_string("Fonte") AS fonte,
        cast_double("Produzione (GWh)") AS produzione_gwh
    FROM raw_input
    WHERE cast_int("Anno") IS NOT NULL
      AND "Produzione (GWh)" IS NOT NULL
)
-- La fonte ripete alcune combinazioni anno×tipo×regione×provincia×fonte con
-- valori diversi o identici: `occorrenza` è un identificativo tecnico di riga,
-- non un ranking, e preserva tutte le righe della fonte.
SELECT *,
    ROW_NUMBER() OVER (PARTITION BY anno, tipo_produzione, regione, provincia, fonte) AS occorrenza
FROM base
