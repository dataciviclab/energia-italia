# Note tecniche — terna_copertura_domanda

## Fonte

Terna Download Center, dataset `ConsumptionBySource` (XLSX, foglio `Export`):
`https://dati.terna.it/api/sitecore/dati/downloadcenter/records?f=xlsx&filterDataset=ConsumptionBySource&filterYear={year}&filterMonth=12&...`
`years` 2005–2024 (20 annualità).

## Grano e chiave

- 1 riga = anno × regione × fonte (3.300 righe).
- Chiave naturale: `[anno, regione, fonte]`. Verificata su 3.300 righe: 0 duplicati, 0 NULL.
- 20 regioni e 10 etichette `fonte` (incluse voci non-FER della fonte: `Saldo import/export`, `Pompaggi`, `Accumulo stand alone`, `Termoelettrico tradizionale`, oltre a Bioenergie, Eolico, Fotovoltaico, Geotermoelettrico, Idrico rinnovabile, Idrico tradizionale).

## Qualità e caveat

- **`copertura_gwh` nullable**: 40 righe con valore `NULL` (20 nel 2020 + 20 nel 2021; dato assente/oscurabile nella fonte, non zero). Le altre colonne non hanno NULL. Nei mart restano 2 righe nazionali con `copertura_gwh`/`quota_pct` NULL (una fonte senza valori in quei due anni) e 40 righe regionali con NULL.
- Valori in **GWh**; `fonte` e `regione` sono etichette della fonte (20 regioni canoniche). `Pompaggi` può essere negativo (es. -557,32 GWh nel 2024) e alcune voci non sono FER (`Saldo import/export`, `Termoelettrico tradizionale`, `Accumulo stand alone`): `quota_pct` è la quota sul totale algebrico dell'anno, non solo sulle rinnovabili.
- Il clean espone solo le colonne della fonte, senza aggregazioni.

## Mart

- `mart_copertura_fonte_nazionale` — `[anno, fonte]`: copertura somma per fonte e quota % sul totale nazionale dell'anno.
- `mart_copertura_fonte_regione` — `[anno, regione, fonte]`: copertura in GWh per regione e fonte.


## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21 (20 anni, 2005-2024): clean
3.300 righe = 20 regioni × (8 fonti 2005-2019, 9 fonti 2020-2024: si aggiungono
`Accumulo stand alone` e `Pompaggi`; `Idrico tradizionale` si ferma al 2019);
0 duplicati chiave, 40 NULL su `copertura_gwh` (2020-2021).

- `mart_copertura_fonte_nazionale`: 165 righe (8/anno fino al 2019, 9 dal 2020),
  somma fonti = clean per tutti gli anni, quote sommano 100% per anno; 2 righe
  con misura/quota NULL (fonti senza dati 2020-2021). 2024: Termoelettrico
  tradizionale 44,66%, Idrico rinnovabile 15,99%, Saldo import/export 15,56%,
  Pompaggi -0,17%.
- `mart_copertura_fonte_regione`: 3.300 righe, 160/anno fino al 2019 e 180 dal
  2020; 40 righe con `copertura_gwh` NULL; somma per anno = clean.
- Regole: `not_null` su chiavi/anno/fonte; note aggiornate; test
  `tests/test_mart_semantica.py`.
