# Note tecniche — gme_pun_storico

## Fonte

Portale Offerte — CSV prezzi storici mensili dell'energia e del gas:
`https://www.ilportaleofferte.it/portaleOfferte/resources/cms/documents/5d6f1085b4d5f20821af55764e647671.csv`
Lettura `delim: ";"`, `encoding: cp1252`, `header: true`, `decimal: ","`.

## Grano e copertura

- 1 riga = mese × anno (78 righe).
- `anno` 2020–2026, `anno_mese` da `202001` a `202606`; il config usa `years: [2026]` (file statico non parametrizzato).
- Chiave naturale: `[anno, mese]`. Verificata su 78 righe: 0 duplicati, 0 NULL.

## Qualità e caveat

- Unità: `pun_eur_kwh`, `pe_eur_kwh` in €/kWh; `psv_eur_smc`, `cmem_eur_smc`, `pfor_eur_smc`, `psbil_eur_smc` in €/Smc.
- **`pfor_eur_smc` nullable**: 45 NULL su 78 righe (3 nel 2022, 12/anno nel 2023–2025, 6 nel 2026). Resta `NULL`, non zero.
- Le righe con `AnnoMese` non valido/non numerico vengono escluse dal clean.
- Le altre colonne non hanno NULL.

## Mart

- `mart_pun_mensile` — `[anno, mese]`: PUN, PSV, PE, `yoy_pct` (confronto con 12 mesi prima via `LAG`) e `ma3` (media mobile 3 mesi). `min_rows: 50`.
- `mart_pun_annuale` — `[anno]`: medie, minimi e massimi PUN/PSV/PE e numero di mesi. `min_rows: 5`.
