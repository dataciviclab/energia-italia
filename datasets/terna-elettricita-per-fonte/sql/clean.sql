-- clean.sql - terna_electricity_by_source
-- Input: workbook XLSX, foglio Export
-- Obiettivo: normalizzare colonne e scartare la riga finale di testo "Applied filters..."

with base as (
    SELECT
        CAST("Anno" AS INTEGER) AS anno,
        TRIM(CAST("Tipo produzione" AS VARCHAR)) AS tipo_produzione,
        TRIM(CAST("Regione" AS VARCHAR)) AS regione,
        TRIM(CAST("Provincia" AS VARCHAR)) AS provincia,
        TRIM(CAST("Fonte" AS VARCHAR)) AS fonte,
        CAST("Produzione (GWh)" AS DOUBLE) AS produzione_gwh
    FROM raw_input
    WHERE TRY_CAST("Anno" AS INTEGER) IS NOT NULL
      AND "Produzione (GWh)" IS NOT NULL
)
-- La fonte ripete alcune combinazioni anno×tipo×regione×provincia×fonte con
-- valori diversi o identici: `occorrenza` è un identificativo tecnico di riga,
-- non un ranking, e preserva tutte le righe della fonte.
SELECT *,
    ROW_NUMBER() OVER (PARTITION BY anno, tipo_produzione, regione, provincia, fonte) AS occorrenza
FROM base
