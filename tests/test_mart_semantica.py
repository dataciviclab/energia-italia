"""Test semantici dei nuovi mart Terna (capacità e produzione per fonte)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CAPACITA = REPO_ROOT / "datasets" / "terna-capacita-rinnovabile" / "sql"
FONTE = REPO_ROOT / "datasets" / "terna-elettricita-per-fonte" / "sql"


def run_mart(sql_path: Path, columns: list[str], values: str) -> list[dict[str, Any]]:
    con = duckdb.connect()
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel = con.execute(sql_path.read_text(encoding="utf-8"))
        names = [desc[0] for desc in rel.description]
        return [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()


CAP_COLUMNS = ["anno", "tipo_capacita", "regione", "provincia", "fonti", "potenza_mw", "occorrenza"]
CAP_VALUES = (
    # 2024 Netta: FV con due occorrenze (una NULL), Idrico; Lorda ignorata
    "(2024,'Netta','Lombardia','Milano','Fotovoltaico',100,1),"
    "(2024,'Netta','Lombardia','Milano','Fotovoltaico',NULL,2),"
    "(2024,'Netta','Lombardia','Milano','Idrico',300,1),"
    "(2024,'Netta','Puglia','Bari','Fotovoltaico',500,1),"
    "(2024,'Lorda','Lombardia','Milano','Fotovoltaico',999,1),"
    "(2023,'Netta','Lombardia','Milano','Fotovoltaico',50,1),"
    # 2009: Fotovoltaico Netta anomalo (88 MW) + Idrico normale
    "(2009,'Netta','Lombardia','Milano','Fotovoltaico',88,1),"
    "(2009,'Netta','Lombardia','Milano','Idrico',120,1)"
)


@pytest.mark.contract
def test_capacity_serie_italia_somma_nette_e_ignora_lorda() -> None:
    rows = run_mart(CAPACITA / "mart_serie_italia.sql", CAP_COLUMNS, CAP_VALUES)
    by_anno = {row["anno"]: row for row in rows}
    assert by_anno[2024]["potenza_totale_mw"] == pytest.approx(900.0)
    assert by_anno[2024]["n_fonti"] == 2
    assert by_anno[2024]["anomalia_fonte"] is False
    assert by_anno[2024]["anomalia_fonte_motivo"] is None
    assert by_anno[2023]["potenza_totale_mw"] == pytest.approx(50.0)
    assert by_anno[2009]["potenza_totale_mw"] == pytest.approx(208.0)
    assert by_anno[2009]["anomalia_fonte"] is True
    assert "FV 2009" in by_anno[2009]["anomalia_fonte_motivo"]
    assert "2008" in by_anno[2009]["anomalia_fonte_motivo"]
    assert "2010" in by_anno[2009]["anomalia_fonte_motivo"]


@pytest.mark.contract
def test_capacity_composizione_fonte_quote_e_ranking() -> None:
    rows = run_mart(CAPACITA / "mart_composizione_fonte.sql", CAP_COLUMNS, CAP_VALUES)
    row_2024 = {row["fonti"]: row for row in rows if row["anno"] == 2024}
    assert row_2024["Fotovoltaico"]["potenza_totale_mw"] == pytest.approx(600.0)
    assert row_2024["Fotovoltaico"]["quota_nazionale_pct"] == pytest.approx(66.67)
    assert row_2024["Fotovoltaico"]["ranking_fonte"] == 1
    assert row_2024["Fotovoltaico"]["anomalia_fonte"] is False
    assert row_2024["Idrico"]["quota_nazionale_pct"] == pytest.approx(33.33)
    assert row_2024["Idrico"]["ranking_fonte"] == 2
    assert sum(row["quota_nazionale_pct"] for row in rows if row["anno"] == 2024) == pytest.approx(100.0)
    row_2009 = {row["fonti"]: row for row in rows if row["anno"] == 2009}
    assert row_2009["Fotovoltaico"]["anomalia_fonte"] is True
    assert "FV 2009" in row_2009["Fotovoltaico"]["anomalia_fonte_motivo"]
    assert "2008" in row_2009["Fotovoltaico"]["anomalia_fonte_motivo"]
    assert row_2009["Idrico"]["anomalia_fonte"] is False
    assert row_2009["Idrico"]["anomalia_fonte_motivo"] is None


@pytest.mark.contract
def test_capacity_ranking_regione_quote_e_rank() -> None:
    rows = run_mart(CAPACITA / "mart_ranking_regione.sql", CAP_COLUMNS, CAP_VALUES)
    by_reg = {row["regione"]: row for row in rows if row["anno"] == 2024}
    assert by_reg["Puglia"]["potenza_totale_mw"] == pytest.approx(500.0)
    assert by_reg["Puglia"]["ranking_capacity"] == 1
    assert by_reg["Puglia"]["anomalia_fonte"] is False
    assert by_reg["Lombardia"]["potenza_totale_mw"] == pytest.approx(400.0)
    assert by_reg["Lombardia"]["ranking_capacity"] == 2
    assert by_reg["Puglia"]["quota_nazionale_pct"] == pytest.approx(55.56)
    assert by_reg["Lombardia"]["quota_nazionale_pct"] == pytest.approx(44.44)
    by_2009 = {row["regione"]: row for row in rows if row["anno"] == 2009}
    assert all(row["anomalia_fonte"] is True for row in by_2009.values())
    assert all("FV 2009" in row["anomalia_fonte_motivo"] for row in by_2009.values())


@pytest.mark.contract
def test_capacity_mart_regioni_fonti_nette_quote_regionali_e_flag() -> None:
    rows = run_mart(CAPACITA / "mart.sql", CAP_COLUMNS, CAP_VALUES)
    by_key = {(row["anno"], row["regione"], row["fonti"]): row for row in rows}
    row_2024 = by_key[(2024, "Lombardia", "Fotovoltaico")]
    assert row_2024["quota_fonte_pct"] == pytest.approx(25.0)
    assert row_2024["quota_regionale_pct"] == pytest.approx(25.0)
    assert row_2024["anomalia_fonte"] is False
    row_2009 = by_key[(2009, "Lombardia", "Fotovoltaico")]
    assert row_2009["quota_regionale_pct"] == pytest.approx(88 / 208 * 100, abs=0.01)
    assert row_2009["anomalia_fonte"] is True
    assert "FV 2009" in row_2009["anomalia_fonte_motivo"]
    assert "2010" in row_2009["anomalia_fonte_motivo"]
    row_2009_idrico = by_key[(2009, "Lombardia", "Idrico")]
    assert row_2009_idrico["anomalia_fonte"] is False
    assert row_2009_idrico["anomalia_fonte_motivo"] is None


@pytest.mark.contract
def test_capacity_province_fonti_nette_separa_trento_e_bolzano() -> None:
    rows = run_mart(
        CAPACITA / "mart_province_fonti_nette.sql",
        CAP_COLUMNS,
        "(2024,'Netta','Trentino-Alto Adige','Bolzano/Bozen','Fotovoltaico',100,1),"
        "(2024,'Netta','Trentino-Alto Adige','Bolzano/Bozen','Idrico',300,1),"
        "(2024,'Netta','Trentino-Alto Adige','Trento','Fotovoltaico',500,1),"
        "(2024,'Netta','Lombardia','Milano','Idrico',600,1),"
        "(2024,'Netta','Lombardia','Milano','Eolico',300,1),"
        "(2024,'Netta','Lombardia','Milano','Fotovoltaico',200,1),"
        "(2024,'Lorda','Trentino-Alto Adige','Trento','Fotovoltaico',999,1)",
    )
    by_key = {(row["provincia"], row["fonti"]): row for row in rows}
    assert set(by_key) == {
        ("Bolzano/Bozen", "Fotovoltaico"),
        ("Bolzano/Bozen", "Idrico"),
        ("Trento", "Fotovoltaico"),
        ("Milano", "Idrico"),
        ("Milano", "Eolico"),
        ("Milano", "Fotovoltaico"),
    }
    assert "quota_fonte_pct" not in by_key[("Bolzano/Bozen", "Fotovoltaico")]
    assert by_key[("Bolzano/Bozen", "Fotovoltaico")]["potenza_totale_mw"] == pytest.approx(100.0)
    assert by_key[("Bolzano/Bozen", "Fotovoltaico")]["quota_provincia_pct"] == pytest.approx(25.0)
    assert by_key[("Bolzano/Bozen", "Idrico")]["quota_provincia_pct"] == pytest.approx(75.0)
    assert by_key[("Trento", "Fotovoltaico")]["quota_provincia_pct"] == pytest.approx(100.0)
    ranking = {row["provincia"]: row["ranking_capacity"] for row in rows}
    assert ranking == {"Milano": 1, "Trento": 2, "Bolzano/Bozen": 3}


FONTE_COLUMNS = ["anno", "tipo_produzione", "regione", "provincia", "fonte", "produzione_gwh", "occorrenza"]
FONTE_VALUES = (
    "(2024,'Netta','Liguria','Genova','Termoelettrico',200,1),"
    "(2024,'Netta','Liguria','Genova','Fotovoltaico',100,1),"
    "(2024,'Netta','Liguria','Genova','Fotovoltaico',20,2),"
    "(2024,'Netta','Lombardia','Milano','Idrico',80,1),"
    "(2024,'Netta','Lombardia','Milano','Accumulo Stand Alone',10,1),"
    "(2024,'Lorda','Liguria','Genova','Termoelettrico',999,1),"
    "(2023,'Netta','Liguria','Genova','Termoelettrico',50,1)"
)


@pytest.mark.contract
def test_elettricita_serie_italia_totali_e_rinnovabili() -> None:
    rows = run_mart(FONTE / "mart_serie_italia.sql", FONTE_COLUMNS, FONTE_VALUES)
    by_anno = {row["anno"]: row for row in rows}
    row = by_anno[2024]
    assert row["produzione_totale_gwh_netta"] == pytest.approx(410.0)
    assert row["rinnovabili_gwh"] == pytest.approx(200.0)  # FV 120 + Idrico 80
    assert row["quota_rinnovabili_pct"] == pytest.approx(48.78)
    assert row["termoelettrico_gwh"] == pytest.approx(200.0)
    assert row["quota_termoelettrico_pct"] == pytest.approx(48.78)
    assert row["altro_gwh"] == pytest.approx(10.0)  # Accumulo Stand Alone
    assert row["quota_altro_pct"] == pytest.approx(2.44)
    assert row["n_regioni"] == 2


@pytest.mark.contract
def test_elettricita_composizione_fonte_quote_e_ranking() -> None:
    rows = run_mart(FONTE / "mart_composizione_fonte.sql", FONTE_COLUMNS, FONTE_VALUES)
    row_2024 = {row["fonte"]: row for row in rows if row["anno"] == 2024}
    assert row_2024["Termoelettrico"]["produzione_gwh_netta"] == pytest.approx(200.0)
    assert row_2024["Fotovoltaico"]["produzione_gwh_netta"] == pytest.approx(120.0)
    assert row_2024["Fotovoltaico"]["quota_nazionale_pct"] == pytest.approx(29.27)
    assert row_2024["Termoelettrico"]["ranking_fonte"] == 1
    assert row_2024["Fotovoltaico"]["ranking_fonte"] == 2
    assert sum(row["quota_nazionale_pct"] for row in rows if row["anno"] == 2024) == pytest.approx(100.0)


@pytest.mark.contract
def test_elettricita_serie_regione_fonte_quote_regionali() -> None:
    rows = run_mart(FONTE / "mart_serie_regione_fonte.sql", FONTE_COLUMNS, FONTE_VALUES)
    liguria = {row["fonte"]: row for row in rows if row["anno"] == 2024 and row["regione"] == "Liguria"}
    assert liguria["Fotovoltaico"]["produzione_gwh_netta"] == pytest.approx(120.0)
    assert liguria["Termoelettrico"]["produzione_gwh_netta"] == pytest.approx(200.0)
    assert liguria["Fotovoltaico"]["quota_regionale_pct"] == pytest.approx(37.5)
    assert sum(row["quota_regionale_pct"] for row in rows if row["anno"] == 2024 and row["regione"] == "Liguria") == pytest.approx(100.0)


@pytest.mark.contract
def test_elettricita_mix_province_separa_trento_e_bolzano() -> None:
    rows = run_mart(
        FONTE / "mart_mix_province.sql",
        FONTE_COLUMNS,
        "(2024,'Netta','Trentino-Alto Adige','Bolzano/Bozen','Idrico',40,1),"
        "(2024,'Netta','Trentino-Alto Adige','Bolzano/Bozen','Termoelettrico',60,1),"
        "(2024,'Netta','Trentino-Alto Adige','Trento','Idrico',100,1),"
        "(2024,'Netta','Trentino-Alto Adige','Trento','Termoelettrico',100,1),"
        "(2024,'Lorda','Trentino-Alto Adige','Trento','Idrico',999,1)",
    )
    by_prov = {row["provincia"]: row for row in rows}
    assert set(by_prov) == {"Bolzano/Bozen", "Trento"}
    assert by_prov["Bolzano/Bozen"]["totale_provincia_gwh_netta"] == pytest.approx(100.0)
    assert by_prov["Bolzano/Bozen"]["rinnovabili_gwh"] == pytest.approx(40.0)
    assert by_prov["Bolzano/Bozen"]["quota_rinnovabili_pct"] == pytest.approx(40.0)
    assert by_prov["Trento"]["totale_provincia_gwh_netta"] == pytest.approx(200.0)
    assert by_prov["Trento"]["rinnovabili_gwh"] == pytest.approx(100.0)
    assert by_prov["Trento"]["quota_rinnovabili_pct"] == pytest.approx(50.0)


@pytest.mark.contract
def test_elettricita_mix_province_totale_zero_classificazione_null() -> None:
    rows = run_mart(
        FONTE / "mart_mix_province.sql",
        FONTE_COLUMNS,
        "(2024,'Netta','Liguria','Genova','Fotovoltaico',0,1),"
        "(2024,'Netta','Liguria','Genova','Termoelettrico',0,1),"
        "(2024,'Netta','Lombardia','Milano','Idrico',100,1)",
    )
    by_prov = {row["provincia"]: row for row in rows}
    assert by_prov["Genova"]["totale_provincia_gwh_netta"] == pytest.approx(0.0)
    assert by_prov["Genova"]["quota_rinnovabili_pct"] is None
    assert by_prov["Genova"]["classificazione"] is None
    assert by_prov["Milano"]["classificazione"] == "leader"


SETTORE = REPO_ROOT / "datasets" / "terna-elettricita-per-settore" / "sql"
SETTORE_COLUMNS = ["anno", "regione", "provincia", "settore", "consumo_gwh"]


@pytest.mark.contract
def test_settore_consumi_province_settore_separa_trento_e_bolzano() -> None:
    rows = run_mart(
        SETTORE / "mart_consumi_province_settore.sql",
        SETTORE_COLUMNS,
        "(2024,'Trentino-Alto Adige','Bolzano/Bozen','Domestico',12.5),"
        "(2024,'Trentino-Alto Adige','Bolzano/Bozen','Industria',20.0),"
        "(2024,'Trentino-Alto Adige','Trento','Domestico',30.0),"
        "(2024,'Trentino-Alto Adige',NULL,'Domestico',999.0),"
        "(2023,'Trentino-Alto Adige','Trento','Industria',5.0)",
    )
    by_key = {(row["anno"], row["provincia"], row["settore"]): row for row in rows}
    assert set(by_key) == {
        (2024, "Bolzano/Bozen", "Domestico"),
        (2024, "Bolzano/Bozen", "Industria"),
        (2024, "Trento", "Domestico"),
        (2023, "Trento", "Industria"),
    }
    assert by_key[(2024, "Bolzano/Bozen", "Domestico")]["consumo_gwh"] == pytest.approx(12.5)
    assert by_key[(2024, "Bolzano/Bozen", "Industria")]["consumo_gwh"] == pytest.approx(20.0)
    assert by_key[(2024, "Trento", "Domestico")]["consumo_gwh"] == pytest.approx(30.0)


IRENA_COSTI = REPO_ROOT / "datasets" / "irena-costi-tecnologia" / "sql"
IRENA_LCOE = REPO_ROOT / "datasets" / "irena-lcoe" / "sql"
STORAGE = REPO_ROOT / "datasets" / "terna-storage-accumuli" / "sql"


@pytest.mark.contract
def test_irena_costi_tecnologia_derivati() -> None:
    rows = run_mart(
        IRENA_COSTI / "mart_costi_tecnologia.sql",
        columns=[
            "tecnologia", "capex_2010_usd_kw", "capex_2024_usd_kw", "capex_var_pct",
            "cf_2010_pct", "cf_2023_pct", "cf_var_pct",
            "lcoe_2010_usd_kwh", "lcoe_2024_usd_kwh", "lcoe_var_pct",
        ],
        values=(
            "('Solar PV',5000.0,700.0,-86.0,15.0,17.0,13.3,0.4,0.04,-90.0),"
            "('Hydro',1500.0,2200.0,46.7,44.0,48.0,9.1,0.04,0.06,50.0)"
        ),
    )
    assert len(rows) == 2
    solar = next(row for row in rows if row["tecnologia"] == "Solar PV")
    assert solar["capex_per_mw_2024_usd"] == pytest.approx(700_000.0)
    assert solar["mwh_per_mw_anno"] == pytest.approx(1489.0)
    # ordinamento per lcoe_2024 crescente
    assert rows[0]["tecnologia"] == "Solar PV"


@pytest.mark.contract
def test_irena_lcoe_variazione_e_rank_per_anno() -> None:
    rows = run_mart(
        IRENA_LCOE / "mart_lcoe_tecnologia.sql",
        columns=["tecnologia", "anno", "lcoe_usd_kwh"],
        values=(
            "('Solar PV',2010,0.40),('Solar PV',2020,0.05),"
            "('Hydro',2010,0.04),('Hydro',2020,0.04)"
        ),
    )
    by_key = {(row["tecnologia"], row["anno"]): row for row in rows}
    assert by_key[("Solar PV", 2020)]["variazione_vs_2010_pct"] == pytest.approx(-87.5)
    assert by_key[("Solar PV", 2020)]["rank_costo"] == 2
    assert by_key[("Hydro", 2020)]["rank_costo"] == 1
    assert by_key[("Hydro", 2010)]["variazione_vs_2010_pct"] == pytest.approx(0.0)


@pytest.mark.contract
def test_storage_mart_aggregazioni() -> None:
    rows = run_mart(
        STORAGE / "mart_storage_configurazione.sql",
        columns=["anno", "tipo_configurazione", "potenza_mw", "capacita_mwh", "n_installazioni"],
        values=(
            "(2024,'Altro',10.5,20.0,2),(2024,'Altro',1.5,4.0,1),"
            "(2024,'Post-produzione',5.0,10.0,3)"
        ),
    )
    by_conf = {row["tipo_configurazione"]: row for row in rows}
    assert by_conf["Altro"]["potenza_mw"] == pytest.approx(12.0)
    assert by_conf["Altro"]["capacita_mwh"] == pytest.approx(24.0)
    assert by_conf["Altro"]["n_installazioni"] == 3
    assert by_conf["Post-produzione"]["potenza_mw"] == pytest.approx(5.0)

    reg_rows = run_mart(
        STORAGE / "mart_storage_regione_fonte.sql",
        columns=["anno", "regione", "fonte", "potenza_mw", "capacita_mwh", "n_installazioni"],
        values=(
            "(2024,'Lombardia','Solare',2.0,4.0,5),"
            "(2024,'Lombardia','Solare',3.0,6.0,7),"
            "(2024,'Piemonte','Idroelettrico pompaggio puro',100.0,200.0,1)"
        ),
    )
    by_key = {(row["regione"], row["fonte"]): row for row in reg_rows}
    assert by_key[("Lombardia", "Solare")]["potenza_mw"] == pytest.approx(5.0)
    assert by_key[("Lombardia", "Solare")]["n_installazioni"] == 12
    assert by_key[("Piemonte", "Idroelettrico pompaggio puro")]["capacita_mwh"] == pytest.approx(200.0)


HYDRO = REPO_ROOT / "datasets" / "terna-hydro-power" / "sql"
GME = REPO_ROOT / "datasets" / "gme-pun-storico" / "sql"


@pytest.mark.contract
def test_hydro_mart_somma_occorrenze_duplicate() -> None:
    rows = run_mart(
        HYDRO / "mart_idro_tipo_impianto.sql",
        columns=["anno", "regione", "tipo_produzione", "tipo_impianto", "produzione_gwh"],
        values=(
            "(2024,'Lombardia','Netta','Bacino',10.5),"
            "(2024,'Lombardia','Netta','Bacino',1.5),"
            "(2024,'Lombardia','Lorda','Bacino',20.0)"
        ),
    )
    by_key = {(row["tipo_produzione"], row["tipo_impianto"]): row for row in rows}
    assert by_key[("Netta", "Bacino")]["produzione_gwh"] == pytest.approx(12.0)
    assert by_key[("Lorda", "Bacino")]["produzione_gwh"] == pytest.approx(20.0)


@pytest.mark.contract
def test_gme_pun_mensile_yoy_e_ma3() -> None:
    values = ",".join(
        [f"(2020,{m},{m}.0,{m}.0,{m}.0)" for m in range(1, 13)]
        + ["(2021,1,13.0,13.0,13.0)"]
    )
    rows = run_mart(
        GME / "mart_pun_mensile.sql",
        columns=["anno", "mese", "pun_eur_kwh", "psv_eur_smc", "pe_eur_kwh"],
        values=values,
    )
    by_key = {(row["anno"], row["mese"]): row for row in rows}
    jan21 = by_key[(2021, 1)]
    assert jan21["yoy_pct"] == pytest.approx(1200.0)  # (13 - 1) / 1 * 100
    assert jan21["ma3"] == pytest.approx(12.0)  # avg(2020-11, 2020-12, 2021-01)
    assert by_key[(2020, 1)]["yoy_pct"] is None


@pytest.mark.contract
def test_gme_pun_annuale_media_e_mesi() -> None:
    rows = run_mart(
        GME / "mart_pun_annuale.sql",
        columns=["anno", "pun_eur_kwh", "psv_eur_smc", "pe_eur_kwh"],
        values="(2020,0.1,0.2,0.3),(2020,0.3,0.4,0.5)",
    )
    assert len(rows) == 1
    row = rows[0]
    assert row["mesi"] == 2
    assert float(row["pun_medio_kwh"]) == pytest.approx(0.2)
    assert float(row["pun_min_kwh"]) == pytest.approx(0.1)
    assert float(row["pun_max_kwh"]) == pytest.approx(0.3)


BILANCIO = REPO_ROOT / "datasets" / "terna-bilancio-elettrico" / "sql"
COPERTURA = REPO_ROOT / "datasets" / "terna-copertura-domanda" / "sql"


@pytest.mark.contract
def test_bilancio_confronto_ue_intensita_e_rank() -> None:
    cols = [
        "anno", "nazione", "produzione_neta_twh", "importazione_neta_twh",
        "richiesta_twh", "emissioni_co2_mt", "produzione_totale_gwh",
    ]
    rows = run_mart(
        BILANCIO / "mart_confronto_ue.sql",
        columns=cols,
        values=(
            "(2023,'Italy',250.0,50.0,300.0,60.0,240000.0),"
            "(2023,'Germany',450.0,10.0,460.0,150.0,450000.0),"
            "(2023,'France',500.0,-50.0,450.0,10.0,500000.0)"
        ),
    )
    by_n = {row["nazione"]: row for row in rows}
    assert float(by_n["Germany"]["intensita_carbone"]) == pytest.approx(333.33)
    assert float(by_n["Italy"]["intensita_carbone"]) == pytest.approx(250.0)
    assert by_n["Germany"]["rank_domanda"] == 1
    assert by_n["France"]["rank_domanda"] == 2
    assert by_n["Italy"]["rank_domanda"] == 3


@pytest.mark.contract
def test_bilancio_italia_copertura_import() -> None:
    cols = [
        "anno", "nazione", "produzione_neta_twh", "importazione_neta_twh",
        "richiesta_twh", "consumi_twh", "emissioni_co2_mt",
        "produzione_termo_gwh", "produzione_totale_gwh",
        "emissioni_co2_termo_gr_kwh", "emissioni_co2_totali_gr_kwh",
    ]
    rows = run_mart(
        BILANCIO / "mart_bilancio_italia.sql",
        columns=cols,
        values=(
            "(2023,'Italy',250.0,50.0,300.0,280.0,60.0,150000.0,240000.0,400.0,250.0),"
            "(2023,'France',500.0,-10.0,450.0,400.0,10.0,10000.0,500000.0,20.0,20.0)"
        ),
    )
    assert len(rows) == 1
    row = rows[0]
    assert float(row["copertura_import_pct"]) == pytest.approx(16.67)
    assert float(row["richiesta_twh"]) == pytest.approx(300.0)


@pytest.mark.contract
def test_copertura_nazionale_quota_con_pompaggi_negativi() -> None:
    rows = run_mart(
        COPERTURA / "mart_copertura_fonte_nazionale.sql",
        columns=["anno", "regione", "fonte", "copertura_gwh"],
        values=(
            "(2024,'Lombardia','Fotovoltaico',100.0),"
            "(2024,'Piemonte','Fotovoltaico',50.0),"
            "(2024,'Lombardia','Pompaggi',-30.0),"
            "(2024,'Piemonte','Pompaggi',-20.0)"
        ),
    )
    by_f = {row["fonte"]: row for row in rows}
    assert float(by_f["Fotovoltaico"]["copertura_gwh"]) == pytest.approx(150.0)
    assert float(by_f["Pompaggi"]["copertura_gwh"]) == pytest.approx(-50.0)
    assert float(by_f["Fotovoltaico"]["quota_pct"]) == pytest.approx(150.0)
    assert float(by_f["Pompaggi"]["quota_pct"]) == pytest.approx(-50.0)
    assert sum(float(row["quota_pct"]) for row in rows) == pytest.approx(100.0)


GEN = REPO_ROOT / "datasets" / "terna-generation-oraria" / "sql"
LOAD = REPO_ROOT / "datasets" / "terna-load-oraria" / "sql"


@pytest.mark.contract
def test_generation_mix_annuale_passo_variabile() -> None:
    rows = run_mart(
        GEN / "mart_mix_annuale.sql",
        columns=["anno", "fonte", "generazione_gw", "passo_ore"],
        values=(
            "(2024,'Wind',10.0,1.0),(2024,'Wind',20.0,1.0),"
            "(2025,'Wind',10.0,0.25),(2025,'Solar',30.0,0.25)"
        ),
    )
    by_key = {(row["anno"], row["fonte"]): row for row in rows}
    assert float(by_key[(2024, "Wind")]["gwh"]) == pytest.approx(30.0)
    assert float(by_key[(2025, "Wind")]["gwh"]) == pytest.approx(2.5)
    assert float(by_key[(2025, "Solar")]["gwh"]) == pytest.approx(7.5)
    assert sum(float(row["quota_pct"]) for row in rows if row["anno"] == 2025) == pytest.approx(100.0)


@pytest.mark.contract
def test_load_carico_annuale_energia_previsione_e_filtro_italy() -> None:
    rows = run_mart(
        LOAD / "mart_carico_annuale.sql",
        columns=["anno", "zona", "tipo_carico", "carico_mw", "previsione_mw", "passo_ore"],
        values=(
            "(2024,'Italy','total',120000.0,100000.0,0.25),"
            "(2024,'Italy','total',200000.0,220000.0,0.25),"
            "(2024,'North','total',500000.0,400000.0,0.25),"
            "(2024,'Italy','market',80000.0,70000.0,0.25)"
        ),
    )
    by_key = {(row["anno"], row["tipo_carico"]): row for row in rows}
    total = by_key[(2024, "total")]
    assert float(total["energia_twh"]) == pytest.approx(0.08)  # 320000 MW * 0.25h / 1e6
    assert float(total["media_gw"]) == pytest.approx(160.0)
    assert float(total["max_gw"]) == pytest.approx(200.0)
    assert float(total["min_gw"]) == pytest.approx(120.0)
    assert float(total["errore_previsione_medio_mw"]) == pytest.approx(20000.0)
    assert float(by_key[(2024, "market")]["energia_twh"]) == pytest.approx(0.02)


@pytest.mark.contract
def test_load_carico_zona_esclude_italy() -> None:
    rows = run_mart(
        LOAD / "mart_carico_zona.sql",
        columns=["anno", "zona", "tipo_carico", "carico_mw", "previsione_mw", "passo_ore"],
        values=(
            "(2024,'Italy','total',1000.0,900.0,0.25),"
            "(2024,'North','total',500.0,400.0,0.25),"
            "(2024,'Sicily','total',200.0,300.0,0.25)"
        ),
    )
    assert {row["zona"] for row in rows} == {"North", "Sicily"}
    assert all(row["zona"] != "Italy" for row in rows)


COMPOSE = REPO_ROOT / "compose" / "energia-incroci" / "sql"


@pytest.mark.contract
def test_compose_capacity_factor_formula_e_flag(tmp_path: Path) -> None:
    """Compose: CF = produzione/(potenza*8.76), flag fuori range, Lorda esclusa."""
    con = duckdb.connect()
    try:
        fonte = tmp_path / "fonte.parquet"
        cap = tmp_path / "capacita.parquet"
        con.execute(
            f"COPY (SELECT * FROM (VALUES "
            f"(2024,'Netta','Lombardia','Fotovoltaico',800.0),"
            f"(2024,'Netta','Lazio','Fotovoltaico',100.0),"
            f"(2024,'Lorda','Lombardia','Fotovoltaico',999.0)"
            f") AS t(anno,tipo_produzione,regione,fonte,produzione_gwh)) "
            f"TO '{fonte}' (FORMAT PARQUET)"
        )
        con.execute(
            f"COPY (SELECT * FROM (VALUES "
            f"(2024,'Netta','Lombardia','Fotovoltaico',500.0),"
            f"(2024,'Netta','Lazio','Fotovoltaico',10.0)"
            f") AS t(anno,tipo_capacita,regione,fonti,potenza_mw)) "
            f"TO '{cap}' (FORMAT PARQUET)"
        )
        sql = (COMPOSE / "mart_capacity_factor.sql").read_text(encoding="utf-8")
        sql = sql.replace("{support.fonte.clean}", str(fonte)).replace(
            "{support.capacita.clean}", str(cap)
        )
        rel = con.execute(sql)
        names = [d[0] for d in rel.description]
        rows = {row[names.index("regione")]: dict(zip(names, row)) for row in rel.fetchall()}
    finally:
        con.close()
    assert set(rows) == {"Lombardia", "Lazio"}
    assert float(rows["Lombardia"]["capacity_factor_pct"]) == pytest.approx(18.3)
    assert rows["Lombardia"]["cf_sospetto"] is False
    assert float(rows["Lazio"]["capacity_factor_pct"]) == pytest.approx(114.2)
    assert rows["Lazio"]["cf_sospetto"] is True
