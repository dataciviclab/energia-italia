-- mart.sql - terna_capacita_rinnovabile - Capacity installata per regione/fonte (per anno)
-- Il toolkit esegue questo SQL per ogni anno separatamente.

WITH base AS (
    SELECT
        anno,
        regione,
        fonti,
        SUM(potenza_mw) AS potenza_totale_mw,
        COUNT(*) AS record_count
    FROM clean_input
    WHERE tipo_capacita = 'Netta'
    GROUP BY anno, regione, fonti
),
totali AS (
    SELECT anno, regione, SUM(potenza_totale_mw) AS totale_regionale_mw
    FROM base GROUP BY anno, regione
)
SELECT
    b.anno,
    b.regione,
    b.fonti,
    b.potenza_totale_mw,
    b.record_count,
    -- `quota_fonte_pct` resta per compatibilita' (era l'unica colonna
    -- pubblicata): il denominatore e' il totale REGIONALE dell'anno.
    -- `quota_regionale_pct` e' il nome esplicito da usare nei nuovi consumer.
    -- Nel 2009 quote/ranking delle altre fonti risentono del totale regionale
    -- che include il FV anomalo; anomalia_fonte marca solo la riga FV 2009.
    ROUND(b.potenza_totale_mw / NULLIF(t.totale_regionale_mw, 0) * 100, 2) AS quota_fonte_pct,
    ROUND(b.potenza_totale_mw / NULLIF(t.totale_regionale_mw, 0) * 100, 2) AS quota_regionale_pct,
    COALESCE(b.anno = 2009 AND b.fonti = 'Fotovoltaico', FALSE) AS anomalia_fonte,
    CASE WHEN b.anno = 2009 AND b.fonti = 'Fotovoltaico'
         THEN 'FV 2009: capacita netta 88,1 MW vs 431,9 MW (2008) e 3.469,9 MW (2010) nella fonte' END AS anomalia_fonte_motivo,
    RANK() OVER (ORDER BY t.totale_regionale_mw DESC) AS ranking_capacity
FROM base b
JOIN totali t ON b.anno = t.anno AND b.regione = t.regione
ORDER BY ranking_capacity, b.fonti
