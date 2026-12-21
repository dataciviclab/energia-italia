-- Mart: capacità rinnovabile netta per anno e regione (mappa/ranking)
-- Grano: anno × regione. `quota_nazionale_pct` e `ranking_capacity` calcolati
-- sul totale nazionale dell'anno; somma su fonti e province.
WITH per_regione AS (
    SELECT
        anno,
        regione,
        SUM(potenza_mw) AS potenza_mw
    FROM clean_input
    WHERE tipo_capacita = 'Netta'
    GROUP BY anno, regione
)
SELECT
    anno,
    regione,
    ROUND(potenza_mw, 3) AS potenza_totale_mw,
    ROUND(potenza_mw / NULLIF(SUM(potenza_mw) OVER (PARTITION BY anno), 0) * 100, 2) AS quota_nazionale_pct,
    RANK() OVER (PARTITION BY anno ORDER BY potenza_mw DESC) AS ranking_capacity
FROM per_regione
ORDER BY anno, ranking_capacity, regione
