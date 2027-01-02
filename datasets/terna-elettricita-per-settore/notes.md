# note - terna-electrical-energy-by-sector

## Shape

- **Fonte**: TERNA Download Center, dataset `ElectricalEnergy`
- **Formato**: XLSX, foglio `Export`
- **Colonne**: Anno, Regione, Provincia, Settore, Consumo (GWh)
- **Settori**: Domestico, Industria, Servizi, Agricoltura
- **Copertura**: 2000-2024, tutte le province italiane
- **Granularità**: annuale, per provincia e settore

## Note

- **Standardizzato nel clean**: il clean.sql aggrega con `SUM GROUP BY provincia, settore` — tutti gli anni hanno la stessa granularità (~428 righe/anno). Gli anni early arrivano raw disaggregati (fino a ~12k righe, verificato sul 2015), ma il clean normalizza.
- **pageSize=500000** nell'API per non troncare anni con molti dati. La riga di footer "Applied filters" viene filtrata dal `clean.sql` (cast_int su Anno).
- **Regressioni pageSize (fix 2026-10-16)**: la config era tornata a `http_file` con `pageSize=100` → export limitati a 100 righe (5-7 regioni, 25 province). Ripristinato `pageSize=500000`: 428 righe/anno, 20 regioni, 107 province (verificato sul 2024).
- **Espansione 2000-2024 (2026-10-16)**: la fonte ha dati dal 2000; estesi gli anni da 2015. Gli anni early hanno ~412-440 righe clean.
- Si incrocia perfettamente con ElectricityBySource (produzione) per calcolare autoconsumo province
- Incrociabile con ISPRA emissioni GHG per impronta carbonica per settore
- Incrociabile con ISTAT popolazione per consumo pro-capite per provincia

## Chiave clean

- 10.698 righe clean (2000–2024). Il clean aggrega con `SUM GROUP BY anno, regione, provincia, settore`.
- Chiave naturale: `[anno, regione, provincia, settore]`, verificata unica (0 duplicati, 0 NULL).

## Allineamento standard mart (2026-12-21)

Clean → mart da raw locale 2026-12-21 (25 anni): clean 10.698 righe, 20 regioni
canoniche, 4 settori, 111 province distinte nel periodo (107 nel 2024; alcune
province storiche/soppresse). **Fix clean etichette**: `Valle d'Aosta` 2000-2020
e `Valle D'Aosta` 2021-2024 ora unificate in `Valle d'Aosta`; `ForlÃ¬-Cesena`
(mojibake degli anni vecchi) → `Forlì-Cesena`. Senza fix la regione si divideva in
2 varianti e le province erano 112.

- `mart_consumi_settore_provincia` — 2.000 righe (80/anno = 20 regioni × 4
  settori), chiave `[anno, regione, settore]`, `consumo_gwh` (somma province).
  **Nota naming**: il nome storico contiene `provincia` ma il grano è regionale;
  il dettaglio provinciale resta nel clean. Totale 2000-2024: 7.371.496,8 GWh,
  uguale al clean per tutti gli anni. Resta invariato (regionale): per le mappe
  provinciali usare `mart_consumi_province_settore`.
- `mart_consumi_province_settore` — **nuovo** (mappa provinciale): 10.698
  righe, stesso grano del clean `[anno, regione, provincia, settore]`,
  `consumo_gwh`; 111 province distinte nel periodo. Province alla granularità
  della fonte: `Bolzano/Bozen` (con slash) e `Trento` sono separate. Regole:
  `not_null` su tutte le colonne del mart; `primary_key [anno, regione,
  provincia, settore]`; `min_rows` 400 (minimo 412 righe/anno).
- Regole: `not_null` su tutte le colonne del mart; `required_columns` invariate.
  Test: `tests/test_clean_settore.py`, `tests/test_mart_semantica.py`.
- **Mappe DE**: i mart provinciali hanno solo il nome provincia; prima
  dell'uso servono codici territoriali ufficiali e verifica compatibilità con i
  confini ISTAT 2025 (PR successiva).
