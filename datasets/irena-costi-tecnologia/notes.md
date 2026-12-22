# irena-costi-tecnologia — Note

## Fonte

IRENA, *Renewable Power Generation Costs in 2024* (datafile, luglio 2025) — stesso
file di `irena-lcoe`, foglio **`Table S.1`** (indice 2).

- Capex (2024 USD/kW), capacity factor (%) e LCOE (2024 USD/kWh) per tecnologia
- Confronto **2010 vs 2024** (il CF riporta 2010 vs **2023**, come da fonte)
- 7 tecnologie: Bioenergy, CSP, Geothermal, Hydropower, Offshore wind,
  Onshore wind, Solar PV

## Metodologia IRENA (da tenere presente)

- **`cf_2023_pct` non è il CF del 2024**: la fonte affianca il CF 2023 al LCOE
  2024 (i dati di CF dell'ultimo anno disponibile sono 2023). Usarlo in
  dashboard/analisi come se fosse il 2024 è sbagliato.
- I nomi tecnologia sono **canonici e condivisi** con `irena-lcoe`
  (Hydropower, Solar PV, CSP): i due mart sono joinabili 1:1 su `tecnologia`.

## Quirks del foglio

- Header a r6, dati da r7 → `skip: 6` + `header: false`
- I numeri grandi usano lo **spazio come separatore delle migliaia** (`3 082`) →
  `replace(' ', '')` prima del cast
- Le variazioni percentuali sono **frazioni** (`0.05` = 5%) → `* 100` in clean
- Le colonne col0 e col11-13 sono vuote

## Mart

`mart_costi_tecnologia` (7 righe, PK tecnologia):
capex 2010/2024 + variazione, CF 2010/2023 + variazione, LCOE 2010/2024 +
variazione, `capex_per_mw_2024_usd`, `mwh_per_mw_anno` (CF × 8760).

## Caveat

- Valori **globali pesati**, non Italia-specifici
- Un file per release (aggiornamento annuale)
- `lcoe_var_pct` può differire di 1-2 punti dal report per arrotondamento

## Uso

Incrociato con `mart_lcoe_tecnologia` (serie annuale) e con
`mart_capacity_factor` del compose `energia-incroci` (CF reali italiani) per
leggere il divario tra benchmark globale e parco italiano.

## Chiave clean

- 7 righe (7 tecnologie), nessun NULL.
- Chiave naturale: `[tecnologia]`, verificata unica (0 duplicati).


## Allineamento standard mart (2026-12-21)

Run clean → mart da raw locale del 2026-12-21: clean 7 righe (7 tecnologie,
0 NULL), mart 7 righe. `mart_costi_tecnologia`: `capex_per_mw_2024_usd` =
capex 2024 × 1000; `mwh_per_mw_anno` = CF 2023% × 8760. Riconciliazione con
clean verificata; regole `not_null` su chiave/derivati e `required_columns`
complete. Test: `tests/test_mart_semantica.py`.
