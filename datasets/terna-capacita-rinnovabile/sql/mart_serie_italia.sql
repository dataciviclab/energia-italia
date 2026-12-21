-- Mart: capacità rinnovabile netta nazionale per anno (serie/KPI)
-- Grano: anno. Somma di `mart_regioni_fonti_nette` su regioni e fonti (solo
-- tipo_capacita = 'Netta'); `potenza_mw` NULL nella fonte è ignorata dal SUM.
WITH per_fonte AS (
    SELECT
        anno,
        fonti,
        SUM(potenza_mw) AS potenza_mw
    FROM clean_input
    WHERE tipo_capacita = 'Netta'
    GROUP BY anno, fonti
)
SELECT
    anno,
    ROUND(COALESCE(SUM(potenza_mw), 0), 3) AS potenza_totale_mw,
    COUNT(*) FILTER (WHERE potenza_mw IS NOT NULL) AS n_fonti
FROM per_fonte
GROUP BY anno
ORDER BY anno
