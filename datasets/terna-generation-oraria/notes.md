# terna-generation-oraria — Note

## Fonte

Terna Download Center, dataset `ActualGeneration` (CSV).

- Generazione per fonte: Thermal, Hydro, Geothermal, Photovoltaic,
  Self-consumption, Wind
- **Valori in GW** (da confermare con Terna)
- Anni: **2019-2025** (2018 e prima vuoti; 2026 escluso perché parziale)

## ⚠️ Quirk del CSV (importante)

La virgola è **sia delimitatore sia separatore decimale**, quindi ogni riga ha
5 campi:

```
Date,Actual Generation,Primary Source
2024-12-31T23:00:00,15,210000,Thermal,
                      └15.210000 GW┘
```

Il clean legge tutto come **VARCHAR** e ricompone: `parte_intera || '.' || parte_decimale`.
Gli **zeri iniziali sono significativi** (es. `0.040000`, non `0.40000`):
leggere la parte decimale come numero la corromperebbe di 10×.

## Unità confermata (GW)

L'unità GW è confermata dal cross-check con il dataset annuale `per-fonte`:
l'energia oraria ricostruita coincide con l'annuale entro l'1-1,5% su tutti gli anni.

| Anno | Wind orario (TWh) | Wind annuale (TWh) |
|---|---:|---:|
| 2019 | 20,03 | 20,20 |
| 2020 | 18,61 | 18,76 |
| 2021 | 20,72 | 20,93 |
| 2022 | 20,30 | 20,49 |
| 2023 | 23,36 | 23,64 |
| 2024 | 22,00 | 22,32 |

Se l'unità fosse MW, il totale orario sarebbe 1000× minore: la coerenza
esclude l'ipotesi.

## Righe per anno (sanity)

| Anno | Righe clean | Ore | Note |
|---|---:|---:|---|
| 2019 | 52.548 | 8.758 | −2 h (DST) |
| 2020 | 52.704 | 8.784 | anno bisestile ✅ |
| 2021-2023 | 52.560 | 8.760 | ✅ |
| 2024 | 52.704 | 8.784 | bisestile ✅ |
| 2025 | 210.204 | 35.034 (15′) | −6 quarti d'ora (DST) |

Il mapping è a **5 campi fissi**: una riga con un numero diverso di campi
finirebbe con `fonte` null e verrebbe scartata dal filtro. Il guardrail è
`min_rows: 50000` sul clean (cattura crolli massivi) più questi conteggi attesi.

## Granularità variabile

- **2019-2024: oraria** (~52.500 righe/anno = 8.760 h × 6 fonti)
- **2025: ogni 15 minuti** (~210.000 righe/anno)

Il clean calcola `passo_ore` come **moda dell'intervallo** tra campioni per
anno×fonte (1.0 h oppure 0.25 h), così i mart calcolano l'energia
(`GW × passo_ore`) senza assumere la granularità.

## Mart

- `mart_mix_annuale`: energia annua per fonte + quota % (per anno)
- `mart_mix_mensile`: energia mensile per fonte (stagionalità)
- `mart_profilo_orario`: GW medi per ora del giorno e fonte

Tutti i mart espongono la colonna `anno` (anche quelli per-anno, dove è
costante): senza di essa, un mart per-anno letto via il glob del registry
unisce gli anni senza modo di distinguerli.

## Cross-check 2024 vs `per-fonte` (annuale)

| Fonte | Orario (TWh) | Annuale (TWh) | Note |
|---|---:|---:|---|
| Wind | 22,0 | 22,3 | ✅ coerente |
| Geothermal | 5,3 | 5,7 | ✅ coerente |
| Hydro | 51,6 | 54,8 | −6% (misura vs statistica) |
| Thermal | 123,7 | 152,1 | la differenza è l'**autoconsumo** |
| Photovoltaic | 27,6 | 36,0 | idem: il FV in autoconsumo è in `Self-consumption` (33 TWh) |

`ActualGeneration` misura il lato rete e **separa `Self-consumption`** (33 TWh
nel 2024); il dataset annuale `per-fonte` la include diversamente. Confrontare
i due richiede questa consapevolezza.

## Chiave e occorrenza

- 525.840 righe clean (2019–2025). La fonte ripete 36 timestamp per la stessa `fonte` (tutti doppi, 36 righe in più; 14 gruppi con valori identici, 22 con valori diversi), al cambio dell'ora legale.
- `occorrenza` = `ROW_NUMBER()` su `[data_ora, fonte]`: identificativo tecnico di riga, non un ranking. PK `[data_ora, fonte, occorrenza]`, righe preservate.


## Allineamento standard mart (2026-12-21)

Clean → mart da raw locale 2026-12-21 (7 anni): clean 525.840 righe, nessun
NULL; `mart_mix_annuale` 42 righe (6 fonti × 7 anni), `mart_mix_mensile` 504
(6 × 12 × 7), `mart_profilo_orario` 1.008 (6 × 24 × 7), nessun NULL.
Cross-check 2024 **parziale**: Wind 22,0 vs 22,3 TWh e Geothermal 5,3 vs 5,7
coerenti; Hydro 51,6 vs 54,8 e Thermal 123,7 vs 152,1 differiscono per
autoconsumo (ipotesi non verificata su fonte esterna); FV 27,6 vs 36,0 con
`Self-consumption` 33 TWh. `mart_mix_annuale` tratta `Self-consumption` come
fonte (12,5% nel 2024), quindi le sue quote non sono confrontabili con il
44,35% di `terna_elettricita_per_fonte`. Aggiunti `not_null` su tutti i 3 mart
(`required_columns` già complete); test `tests/test_mart_semantica.py`.
