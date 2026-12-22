# energia-incroci — Note

Compose mart-only (ADR-005): incroci cross-dataset sui clean Terna di questo repo.

## Tabelle

- `mart_capacity_factor`: produzione netta (per-fonte) ÷ potenza netta (capacita-rinnovabile),
  per regione × fonte × anno (2000-2024, 4 FER), 1.347 righe nel run 2026-12-21.
  Approssimazione standard (produzione annuale su snapshot di fine anno).
- `mart_intensita_regionale`: emissioni di produzione (emissioni-co2) ÷ copertura locale
  della domanda escluso saldo import/export (copertura-domanda) + quota rinnovabile,
  per regione × anno (2005-2024, 400 righe). Coerenza: media ponderata 2023 = 250,8 g/kWh
  vs 257 del bilancio internazionale (confini leggermente diversi).
- `mart_flessibilita_regione`: flessibilità per regione (2024, 20 righe): accumuli (storage),
  VRE installata (capacita) e prodotta (per-fonte), idro per tipo impianto (hydro).
  Indicatori: MWh accumulo per MW VRE, ore di accumulo, quota idro a serbatoio.
  `idro_bacino_twh` e `quota_idro_serbatoio_pct` sono NULL per 2 regioni senza dati idro.
- `mart_flessibilita_nazionale`: serie per anno (2000-2024, 25 righe): VRE installata/prodotta,
  idro serbatoio/bacino/fluente, accumuli (`accumulo_gw`/`gwh` NULL 2000-2023, solo 2024).

## Flessibilità — note

- La VRE è **ricalcolata dai support** (`capacita`, `per-fonte`), non letta da
  `mart_capacity_factor`: evita la dipendenza dall'ordine delle tabelle dello
  stesso run.
- Gli accumuli coprono solo il **2024**: il file Terna 2025-12 non è cumulato
  (82,97 MW vs 10.008 MW) → escluso dal dataset storage.
- Idro "serbatoio" e "bacino" sono flessibilità naturale (invasi), il "fluente" no.

## Flag `cf_sospetto`

Range fisici plausibili per fonte (FV 3-25%, Eolico 8-45%, Idrico 3-60%,
Geotermico 40-100%). Marca anomalie o valori fuori range della **fonte Terna**
(valori fedeli in clean, non corretti); nel run 2026-12-21 sono segnalate 129
righe su 1.347, concentrate negli anni iniziali (piccole potenze/valori bassi) e
nel 2009 Fotovoltaico (capacità 88,1 MW contro 431,9 MW nel 2008 e 3.469,9 MW
nel 2010: tutte le 20 righe regionali FV 2009 sono sospette). I dati 2017
correnti **non** presentano più le vecchie anomalie (FV 24.016,8 GWh, Eolico
17.565,3 GWh). Il capacity factor FV 2024 (~10,9%) resta dentro la soglia
3-25% e non viene flaggato: confronta produzione netta esterna con potenza di
tutti gli impianti, quindi va letto con cautela. Dettagli nei notes/README dei
dataset support (`terna-elettricita-per-fonte`, `terna-capacita-rinnovabile`).

## Convenzioni

- Anno sintetico `2026` nel config: output a livello dataset
  (`out/data/mart/energia_incroci/2026/`), i dati reali sono nelle tabelle.
- Run: `toolkit run mart --config compose/energia-incroci/dataset.yml`
  (richiede i clean+mart dei support già eseguiti).
- Normalizzazione `Valle D'Aosta` → `Valle d'Aosta` (case inconsistency tra anni
  in capacità: il compose la applica su tutte le tabelle per join coerenti).


## Allineamento standard mart (2026-12-21)

Run compose `toolkit run mart --config compose/energia-incroci/dataset.yml` del
2026-12-21 con support freschi: 4 tabelle, 1.792 righe, `validate_mart` OK.
- `mart_capacity_factor` 1.347 righe, 0 NULL; `cf_sospetto` 129 righe (2009 FV
  tutte le 20 regioni; anni iniziali con valori piccoli). 2017 FV/Eolico non più
  anomalo nei dati correnti.
- `mart_intensita_regionale` 400 righe (20 anni × 20 regioni), 0 NULL; media
  ponderata 2023 250,8 g/kWh (bilancio 257, confini diversi).
- `mart_flessibilita_nazionale` 25 anni (2000-2024), `accumulo_gw/gwh` NULL
  24 anni (solo 2024: 10,02 GW / 66,15 GWh); 2024 VRE 49,96 GW / 57,49 TWh,
  quota idro serbatoio 26,8%.
- `mart_flessibilita_regione` 20 regioni (2024): Lombardia 1.881,0 MW accumulo
  su 4.959,3 MW VRE; `idro_bacino_twh`/`quota_idro_serbatoio_pct` NULL per 2
  regioni. Aggiunti `not_null` sui campi non nullable e `required_columns`
  complete; test formula/flag di `mart_capacity_factor` in `tests/test_mart_semantica.py`.
