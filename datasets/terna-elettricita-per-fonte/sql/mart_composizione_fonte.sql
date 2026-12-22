-- Mart: produzione elettrica netta nazionale per anno e fonte
-- Grano: anno × fonte. `quota_nazionale_pct` sul totale nazionale dell'anno.
WITH netta AS (
    SELECT
        anno,
        fonte,
        SUM(produzione_gwh) AS produzione_gwh_netta
    FROM clean_input
    WHERE tipo_produzione = 'Netta'
    GROUP BY anno, fonte
)
SELECT
    anno,
    fonte,
    ROUND(produzione_gwh_netta, 3) AS produzione_gwh_netta,
    ROUND(produzione_gwh_netta / NULLIF(SUM(produzione_gwh_netta) OVER (PARTITION BY anno), 0) * 100, 2) AS quota_nazionale_pct,
    RANK() OVER (PARTITION BY anno ORDER BY produzione_gwh_netta DESC) AS ranking_fonte
FROM netta
ORDER BY anno, ranking_fonte, fonte
