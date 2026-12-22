# terna-storage-accumuli — Note

## Fonte

Terna Download Center, dataset `Storage` (XLSX, foglio `Export`).

- Impianti di accumulo: potenza (MW), capacità (MWh), numero installazioni
- Snapshot annuale (mese 12) — **pubblicato solo dal 2024**
- `years: [2024]`

## ⚠️ Il file 2025 escluso (semantica diversa)

Il file `2025-12` **non è uno stock cumulato**: 82,97 MW / 155,73 MWh /
11.263 installazioni contro i 10.018,1 MW / 66.154,3 MWh / 740.055 del 2024.
Sembra un **incremento/parziale** (copre 22 combinazioni regione×fonte vs 49),
non lo stato a fine anno. Mescolarlo al 2024 darebbe una serie sbagliata:
escluso dagli `years`, da rivalutare quando Terna consolida.

## Numeri 2024 (nazionale)

| Voce | Valore |
|---|---:|
| Potenza | 10.018,1 MW |
| Capacità | 66.154,3 MWh |
| Installazioni | 740.055 |
| Taglia media | ~13,5 kW |

Le 740mila installazioni con 10 GW indicano una netta prevalenza di
**accumuli residenziali/piccoli**; la capacità media (6,6 h) è da leggere con
cautela perché mescola tecnologie diverse.

Configurazioni 2024 (MW / MWh): Altro 4.351,3/53.000, Produzione monodirezionali
3.425,3/6.613,9, Post-produzione 1.244,5/4.156,0, Produzione bidirezionale
997,0/2.384,4. Nel file corrente non c'è la voce `Da verificare` (4 configurazioni).

## Normalizzazioni

- Regioni Terna **senza trattino** (`Emilia Romagna`, `Friuli Venezia Giulia`,
  `Trentino Alto Adige`, `Valle d'aosta`) → nomi canonici con trattino, come
  gli altri dataset del repo

## Attenzione: 2025 parziale

Il 2025 è **escluso** dagli `years` (vedi sopra): il file non è cumulato.

## Mart

- `mart_storage_regione_fonte`: anno × regione × fonte (MW, MWh, installazioni)
- `mart_storage_configurazione`: anno × tipo configurazione (nazionale)

## Chiave clean

- 1.696 righe clean (2024), nessun NULL in alcuna colonna.
- Chiave naturale: `[anno, mese, zona_mercato, regione, provincia, classe_potenza, tipo_configurazione, fonte, livello_tensione]`, verificata unica (0 duplicati).


## Allineamento standard mart (2026-12-21)

Clean → mart da raw locale del 2026-12-21: clean 1.696 righe, 0 NULL, regioni
canoniche (4 varianti Terna normalizzate); totali 10.018,1 MW / 66.154,3 MWh /
740.055 installazioni. `mart_storage_regione_fonte` 49 righe (anno × regione ×
fonte), `mart_storage_configurazione` 4 righe (anno × tipo configurazione);
somme dei due mart = totali clean. Aggiunti `not_null` sui due mart; test
`tests/test_mart_semantica.py` + `tests/test_clean_storage.py`.
