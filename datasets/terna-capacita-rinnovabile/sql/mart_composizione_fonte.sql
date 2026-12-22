-- Mart: composizione della capacità rinnovabile netta per anno e fonte
-- Grano: anno × fonte. `quota_nazionale_pct` sul totale nazionale dell'anno.
-- `anomalia_fonte` marca la riga FV 2009 (88,1 MW contro 431,9 MW nel 2008 e
-- 3.469,9 MW nel 2010); nel 2009 quote e ranking delle altre fonti risentono
-- comunque del totale che include il valore anomalo.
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
    ROUND(potenza_mw / NULLIF(SUM(potenza_mw) OVER (PARTITION BY anno), 0) * 100, 2) AS quota_nazionale_pct,
    RANK() OVER (PARTITION BY anno ORDER BY potenza_mw DESC) AS ranking_fonte,
    COALESCE(anno = 2009 AND fonti = 'Fotovoltaico', FALSE) AS anomalia_fonte,
    CASE WHEN anno = 2009 AND fonti = 'Fotovoltaico'
         THEN 'FV 2009: capacita netta 88,1 MW vs 431,9 MW (2008) e 3.469,9 MW (2010) nella fonte' END AS anomalia_fonte_motivo
FROM per_fonte
ORDER BY anno, ranking_fonte, fonti
