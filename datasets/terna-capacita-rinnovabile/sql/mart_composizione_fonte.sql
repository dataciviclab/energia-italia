-- Mart: composizione della capacità rinnovabile netta per anno e fonte
-- Grano: anno × fonte. `quota_fonte_pct` sul totale nazionale dell'anno.
WITH per_fonte AS (
    SELECT
        anno,
        fonti,
        SUM(potenza_mw) AS potenza_mw,
        COUNT(*) AS record_count
    FROM clean_input
    WHERE tipo_capacita = 'Netta'
    GROUP BY anno, fonti
)
SELECT
    anno,
    fonti,
    ROUND(potenza_mw, 3) AS potenza_totale_mw,
    record_count,
    ROUND(potenza_mw / NULLIF(SUM(potenza_mw) OVER (PARTITION BY anno), 0) * 100, 2) AS quota_fonte_pct,
    RANK() OVER (PARTITION BY anno ORDER BY potenza_mw DESC) AS ranking_fonte
FROM per_fonte
ORDER BY anno, ranking_fonte, fonti
