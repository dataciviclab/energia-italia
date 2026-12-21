-- Mart: produzione elettrica netta per anno, regione e fonte (dettaglio/mix)
-- Grano: anno × regione × fonte. `quota_regionale_pct` sul totale netto della
-- regione nell'anno. Le occorrenze duplicate della fonte sono sommate.
WITH netta AS (
    SELECT
        anno,
        regione,
        fonte,
        SUM(produzione_gwh) AS produzione_gwh_netta
    FROM clean_input
    WHERE tipo_produzione = 'Netta'
    GROUP BY anno, regione, fonte
),
totali AS (
    SELECT
        anno,
        regione,
        SUM(produzione_gwh_netta) AS totale_regione_gwh_netta
    FROM netta
    GROUP BY anno, regione
)
SELECT
    n.anno,
    n.regione,
    n.fonte,
    ROUND(n.produzione_gwh_netta, 3) AS produzione_gwh_netta,
    ROUND(n.produzione_gwh_netta / NULLIF(t.totale_regione_gwh_netta, 0) * 100, 2) AS quota_regionale_pct
FROM netta n
JOIN totali t USING (anno, regione)
ORDER BY n.anno, n.regione, n.fonte
