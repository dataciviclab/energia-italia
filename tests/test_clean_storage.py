"""Regressione clean terna_storage_accumuli: regioni canoniche."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CLEAN_SQL = REPO_ROOT / "datasets" / "terna-storage-accumuli" / "sql" / "clean.sql"


@pytest.mark.contract
def test_clean_storage_normalizza_regioni() -> None:
    """Contratto clean: regioni Terna normalizzate ai nomi canonici."""
    con = duckdb.connect()
    try:
        con.execute("CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')")
        con.execute("CREATE OR REPLACE MACRO cast_int(val) AS TRY_CAST(val AS INTEGER)")
        con.execute("CREATE OR REPLACE MACRO cast_double(val) AS TRY_CAST(val AS DOUBLE)")
        con.execute(
            """
            CREATE TABLE raw_input AS SELECT * FROM (VALUES
            (2024, 12, 'Nord', 'Emilia Romagna', 'Bologna', 'Classe', 'Altro', 'Solare', 'BT', 10.0, 20.0, 3),
            (2024, 12, 'Nord', 'Valle d''aosta', 'Aosta', 'Classe', 'Altro', 'Solare', 'BT', 5.0, 8.0, 2),
            (2024, 12, 'Nord', 'Lombardia', 'Milano', 'Classe', 'Altro', 'Solare', 'BT', 1.0, 2.0, 1)
            ) AS t("Anno", "Mese", "Zona mercato", "Regione", "Provincia",
                   "Classe di potenza dell'impianto", "Tipo configurazione", "Fonte",
                   "Livello tensione", "Potenza attiva nominale (MW)", "Capacità (MWh)",
                   "Numero installazioni")
            """
        )
        rel = con.execute(CLEAN_SQL.read_text(encoding="utf-8"))
        names = [desc[0] for desc in rel.description]
        rows = [dict(zip(names, row)) for row in rel.fetchall()]
    finally:
        con.close()
    regioni = {row["regione"] for row in rows}
    assert regioni == {"Emilia-Romagna", "Valle d'Aosta", "Lombardia"}
    assert sum(row["n_installazioni"] for row in rows) == 6
