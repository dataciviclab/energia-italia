# Note tecniche — terna_emissioni_co2

## Fonte

Terna Download Center, dataset `GrossVsCO2Emissions` (XLSX, foglio `Export`):
`https://dati.terna.it/api/sitecore/dati/downloadcenter/records?f=xlsx&filterDataset=GrossVsCO2Emissions&filterYear={year}&filterMonth=12&...`
`years` 2000–2024 (25 annualità).

## Grano e chiave

- 1 riga = anno × combustibile × regione (2.264 righe; 20 regioni).
- Chiave naturale: `[anno, combustibile, regione]`. Verificata su 2.264 righe: 0 duplicati, 0 NULL.
- 5 combustibili (con il gas in due varianti di etichetta, vedi caveat): Altri, Bioenergie, Gas naturale/Gas Naturale, Petroliferi, Solidi.

## Qualità e caveat

- **Casing del gas normalizzato nel clean (2026-12-21)**: la fonte usa `Gas naturale` nel 2000–2020 (391 righe) e `Gas Naturale` nel 2021–2024 (80 righe); `clean.sql` unifica a `Gas naturale` (471 righe 2000-2024), così la serie del gas non si spezza tra anni. Test: `tests/test_clean_emissioni.py`.
- **Misure nullable nella fonte**: `produzione` 83 NULL, `emissioni_mt` 136 NULL. Restano `NULL`, non zero.
- Unità: `emissioni_mt` in milioni di tonnellate (Mt); `produzione` in GWh (usata dai mart per l'intensità in g/kWh).
- Il clean filtra le righe senza `Anno` numerico (footer) e senza `Combustibile`.

## Mart

- `mart_emissioni_combustibile` — `[anno, combustibile]`: emissioni (esclusi NULL), quota % sul totale nazionale dell'anno e produzione.
- `mart_emissioni_regione` — `[anno, regione]`: emissioni (NULL convertiti in 0 con `COALESCE`), produzione e `intensita_carbone_g_kwh` (`emissioni_mt * 1e6 / produzione`, solo se produzione > 0).


## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21 su 25 anni (2000-2024): clean
2.264 righe, 5 combustibili (`Altri`, `Bioenergie`, `Gas naturale`, `Petroliferi`,
`Solidi`); `produzione` NULL 83, `emissioni_mt` NULL 136 (restano NULL nel clean).

- `mart_emissioni_combustibile` — 125 righe (5 combustibili × 25 anni), chiave
  `[anno, combustibile]`: gas unificato come `Gas naturale` per tutti gli anni;
  emissioni escludono i NULL; quota % sul totale nazionale dell'anno. 2024:
  Gas naturale 43,93 Mt (77,89%).
- `mart_emissioni_regione` — 500 righe (20 regioni × 25 anni), chiave
  `[anno, regione]`: emissioni (NULL→0 con COALESCE), produzione e
  `intensita_carbone_g_kwh`.
- Regole: aggiunti `not_null` su chiavi/emissioni dei due mart. Test:
  `tests/test_clean_emissioni.py`.
