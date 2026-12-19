# terna-capacita-rinnovabile — Note

## Espansione serie storica 2026-06-06

Da 2 anni (2023-2024) a 10 anni (2015-2024).

L'API Terna supporta tutti gli anni con `filterYear={year}`. `pageSize` aumentato da 1160 a 5000 per sicurezza.

Run verificati: 2015, 2024 raw+clean+mart OK.

## Espansione 2000-2024 (2026-10-16)

La fonte ha dati dal **2000** (verificato: 1999 vuoto). Estesi gli anni da 2015 a 2000.
I primi anni hanno un parco più piccolo (~830 righe vs ~1100 recenti): `min_rows`
abbassato da 1000 a 800 come floor anti-troncatura.

## Qualità dati — anomalie note nella fonte

- **2009 Fotovoltaico Netta**: somma 88 MW su 107 righe (reale fine-2009 ~1.160 MW;
  2008=432, 2010=3.470 coerenti). Valori rotti nel file Terna, non nel pipeline.
  Valori fedeli alla fonte in clean; il compose `energia-incroci` li marca con
  `cf_sospetto`.

## Chiave e occorrenza

- 25.087 righe clean (2000–2024). La fonte ripete 435 combinazioni `[anno, tipo_capacita, regione, provincia, fonti]` (327 doppie, 108 triple; 136 con `potenza_mw` identica, 299 con due valori distinti).
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, non un ranking. PK `[anno, tipo_capacita, regione, provincia, fonti, occorrenza]`, righe preservate.
- `potenza_mw` è `NULL` per combinazioni senza capacità dichiarata (non zero implicito).
