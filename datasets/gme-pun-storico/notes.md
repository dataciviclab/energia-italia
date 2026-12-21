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

## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21: raw 1 CSV, clean 78 righe
(2020-2026), 0 null su PUN/PSV/PE/CMEM/Psbil, `pfor_eur_smc` NULL 45 (come sopra).
**2026 è parziale**: solo gennaio-giugno (6 mesi), quindi le medie/min/max
annuali 2026 in `mart_pun_annuale` non sono comparabili con gli anni completi
(`mesi` = 6 lo dichiara).

- `mart_pun_mensile` — 78 righe, `yoy_pct` NULL per i primi 12 mesi (2020),
  `ma3` media mobile 3 mesi (finestra a cavallo d'anno inclusa); `ma3` e
  PUN/PSV/PE non nulli.
- `mart_pun_annuale` — 7 righe (2020-2026), `mesi` 12 tranne 2026 (6).
- Regole: `required_columns` estese (`pe_eur_kwh`, estremi PSV, `mesi`),
  `not_null` su chiave e misure (non su `yoy_pct`, legittimamente NULL);
  test `tests/test_mart_semantica.py`.
