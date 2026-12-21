# terna-bilancio-elettrico — Note

## Truncation pageSize (fix 2026-10-16)

L'API Download Center Terna pagina gli export xlsx con `pageSize` (default 100).
Con `pageSize=100` il dataset arrivava a **100 paesi** (alfabetico A→Kuwait, tagliato
a metà): mancavano tutti i paesi da L a Z e `mart_confronto_ue` usciva a 9/15 paesi UE.

- `pageSize=500` restituisce i **209 paesi** completi (verificato: fino a Zimbabwe).
- I dataset sorella con pageSize 500–5000 non avevano il problema — pattern già noto
  nel repo (vedi terna-capacita-rinnovabile: "pageSize aumentato da 1160 a 5000").
- **2024/2025 non ancora pubblicati** dalla fonte (file vuoti con filterMonth=12,
  verificato 2026-10-16 e ricontrollato 2026-11-11): anni fermi a [2022, 2023].

## Shape

- **Fonte**: TERNA Download Center, dataset `ElectricityBalance`
- **Formato**: XLSX, foglio `Export`, footer "Applied filters" da skippare in clean
- **Granularità**: annuale, per nazione (~209 paesi)
- **Nota**: è un dataset di confronto internazionale, non il bilancio italiano

## Chiave clean

- 418 righe clean (2022–2023, 209 nazioni per anno); 0 duplicati su `[anno, nazione]`, 0 NULL sulla chiave.
- Colonne misura nullable nella fonte: 74 righe senza produzione/richiesta/consumi, 51 senza emissioni e termoelettrico.


## Allineamento standard mart (2026-12-21)

Run completo `raw → clean → mart` del 2026-12-21: 418 righe clean (209 nazioni × 2
anni, 2022-2023), 0 duplicati chiave; misure nullable nella fonte (74 righe senza
produzione/richiesta/consumi, 51 senza emissioni/termoelettrico). `mart_bilancio_italia`
2 righe (una per anno, 11 colonne), `mart_confronto_ue` 15 righe/anno senza NULL
(15 paesi UE selezionati, `intensita_carbone` in g CO2/kWh, `rank_domanda` per
richiesta). Italia 2023: richiesta 305,62 TWh, import netto 49,05 TWh (16,05%),
intensità carbonio 253,94 g/kWh. `required_columns` estese e `not_null` su tutti
i campi dei mart. Test: `tests/test_mart_semantica.py`.
