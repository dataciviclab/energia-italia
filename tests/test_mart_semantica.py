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
        rel = con.execute(sql_path.read_text())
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
    "(2023,'Netta','Lombardia','Milano','Fotovoltaico',50,1)"
)


def test_capacity_serie_italia_somma_nette_e_ignora_lorda() -> None:
    rows = run_mart(CAPACITA / "mart_serie_italia.sql", CAP_COLUMNS, CAP_VALUES)
    by_anno = {row["anno"]: row for row in rows}
    assert by_anno[2024]["potenza_totale_mw"] == pytest.approx(900.0)
    assert by_anno[2024]["n_fonti"] == 2
    assert by_anno[2023]["potenza_totale_mw"] == pytest.approx(50.0)


def test_capacity_composizione_fonte_quote_e_ranking() -> None:
    rows = run_mart(CAPACITA / "mart_composizione_fonte.sql", CAP_COLUMNS, CAP_VALUES)
    row_2024 = {row["fonti"]: row for row in rows if row["anno"] == 2024}
    assert row_2024["Fotovoltaico"]["potenza_totale_mw"] == pytest.approx(600.0)
    assert row_2024["Fotovoltaico"]["quota_fonte_pct"] == pytest.approx(66.67)
    assert row_2024["Fotovoltaico"]["ranking_fonte"] == 1
    assert row_2024["Idrico"]["quota_fonte_pct"] == pytest.approx(33.33)
    assert row_2024["Idrico"]["ranking_fonte"] == 2
    assert sum(row["quota_fonte_pct"] for row in rows if row["anno"] == 2024) == pytest.approx(100.0)


def test_capacity_ranking_regione_quote_e_rank() -> None:
    rows = run_mart(CAPACITA / "mart_ranking_regione.sql", CAP_COLUMNS, CAP_VALUES)
    by_reg = {row["regione"]: row for row in rows if row["anno"] == 2024}
    assert by_reg["Puglia"]["potenza_totale_mw"] == pytest.approx(500.0)
    assert by_reg["Puglia"]["ranking_capacity"] == 1
    assert by_reg["Lombardia"]["potenza_totale_mw"] == pytest.approx(400.0)
    assert by_reg["Lombardia"]["ranking_capacity"] == 2
    assert by_reg["Puglia"]["quota_nazionale_pct"] == pytest.approx(55.56)
    assert by_reg["Lombardia"]["quota_nazionale_pct"] == pytest.approx(44.44)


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


def test_elettricita_serie_italia_totali_e_rinnovabili() -> None:
    rows = run_mart(FONTE / "mart_serie_italia.sql", FONTE_COLUMNS, FONTE_VALUES)
    by_anno = {row["anno"]: row for row in rows}
    row = by_anno[2024]
    assert row["produzione_totale_gwh_netta"] == pytest.approx(410.0)
    assert row["rinnovabili_gwh"] == pytest.approx(200.0)  # FV 120 + Idrico 80
    assert row["quota_rinnovabili_pct"] == pytest.approx(48.78)
    assert row["termoelettrico_gwh"] == pytest.approx(200.0)
    assert row["quota_termoelettrico_pct"] == pytest.approx(48.78)
    assert row["n_regioni"] == 2


def test_elettricita_composizione_fonte_quote_e_ranking() -> None:
    rows = run_mart(FONTE / "mart_composizione_fonte.sql", FONTE_COLUMNS, FONTE_VALUES)
    row_2024 = {row["fonte"]: row for row in rows if row["anno"] == 2024}
    assert row_2024["Termoelettrico"]["produzione_gwh_netta"] == pytest.approx(200.0)
    assert row_2024["Fotovoltaico"]["produzione_gwh_netta"] == pytest.approx(120.0)
    assert row_2024["Fotovoltaico"]["quota_nazionale_pct"] == pytest.approx(29.27)
    assert row_2024["Termoelettrico"]["ranking_fonte"] == 1
    assert row_2024["Fotovoltaico"]["ranking_fonte"] == 2
    assert sum(row["quota_nazionale_pct"] for row in rows if row["anno"] == 2024) == pytest.approx(100.0)


def test_elettricita_serie_regione_fonte_quote_regionali() -> None:
    rows = run_mart(FONTE / "mart_serie_regione_fonte.sql", FONTE_COLUMNS, FONTE_VALUES)
    liguria = {row["fonte"]: row for row in rows if row["anno"] == 2024 and row["regione"] == "Liguria"}
    assert liguria["Fotovoltaico"]["produzione_gwh_netta"] == pytest.approx(120.0)
    assert liguria["Termoelettrico"]["produzione_gwh_netta"] == pytest.approx(200.0)
    assert liguria["Fotovoltaico"]["quota_regionale_pct"] == pytest.approx(37.5)
    assert sum(row["quota_regionale_pct"] for row in rows if row["anno"] == 2024 and row["regione"] == "Liguria") == pytest.approx(100.0)
