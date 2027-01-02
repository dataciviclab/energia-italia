-- Mart: produzione elettrica netta per provincia e fonte (mappa provinciale)
-- Stesso perimetro di mart_mix_regioni, con Trento e Bolzano separate.
WITH fonti_rinnovabili AS (
    SELECT 'Fotovoltaico' AS fonte UNION ALL
    SELECT 'Eolico' UNION ALL
    SELECT 'Idrico' UNION ALL
    SELECT 'Geotermoelettrico' UNION ALL
    SELECT 'Bioenergie'
),
netta AS (
    SELECT
        anno,
        regione,
        provincia,
        fonte,
        SUM(produzione_gwh) AS produzione_gwh_netta
    FROM clean_input
    WHERE tipo_produzione = 'Netta'
      AND provincia IS NOT NULL
    GROUP BY anno, regione, provincia, fonte
),
totali_provincia AS (
    SELECT anno, regione, provincia, SUM(produzione_gwh_netta) AS totale_provincia_gwh_netta
    FROM netta
    GROUP BY anno, regione, provincia
),
rinnovabili_provincia AS (
    SELECT n.anno, n.regione, n.provincia, SUM(n.produzione_gwh_netta) AS rinnovabili_gwh
    FROM netta n
    JOIN fonti_rinnovabili f ON n.fonte = f.fonte
    GROUP BY n.anno, n.regione, n.provincia
),
per_provincia AS (
    SELECT
        t.anno,
        t.regione,
        t.provincia,
        t.totale_provincia_gwh_netta,
        COALESCE(r.rinnovabili_gwh, 0) AS rinnovabili_gwh,
        COALESCE(r.rinnovabili_gwh, 0) / NULLIF(t.totale_provincia_gwh_netta, 0) AS frazione_rinnovabili
    FROM totali_provincia t
    LEFT JOIN rinnovabili_provincia r USING (anno, regione, provincia)
)
SELECT
    anno,
    regione,
    provincia,
    ROUND(totale_provincia_gwh_netta, 6) AS totale_provincia_gwh_netta,
    ROUND(rinnovabili_gwh, 6) AS rinnovabili_gwh,
    ROUND(frazione_rinnovabili * 100, 2) AS quota_rinnovabili_pct,
    RANK() OVER (
        PARTITION BY anno
        ORDER BY frazione_rinnovabili DESC
    ) AS ranking_rinnovabili,
    CASE
        WHEN frazione_rinnovabili IS NULL THEN NULL
        WHEN frazione_rinnovabili * 100 > 50 THEN 'leader'
        WHEN frazione_rinnovabili * 100 > 30 THEN 'good'
        WHEN frazione_rinnovabili * 100 > 15 THEN 'developing'
        ELSE 'lagging'
    END AS classificazione
FROM per_provincia
ORDER BY anno, regione, provincia
