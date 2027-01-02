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

## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21 su 25 anni: clean 17.652 righe,
25 file, nessun NULL su anno/tipo/regione/provincia/fonte/valore; 158 gruppi
duplicati (316 righe) con `produzione_gwh` diverso (in prevalenza
Termoelettrico): sono righe distinte della fonte, preservate e sommate dai mart
(come già faceva il loader clean). Fonti nette: Eolico, Fotovoltaico,
Geotermoelettrico, Idrico, Termoelettrico + `Accumulo Stand Alone` dal 2023.

- `mart_mix_regioni` — invariato (500 righe in 25 anni): 20 regioni/anno,
  `totale_regione_gwh_netta`, `rinnovabili_gwh`, `quota_rinnovabili_pct`,
  `ranking_rinnovabili`, `classificazione`. Nota: la vecchia nota diceva "mix per
  fonte", ma il mart è per regione (il dettaglio per fonte è ora in
  `mart_serie_regione_fonte`).
- `mart_serie_italia` — **nuovo** (serie/KPI): 25 righe, `produzione_totale_gwh_netta`,
  `rinnovabili_gwh`, `quota_rinnovabili_pct`, `termoelettrico_gwh`,
  `quota_termoelettrico_pct`, `altro_gwh`, `quota_altro_pct`, `n_regioni`.
  2024: 263.229,3 GWh netti, rinnovabili 116.737,0 GWh (44,35%),
  termoelettrico 146.360,8 GWh (55,60%), altro/Accumulo Stand Alone 131,5 GWh
  (0,05%): le tre quote sommano 100%.
- `mart_composizione_fonte` — **nuovo** (composition/series per fonte): 127 righe
  (5 fonti/anno, +Accumulo Stand Alone nel 2023-2024), `produzione_gwh_netta`,
  `quota_nazionale_pct`, `ranking_fonte`.
- `mart_serie_regione_fonte` — **nuovo** (dettaglio/mix regionale): 1.892 righe,
  `produzione_gwh_netta`, `quota_regionale_pct` sul totale netto regionale.
- `mart_mix_province` — **nuovo** (mappa provinciale): 2.675 righe
  (25 anni; 103-110 province per anno), `[anno, regione, provincia]` con
  `totale_provincia_gwh_netta`, `rinnovabili_gwh`, `quota_rinnovabili_pct`,
  `ranking_rinnovabili`, `classificazione` (stesse soglie di `mart_mix_regioni`).
  Se il totale netto della provincia è 0, `quota_rinnovabili_pct` e
  `classificazione` restano NULL. Province alla granularità della fonte:
  `Bolzano/Bozen` (con slash) e `Trento` sono separate. Regole: `not_null` su
  `anno, regione, provincia`; `primary_key [anno, regione, provincia]`;
  `min_rows` 100 (minimo 103 province/anno). Verifica 2000-2024: 0 quote nulle
  negli output del toolkit. I nomi geografici del clean sono già canonici
  (20 regioni, 111 province, come i consumi).
- Riconciliazioni: per tutti gli anni `mart_serie_italia` = `mart_mix_regioni` =
  somma clean Netta; quote per anno e per regione sommano 100%.
- Dati 2017: nessuna anomalia nei dati correnti (Eolico 17.565,3 GWh su 93
  province, Fotovoltaico 24.016,8 su 107; coerenti con 2016). La pagina DE
  esclude ancora il 2017: da rivedere lato Explorer quando si migra il loader.
- Regole: `not_null` su chiavi dei nuovi mart e `required_columns` estese;
  `required_tables` aggiornato. Test: `tests/test_mart_semantica.py`.
- **Mappe DE**: i mart provinciali hanno solo il nome provincia; prima
  dell'uso servono codici territoriali ufficiali e verifica compatibilità con i
  confini ISTAT 2025 (PR successiva).
