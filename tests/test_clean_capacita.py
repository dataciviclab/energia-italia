"""Regressione clean terna_capacita_rinnovabile: etichette regione/provincia canoniche."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "terna-capacita-rinnovabile" / "sql" / "clean.sql"


@pytest.mark.regression
def test_clean_capacita_normalizza_valle_aosta_e_nomi_con_zero() -> None:
    """Regression: review PR #47 — grafie fonte 0/Valle D'Aosta allineate ai nomi canonici."""
    con = duckdb.connect()
    try:
        con.execute("CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')")
        con.execute("CREATE OR REPLACE MACRO cast_int(val) AS TRY_CAST(val AS INTEGER)")
        con.execute("CREATE OR REPLACE MACRO cast_double(val) AS TRY_CAST(val AS DOUBLE)")
        con.execute(
            """
            CREATE TABLE raw_input AS SELECT * FROM (VALUES
            ('2000', 'Netta', 'Piemonte', 'Verbano0cusio0ossola', 'Idrico', '10.0'),
            ('2010', 'Netta', 'Valle D''Aosta', 'Aosta', 'Idrico', '5.0'),
            ('2010', 'Netta', 'Sardegna', 'Olbia0tempio', 'Fotovoltaico', '3.0'),
            ('2024', 'Netta', 'Piemonte', 'Verbano-Cusio-Ossola', 'Idrico', '20.0')
            ) AS t("Anno", "Tipo capacità", "Regione", "Provincia", "Fonti", "Potenza efficiente (MW)")
            """
        )
        rel = con.execute(CLEAN_SQL.read_text(encoding="utf-8"))
        names = [desc[0] for desc in rel.description]
        rows = [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()

    assert len(rows) == 4
    assert {row["regione"] for row in rows if "Aosta" in row["provincia"]} == {"Valle d'Aosta"}
    assert {row["provincia"] for row in rows if "Verbano" in row["provincia"]} == {
        "Verbano-Cusio-Ossola"
    }
    assert {row["provincia"] for row in rows if "Olbia" in row["provincia"]} == {"Olbia-Tempio"}
