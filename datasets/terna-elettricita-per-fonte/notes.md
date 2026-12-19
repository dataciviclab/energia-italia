# Note tecniche — terna_elettricita_per_fonte

## Fonte

Terna Download Center, dataset `ElectricityBySource` (XLSX, foglio `Export`):
`https://dati.terna.it/api/sitecore/dati/downloadcenter/records?f=xlsx&filterDataset=ElectricityBySource&filterYear={year}&filterMonth=12&...`
`years` 2000–2024 (25 annualità), `pageSize=5000`.

## Grano e chiave

- 1 riga = anno × tipo produzione (Lorda/Netta) × regione × provincia × fonte (17.652 righe nei dati pubblicati al 2026-12-02), più `occorrenza`.
- Chiave naturale della fonte: `[anno, tipo_produzione, regione, provincia, fonte]`. La fonte ripete 158 combinazioni (tutte doppie; 158 righe in più, 316 righe coinvolte): in tutti i 158 gruppi la `produzione_gwh` differisce tra le due righe (0 gruppi identici).
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, **non un ranking**, usato solo per rendere unica la PK `[anno, tipo_produzione, regione, provincia, fonte, occorrenza]`. Tutte le righe della fonte sono preservate.

## Qualità e caveat

- **2017 Netta (dati correnti)**: Eolico **17.565,3 GWh su 93 province**; Fotovoltaico **24.016,8 GWh su 107 province**. La precedente anomalia 2017 (Eolico 4.861 GWh / 43 province; Fotovoltaico 193 GWh) non è presente nei dati pubblicati.
- **2000–2007 valori FV/Eolico molto bassi**: era di bassa penetrazione; province censite in crescita (Eolico 16→41, Fotovoltaico 8→104); impatto trascurabile sui totali nazionali moderni.
- I valori sono fedeli alla fonte (nessuna imputazione); il compose `energia-incroci` marca i valori fuori range con `cf_sospetto`.

## Mart

- `mart_mix_regioni` — `[anno, regione]`: totale regione, quota rinnovabili e mix per fonte.
