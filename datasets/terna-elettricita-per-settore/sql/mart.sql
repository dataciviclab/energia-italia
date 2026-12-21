-- mart.sql - terna_electrical_energy_by_sector - mart_consumi_settore_provincia
-- Consumi elettrici per anno, regione e settore (le province sono sommate).
-- Il nome storico contiene "provincia" ma il grano è regionale: 20 regioni × 4
-- settori per anno; il dettaglio provinciale resta nel clean.
-- Nota: gli anni 2015-2020 hanno dati disaggregati (piu righe per provincia/settore),
-- il SUM le aggrega correttamente. Il dato e' comparabile con 2021-2024 (gia aggregato).

SELECT
    anno,
    regione,
    settore,
    ROUND(SUM(consumo_gwh), 3) AS consumo_gwh
FROM clean_input
GROUP BY anno, regione, settore
ORDER BY anno DESC, regione, settore
