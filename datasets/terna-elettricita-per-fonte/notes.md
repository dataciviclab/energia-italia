# Note tecniche — terna_elettricita_per_fonte

## Fonte

Terna Download Center, dataset `ElectricityBySource` (XLSX, foglio `Export`):
`https://dati.terna.it/api/sitecore/dati/downloadcenter/records?f=xlsx&filterDataset=ElectricityBySource&filterYear={year}&filterMonth=12&...`
`years` 2000–2024 (25 annualità), `pageSize=5000`.

## Grano e chiave

- 1 riga = anno × tipo produzione (Lorda/Netta) × regione × provincia × fonte (17.323 righe), più `occorrenza`.
- Chiave naturale della fonte: `[anno, tipo_produzione, regione, provincia, fonte]`. La fonte ripete 217 combinazioni (tutte doppie, 434 righe in più): in 158 gruppi la `produzione_gwh` differisce tra le due righe, in 59 è identica.
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, **non un ranking**, usato solo per rendere unica la PK `[anno, tipo_produzione, regione, provincia, fonte, occorrenza]`. Tutte le righe della fonte sono preservate.

## Qualità e caveat (anomalie nella fonte Terna)

- **2017 produzione Netta parziale**: Eolico 4.861 GWh con sole 43 province (~96 nel 2016, reale ~17.800 GWh); Fotovoltaico 193 GWh (reale ~19.000 GWh). Il file Terna 2017 è compromesso su queste due fonti.
- **2000–2007 valori FV/Eolico molto bassi**: copertura provinciale parziale nell'era di bassa penetrazione (impatto trascurabile sui totali nazionali moderni).
- I valori sono fedeli alla fonte (nessuna imputazione); il compose `energia-incroci` marca questi punti con `cf_sospetto`.

## Mart

- `mart_mix_regioni` — `[anno, regione]`: totale regione, quota rinnovabili e mix per fonte.
