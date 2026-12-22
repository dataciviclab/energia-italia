"""Regressione clean terna_elettricita_per_settore: etichette geo canoniche."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "terna-elettricita-per-settore" / "sql" / "clean.sql"


@pytest.mark.regression
def test_clean_settore_normalizza_valle_e_forli() -> None:
    """regression: PR #43 — etichette Valle d'Aosta e Forlì-Cesena canoniche."""
    con = duckdb.connect()
    try:
        con.execute("CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')")
        con.execute("CREATE OR REPLACE MACRO cast_int(val) AS TRY_CAST(val AS INTEGER)")
        con.execute("CREATE OR REPLACE MACRO cast_double(val) AS TRY_CAST(val AS DOUBLE)")
        con.execute(
            """
            CREATE TABLE raw_input AS SELECT * FROM (VALUES
            ('2001', 'Valle d''Aosta', 'Aosta', 'Domestico', '10.5'),
            ('2024', 'Valle D''Aosta', 'Aosta', 'Domestico', '12.5'),
            ('2010', 'Emilia-Romagna', 'ForlÃ¬-Cesena', 'Industria', '20.0'),
            ('2024', 'Emilia-Romagna', 'Forlì-Cesena', 'Industria', '25.0')
            ) AS t("Anno", "Regione", "Provincia", "Settore", "Consumo (GWh)")
            """
        )
        rel = con.execute(CLEAN_SQL.read_text(encoding="utf-8"))
        names = [desc[0] for desc in rel.description]
        rows = [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()
    assert {row["regione"] for row in rows if "Aosta" in row["provincia"]} == {"Valle d'Aosta"}
    assert {row["provincia"] for row in rows if row["provincia"].startswith("Forl")} == {"Forlì-Cesena"}
    assert sum(row["consumo_gwh"] for row in rows) == 68.0
