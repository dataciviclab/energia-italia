-- Mart: capacità rinnovabile netta per anno e regione (mappa/ranking)
-- Grano: anno × regione. `quota_nazionale_pct` e `ranking_capacity` calcolati
-- sul totale nazionale dell'anno; somma su fonti e province.
-- `anomalia_fonte` marca l'anno 2009 (totale nazionale influenzato dal FV rotto:
-- 88,1 MW contro 431,9 MW nel 2008 e 3.469,9 MW nel 2010); tutte le regioni 2009
-- sono influenzate, non solo le righe FV.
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
    RANK() OVER (PARTITION BY anno ORDER BY potenza_mw DESC) AS ranking_capacity,
    COALESCE(anno = 2009, FALSE) AS anomalia_fonte,
    CASE WHEN anno = 2009
         THEN 'FV 2009: capacita netta 88,1 MW vs 431,9 MW (2008) e 3.469,9 MW (2010) nella fonte' END AS anomalia_fonte_motivo
FROM per_regione
ORDER BY anno, ranking_capacity, regione
