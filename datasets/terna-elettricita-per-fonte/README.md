# terna-elettricita-per-fonte

Dataset per il progetto energia-italia.

## Stato
- [ ] Run pipeline completa
- [ ] Dashboard Streamlit
- [ ] Analisi pubblica

## Qualità dati — anomalie note nella fonte

Verificate sui dati pubblicati (run Terna 2026-12-02). I valori sono fedeli alla fonte: non
vengono corretti in clean (no imputazione). Chi aggrega questa serie deve
considerare questi punti:

- **2017 Netta (dati correnti)**: Eolico 17.565,3 GWh su 93 province;
  Fotovoltaico 24.016,8 GWh su 107 province. La precedente anomalia 2017
  (Eolico 4.861 GWh / 43 province; Fotovoltaico 193 GWh) non è presente
  nei dati pubblicati.
- **2000–2007 valori FV/Eolico molto bassi**: era di bassa penetrazione
  (province censite in crescita: Eolico 16→41, Fotovoltaico 8→104; impatto
  trascurabile sui totali nazionali moderni).

Il compose `energia-incroci` marca questi punti con `cf_sospetto` nel mart
`mart_capacity_factor` (range fisici plausibili per fonte).
