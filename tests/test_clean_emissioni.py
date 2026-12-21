"""Regressione clean terna_emissioni_co2: unifica il casing del gas."""

from __future__ import annotations

from pathlib import Path

import duckdb

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "terna-emissioni-co2" / "sql" / "clean.sql"


def test_clean_emissioni_unifica_gas_naturale() -> None:
    con = duckdb.connect()
    try:
        con.execute("CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')")
        con.execute("CREATE OR REPLACE MACRO cast_int(val) AS TRY_CAST(val AS INTEGER)")
        con.execute("CREATE OR REPLACE MACRO cast_double(val) AS TRY_CAST(val AS DOUBLE)")
        con.execute(
            """
            CREATE TABLE raw_input AS SELECT * FROM (VALUES
            (2020, 'Gas naturale', 100.0, 'Lombardia', 10.0),
            (2021, 'Gas Naturale', 100.0, 'Lombardia', 12.0),
            (2022, 'Altri', 50.0, 'Lombardia', 5.0)
            ) AS t("Anno", "Combustibile", "Produzione", "Regione", "Emissioni (milioni di tonnellate)")
            """
        )
        rows = con.execute(CLEAN_SQL.read_text()).fetchall()
    finally:
        con.close()
    gas = [row for row in rows if row[1] == "Gas naturale"]
    assert len(gas) == 2
    assert {row[0] for row in gas} == {2020, 2021}
    assert all(row[1] != "Gas Naturale" for row in rows)
