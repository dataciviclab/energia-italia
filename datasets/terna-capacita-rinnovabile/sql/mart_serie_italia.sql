-- Mart: capacità rinnovabile netta nazionale per anno (serie/KPI)
-- Grano: anno. Somma di `mart_regioni_fonti_nette` su regioni e fonti (solo
-- tipo_capacita = 'Netta'); `potenza_mw` NULL nella fonte è ignorata dal SUM.
-- `anomalia_fonte` marca l'anno 2009 (somma nazionale influenzata dal FV rotto:
-- 88,1 MW contro 431,9 MW nel 2008 e 3.469,9 MW nel 2010).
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
    ROUND(SUM(potenza_mw), 3) AS potenza_totale_mw,
    COUNT(*) FILTER (WHERE potenza_mw IS NOT NULL) AS n_fonti,
    COALESCE(anno = 2009, FALSE) AS anomalia_fonte,
    CASE WHEN anno = 2009
         THEN 'FV 2009: capacita netta 88,1 MW vs 431,9 MW (2008) e 3.469,9 MW (2010) nella fonte' END AS anomalia_fonte_motivo
FROM per_fonte
GROUP BY anno
ORDER BY anno
