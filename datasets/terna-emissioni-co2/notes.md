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

- ⚠️ **Casing del gas cambiato dalla fonte dal 2021**: `Gas naturale` nel 2000–2020 (391 righe), `Gas Naturale` nel 2021–2024 (80 righe). Il clean non unifica il casing: aggregazioni per combustibile sull'intera serie vanno normalizzate a valle (es. `lower(combustibile)`) per non spezzare la serie.
- **Misure nullable nella fonte**: `produzione` 83 NULL, `emissioni_mt` 136 NULL. Restano `NULL`, non zero.
- Unità: `emissioni_mt` in milioni di tonnellate (Mt); `produzione` in GWh (usata dai mart per l'intensità in g/kWh).
- Il clean filtra le righe senza `Anno` numerico (footer) e senza `Combustibile`.

## Mart

- `mart_emissioni_combustibile` — `[anno, combustibile]`: emissioni (esclusi NULL), quota % sul totale nazionale dell'anno e produzione.
- `mart_emissioni_regione` — `[anno, regione]`: emissioni (NULL convertiti in 0 con `COALESCE`), produzione e `intensita_carbone_g_kwh` (`emissioni_mt * 1e6 / produzione`, solo se produzione > 0).
