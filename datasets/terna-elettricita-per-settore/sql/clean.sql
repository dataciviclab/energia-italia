-- clean.sql - terna_elettricita_per_settore
-- Input: XLSX da Terna Download Center (ElectricalEnergy)
-- Colonne: Anno, Regione, Provincia, Settore, Consumo (GWh)

SELECT
    cast_int("Anno") AS anno,
    normalize_string("Regione") AS regione,
    normalize_string("Provincia") AS provincia,
    normalize_string("Settore") AS settore,
    ROUND(SUM(cast_double("Consumo (GWh)")), 3) AS consumo_gwh
FROM raw_input
WHERE cast_int("Anno") IS NOT NULL
  AND normalize_string("Settore") IS NOT NULL
  AND cast_double("Consumo (GWh)") >= 0
GROUP BY 1, 2, 3, 4
ORDER BY 1 DESC, 2, 3, 4
