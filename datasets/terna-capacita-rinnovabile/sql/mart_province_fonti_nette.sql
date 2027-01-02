-- Mart: capacità rinnovabile netta per provincia e fonte (mappa provinciale)
-- Stesso perimetro di mart_regioni_fonti_nette, con Trento e Bolzano separate.
WITH base AS (
    SELECT
        anno,
        regione,
        provincia,
        fonti,
        SUM(potenza_mw) AS potenza_totale_mw,
        COUNT(*) AS record_count
    FROM clean_input
    WHERE tipo_capacita = 'Netta'
      AND provincia IS NOT NULL
    GROUP BY anno, regione, provincia, fonti
),
totali AS (
    SELECT anno, regione, provincia, SUM(potenza_totale_mw) AS totale_provinciale_mw
    FROM base
    GROUP BY anno, regione, provincia
)
SELECT
    b.anno,
    b.regione,
    b.provincia,
    b.fonti,
    b.potenza_totale_mw,
    b.record_count,
    ROUND(b.potenza_totale_mw / NULLIF(t.totale_provinciale_mw, 0) * 100, 2) AS quota_fonte_pct,
    ROUND(b.potenza_totale_mw / NULLIF(t.totale_provinciale_mw, 0) * 100, 2) AS quota_provincia_pct,
    COALESCE(b.anno = 2009 AND b.fonti = 'Fotovoltaico', FALSE) AS anomalia_fonte,
    CASE WHEN b.anno = 2009 AND b.fonti = 'Fotovoltaico'
         THEN 'FV 2009: capacita netta 88,1 MW vs 431,9 MW (2008) e 3.469,9 MW (2010) nella fonte' END AS anomalia_fonte_motivo,
    RANK() OVER (PARTITION BY b.anno ORDER BY t.totale_provinciale_mw DESC) AS ranking_capacity
FROM base b
JOIN totali t ON b.anno = t.anno AND b.regione = t.regione AND b.provincia = t.provincia
ORDER BY b.anno, b.regione, b.provincia, b.fonti
