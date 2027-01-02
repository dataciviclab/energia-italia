-- Mart: consumi elettrici per anno, regione, provincia e settore (mappa provinciale)
-- Lo storico `mart_consumi_settore_provincia` resta regionale nonostante il nome;
-- questo mart espone il dettaglio provinciale del clean, con Trento e
-- Bolzano/Bozen separate (etichette della fonte).
SELECT
    anno,
    regione,
    provincia,
    settore,
    ROUND(SUM(consumo_gwh), 3) AS consumo_gwh
FROM clean_input
WHERE provincia IS NOT NULL
GROUP BY anno, regione, provincia, settore
ORDER BY anno DESC, regione, provincia, settore
