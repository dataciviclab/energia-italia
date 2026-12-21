-- clean.sql - terna_emissioni_co2 - Emissioni CO2 per combustibile e regione
-- Fonte: Terna Download Center (GrossVsCO2Emissions)

SELECT
    cast_int("Anno") AS anno,
    -- La fonte cambia casing dal 2021 ("Gas Naturale" vs "Gas naturale"):
    -- normalizzato a "Gas naturale" per non spezzare la serie del gas nei mart.
    CASE
        WHEN LOWER(normalize_string("Combustibile")) = 'gas naturale' THEN 'Gas naturale'
        ELSE normalize_string("Combustibile")
    END AS combustibile,
    cast_double("Produzione") AS produzione,
    normalize_string("Regione") AS regione,
    cast_double("Emissioni (milioni di tonnellate)") AS emissioni_mt
FROM raw_input
WHERE cast_int("Anno") IS NOT NULL
  AND normalize_string("Combustibile") IS NOT NULL
