-- clean.sql - terna_elettricita_per_settore
-- Input: XLSX da Terna Download Center (ElectricalEnergy)
-- Colonne: Anno, Regione, Provincia, Settore, Consumo (GWh)

SELECT
    cast_int("Anno") AS anno,
    -- La fonte alterna "Valle d'Aosta" (2000-2020) e "Valle D'Aosta" (2021-2024):
    -- normalizzato al nome canonico usato negli altri dataset del repo.
    CASE
        WHEN LOWER(normalize_string("Regione")) = 'valle d''aosta' THEN 'Valle d''Aosta'
        ELSE normalize_string("Regione")
    END AS regione,
    -- Anni vecchi con mojibake della fonte ("ForlÃ¬-Cesena") accanto a "Forlì-Cesena".
    CASE
        WHEN normalize_string("Provincia") LIKE 'Forl%-Cesena' THEN 'Forlì-Cesena'
        ELSE normalize_string("Provincia")
    END AS provincia,
    normalize_string("Settore") AS settore,
    ROUND(SUM(cast_double("Consumo (GWh)")), 3) AS consumo_gwh
FROM raw_input
WHERE cast_int("Anno") IS NOT NULL
  AND normalize_string("Settore") IS NOT NULL
  AND cast_double("Consumo (GWh)") >= 0
GROUP BY 1, 2, 3, 4
ORDER BY 1 DESC, 2, 3, 4
