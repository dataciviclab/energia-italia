# terna-hydro-power — Note

## Fonte

Terna Download Center, dataset `HydroPower` (XLSX, foglio `Export`).

- Produzione idroelettrica per provincia e **tipo di impianto**
- Serie **2000-2024** (2025 non ancora pubblicato, escluso dagli `years`)
- Footer "Applied filters" filtrato in clean

## Granularità e normalizzazioni

- Righe: provincia × tipo produzione (Lorda/Netta) × tipo impianto
- `Impianto idrico` arriva come `Bacino` / `Fluente` /
  `Serbatoio (compresi eventuali pompaggi)` → normalizzato a `Serbatoio`
- Regioni già con trattino (coerenti con gli altri dataset)

## Mart

`mart_idro_tipo_impianto`: anno × regione × tipo_produzione × tipo_impianto,
produzione GWh (somma province).

## Cross-check 2024 (da tenere presente)

| Voce | GWh |
|---|---:|
| HydroPower Lorda | 54.757 |
| HydroPower Netta | 53.976 |
| per-fonte Idrico (Lorda = Netta) | 54.757 |

Il dataset `per-fonte` riporta lo **stesso valore** per Lorda e Netta
sull'idrico; `HydroPower` distingue davvero (Netta ~0,8 TWh in meno). Questo
dataset aggiunge quindi la distinzione Lorda/Netta che per-fonte non ha.

## Perché vale la pena

Il **tipo di impianto** (bacino/fluente/serbatoio) è la dimensione di
flessibilità: serbatoio e bacino sono accumuli naturali, il fluente no.
Alimenta l'analisi di flessibilità insieme al dataset storage.

## Chiave e occorrenza

- 9.830 righe clean (2000–2024). La fonte ripete 88 combinazioni `[anno, tipo_produzione, regione, provincia, tipo_impianto]` (72 doppie, 16 triple) con valori di `produzione_gwh` distinti.
- `occorrenza` = `ROW_NUMBER()` su quelle dimensioni: identificativo tecnico di riga, non un ranking. PK `[anno, tipo_produzione, regione, provincia, tipo_impianto, occorrenza]`, tutte le righe preservate.

## Allineamento standard mart (2026-12-21)

Clean → mart da raw locale 2026-12-21 (25 anni): clean 9.830 righe, 20 regioni,
104 province, 2 tipi produzione, 3 tipi impianto; nessun NULL; 88 gruppi
duplicati (72 doppi, 16 tripli; 104 righe con `occorrenza>1`) preservati e
sommati nei mart. `mart_idro_tipo_impianto`: 2.860 righe, produzione totale
2.354.906,5 GWh = clean. Cross-check 2024 confermato: Lorda 54.757,0 GWh,
Netta 53.975,5 GWh (per-fonte Idrico Lorda/Netta 54.757). Aggiunti `not_null`
sul mart; test `tests/test_mart_semantica.py`.
