# terna-capacita-rinnovabile — Note

## Espansione serie storica 2026-06-06

Da 2 anni (2023-2024) a 10 anni (2015-2024).

L'API Terna supporta tutti gli anni con `filterYear={year}`. `pageSize` aumentato da 1160 a 5000 per sicurezza.

Run verificati: 2015, 2024 raw+clean+mart OK.

## Espansione 2000-2024 (2026-10-16)

La fonte ha dati dal **2000** (verificato: 1999 vuoto). Estesi gli anni da 2015 a 2000.
I primi anni hanno un parco più piccolo (~830 righe vs ~1100 recenti): `min_rows`
abbassato da 1000 a 800 come floor anti-troncatura.

## Qualità dati — anomalie note nella fonte

- **2009 Fotovoltaico Netta**: somma 88,1 MW su 107 righe, incoerente con
  2008 (431,9 MW) e 2010 (3.469,9 MW), coerenti tra loro. Valori rotti nel file
  Terna, non nel pipeline. Valori fedeli alla fonte in clean; il compose
  `energia-incroci` li marca con `cf_sospetto`.

## Chiave e occorrenza

- 25.087 righe clean (2000–2024). La fonte ripete 435 combinazioni `[anno, tipo_capacita, regione, provincia, fonti]` (327 doppie, 108 triple; 136 con `potenza_mw` identica, 299 con due valori distinti).
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, non un ranking. PK `[anno, tipo_capacita, regione, provincia, fonti, occorrenza]`, righe preservate.
- `potenza_mw` è `NULL` per combinazioni senza capacità dichiarata (non zero implicito).
- **Normalizzazione nomi (review PR #47)**: regione `Valle D'Aosta` → `Valle d'Aosta` (come produzione e consumi); provincia `Olbia0tempio` (Netta 2007-2016) → `Olbia-Tempio` e `Verbano0cusio0ossola` (Netta 2000-2009) → `Verbano-Cusio-Ossola`. Righe preservate, 111 province canoniche distinte.

## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21 su 25 anni (2000-2024): clean
25.087 righe, 25 file; somma netta 997.323 MW (valori non null; 7.831 righe con
`potenza_mw` NULL in clean, non zero implicito). `occorrenza>1` in 435 gruppi
(978 righe), valori NULL/duplicati della fonte: restano preservati e il SUM li
ignora se NULL.

- `mart_regioni_fonti_nette` (2.436 righe in 25 anni): grano anno ×
  regione × fonti, `potenza_totale_mw` (NULL per 2 celle nel 2024), `record_count`,
  `quota_fonte_pct` (alias legacy, denominatore **regionale**),
  `quota_regionale_pct` (nome esplicito, stesso valore), `ranking_capacity`
  (rank regionale ripetuto per fonte), `anomalia_fonte` / `anomalia_fonte_motivo`
  (TRUE solo per anno 2009 × Fotovoltaico).
- `mart_serie_italia` — **nuovo** (serie/KPI): 25 righe (una per anno),
  `potenza_totale_mw`, `n_fonti`, `anomalia_fonte` / `anomalia_fonte_motivo`
  (TRUE sull'anno 2009, perché la somma nazionale è influenzata dal FV);
  solo `tipo_capacita = 'Netta'`. 2024: 73.858,3 MW (Fotovoltaico 37.002,1 MW =
  50,10%).
- `mart_composizione_fonte` — **nuovo** (composition/series per fonte): 125 righe
  (5 fonti × 25 anni), `potenza_totale_mw`, `quota_nazionale_pct` (denominatore
  **nazionale**), `ranking_fonte`, `anomalia_fonte` / `anomalia_fonte_motivo`
  (TRUE per FV 2009).
- `mart_ranking_regione` — **nuovo** (mappa/ranking): 500 righe (20 regioni × 25
  anni), `potenza_totale_mw`, `quota_nazionale_pct`, `ranking_capacity`,
  `anomalia_fonte` / `anomalia_fonte_motivo` (TRUE per tutte le regioni nel 2009);
  2024: Lombardia 11.047 MW (14,96%), Puglia 7.181 MW (9,72%).
- `mart_province_fonti_nette` — **nuovo** (mappa provinciale): 12.272 righe,
  grano `[anno, regione, provincia, fonti]` come `mart_regioni_fonti_nette`, con
  `potenza_totale_mw`, `record_count`, `quota_provincia_pct` (denominatore
  provinciale), `ranking_capacity` (rank della provincia nell'anno, calcolato
  in `totali` sul totale provinciale) e `anomalia_fonte` /
  `anomalia_fonte_motivo` (stessa regola 2009 FV). 3.706 righe su 12.272
  (30,2%) hanno `potenza_totale_mw` NULL e `quota_provincia_pct` NULL:
  capacità non dichiarata dalla fonte, non zero. Province alla granularità
  della fonte: `Bolzano/Bozen` (con slash) e `Trento` sono separate. Regole:
  `not_null` su `anno, regione, provincia, fonti, anomalia_fonte`;
  `primary_key [anno, regione, provincia, fonti]`; `min_rows` 400 (minimo 416
  righe/anno).
- Riconciliazioni: per tutti gli anni `mart_serie_italia` = somma clean Netta;
  quote per anno sommano 100%. L'anomalia 2009 Fotovoltaico Netta resta fedele
  alla fonte (88,1 MW su 107 righe, vedi sopra) ed è marcata dai flag
  `anomalia_fonte` nei quattro mart. Denominatori: `mart_regioni_fonti_nette`
  usa il totale regionale; `mart_composizione_fonte` e `mart_ranking_regione`
  usano il totale nazionale. **Nota 2009**: il flag marca il valore anomalo
  (FV) nelle viste per fonte e l'anno intero in serie/ranking, ma nel 2009 le
  quote e i ranking delle altre fonti e di tutte le regioni risentono comunque
  del totale che include il FV anomalo.
- Regole: `not_null` su chiavi/colonne non nullable dei nuovi mart e su chiavi
  del vecchio; `required_tables` aggiornato. Test: `tests/test_mart_semantica.py`,
  `tests/test_clean_capacita.py`.
- DE: il loader `terna-fonti` legge ancora clean e filtra dal 2015; i nuovi mart
  coprono 2000-2024 (il filtro editoriale resta nel loader/pagina).
  **Mappe DE**: i mart provinciali hanno solo il nome provincia; prima
  dell'uso servono codici territoriali ufficiali e verifica compatibilità con i
  confini ISTAT 2025 (PR successiva).
