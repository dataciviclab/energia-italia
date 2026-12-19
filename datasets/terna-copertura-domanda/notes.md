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

- **`copertura_gwh` nullable**: 80 righe con valore `NULL` (dato assente/oscurabile nella fonte, non zero). Le altre colonne non hanno NULL.
- Valori in **GWh**; `fonte` e `regione` sono etichette della fonte.
- Il clean espone solo le colonne della fonte, senza aggregazioni.

## Mart

- `mart_copertura_fonte_nazionale` — `[anno, fonte]`: copertura somma per fonte e quota % sul totale nazionale dell'anno.
- `mart_copertura_fonte_regione` — `[anno, regione, fonte]`: copertura in GWh per regione e fonte.
