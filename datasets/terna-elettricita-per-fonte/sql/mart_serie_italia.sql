-- Mart: produzione elettrica netta nazionale per anno (serie/KPI)
-- Grano: anno. Rinnovabili = Fotovoltaico, Eolico, Idrico, Geotermoelettrico,
-- Bioenergie (stessa definizione di `mart_mix_regioni`).
WITH netta AS (
    SELECT
        anno,
        regione,
        fonte,
        SUM(produzione_gwh) AS produzione_gwh_netta
    FROM clean_input
    WHERE tipo_produzione = 'Netta'
    GROUP BY anno, regione, fonte
)
SELECT
    anno,
    ROUND(SUM(produzione_gwh_netta), 3) AS produzione_totale_gwh_netta,
    ROUND(SUM(CASE WHEN fonte IN (
        'Fotovoltaico', 'Eolico', 'Idrico', 'Geotermoelettrico', 'Bioenergie'
    ) THEN produzione_gwh_netta ELSE 0 END), 3) AS rinnovabili_gwh,
    ROUND(SUM(CASE WHEN fonte IN (
        'Fotovoltaico', 'Eolico', 'Idrico', 'Geotermoelettrico', 'Bioenergie'
    ) THEN produzione_gwh_netta ELSE 0 END)
        / NULLIF(SUM(produzione_gwh_netta), 0) * 100, 2) AS quota_rinnovabili_pct,
    ROUND(SUM(CASE WHEN fonte = 'Termoelettrico' THEN produzione_gwh_netta ELSE 0 END), 3) AS termoelettrico_gwh,
    ROUND(SUM(CASE WHEN fonte = 'Termoelettrico' THEN produzione_gwh_netta ELSE 0 END)
        / NULLIF(SUM(produzione_gwh_netta), 0) * 100, 2) AS quota_termoelettrico_pct,
    -- Voce residua (es. Accumulo Stand Alone): rende esplicito il 100%.
    ROUND(SUM(CASE WHEN COALESCE(fonte, '') NOT IN (
        'Fotovoltaico', 'Eolico', 'Idrico', 'Geotermoelettrico', 'Bioenergie',
        'Termoelettrico'
    ) THEN produzione_gwh_netta ELSE 0 END), 3) AS altro_gwh,
    ROUND(SUM(CASE WHEN COALESCE(fonte, '') NOT IN (
        'Fotovoltaico', 'Eolico', 'Idrico', 'Geotermoelettrico', 'Bioenergie',
        'Termoelettrico'
    ) THEN produzione_gwh_netta ELSE 0 END)
        / NULLIF(SUM(produzione_gwh_netta), 0) * 100, 2) AS quota_altro_pct,
    COUNT(DISTINCT CASE WHEN produzione_gwh_netta IS NOT NULL THEN regione END) AS n_regioni
FROM netta
GROUP BY anno
ORDER BY anno
