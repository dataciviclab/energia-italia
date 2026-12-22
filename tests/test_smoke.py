"""
test_smoke.py — Smoke test per energia-italia

Verifica:
- Esistenza e integrita' dei mart parquet
- Contratti colonne (required_columns)
- Min rows per mart
"""

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parent.parent
MART_DIR = ROOT / "out" / "data" / "mart"


# ── Contratti mart (per dataset) ────────────────────────────────────────────

MART_CONTRACTS = {
    "terna_copertura_domanda": {
        "mart_copertura_fonte_nazionale": {
            "min_rows": 5,
            "required_columns": ["anno", "fonte", "copertura_gwh", "quota_pct"],
        },
        "mart_copertura_fonte_regione": {
            "min_rows": 50,
            "required_columns": ["anno", "regione", "fonte", "copertura_gwh"],
        },
    },
    "terna_elettricita_per_fonte": {
        "mart_mix_regioni": {
            "min_rows": 10,
            "required_columns": ["anno", "regione", "quota_rinnovabili_pct"],
        },
        "mart_serie_italia": {
            "min_rows": 20,
            "required_columns": [
                "anno", "produzione_totale_gwh_netta", "rinnovabili_gwh",
                "quota_rinnovabili_pct", "termoelettrico_gwh", "quota_termoelettrico_pct",
                "altro_gwh", "quota_altro_pct", "n_regioni",
            ],
        },
        "mart_composizione_fonte": {
            "min_rows": 100,
            "required_columns": ["anno", "fonte", "produzione_gwh_netta", "quota_nazionale_pct", "ranking_fonte"],
        },
        "mart_serie_regione_fonte": {
            "min_rows": 1000,
            "required_columns": ["anno", "regione", "fonte", "produzione_gwh_netta", "quota_regionale_pct"],
        },
    },
    "terna_emissioni_co2": {
        "mart_emissioni_combustibile": {
            "min_rows": 3,
            "required_columns": ["anno", "combustibile", "emissioni_mt"],
        },
        "mart_emissioni_regione": {
            "min_rows": 10,
            "required_columns": ["anno", "regione", "emissioni_mt"],
        },
    },
    "terna_bilancio_elettrico": {
        "mart_bilancio_italia": {
            "min_rows": 1,
            "required_columns": ["anno", "produzione_neta_twh", "richiesta_twh"],
        },
        "mart_confronto_ue": {
            "min_rows": 5,
            "required_columns": ["anno", "nazione", "produzione_neta_twh"],
        },
    },
    "terna_elettricita_per_settore": {
        "mart_consumi_settore_provincia": {
            "min_rows": 1000,
            "required_columns": ["anno", "regione", "settore", "consumo_gwh"],
        },
    },
    "terna_hydro_power": {
        "mart_idro_tipo_impianto": {
            "min_rows": 1000,
            "required_columns": ["anno", "regione", "tipo_produzione", "tipo_impianto", "produzione_gwh"],
        },
    },
    "terna_generation_oraria": {
        "mart_mix_annuale": {
            "min_rows": 40,
            "required_columns": ["anno", "fonte", "gwh", "quota_pct"],
        },
        "mart_mix_mensile": {
            "min_rows": 500,
            "required_columns": ["anno", "mese", "fonte", "gwh"],
        },
        "mart_profilo_orario": {
            "min_rows": 1000,
            "required_columns": ["anno", "ora", "fonte", "media_gw"],
        },
    },
    "terna_load_oraria": {
        "mart_carico_annuale": {
            "min_rows": 10,
            "required_columns": ["anno", "tipo_carico", "energia_twh", "media_gw"],
        },
        "mart_carico_mensile": {
            "min_rows": 140,
            "required_columns": ["anno", "mese", "tipo_carico", "energia_twh"],
        },
        "mart_profilo_carico": {
            "min_rows": 280,
            "required_columns": ["anno", "ora", "tipo_carico", "media_gw"],
        },
        "mart_carico_zona": {
            "min_rows": 80,
            "required_columns": ["anno", "zona", "tipo_carico", "energia_twh"],
        },
        "mart_ore_alta_domanda": {
            "min_rows": 40,
            "required_columns": ["anno", "tipo_carico", "soglia_gw", "ore"],
        },
    },
    "irena_costi_tecnologia": {
        "mart_costi_tecnologia": {
            "min_rows": 7,
            "required_columns": ["tecnologia", "capex_2024_usd_kw", "cf_2023_pct", "lcoe_2024_usd_kwh"],
        },
    },
    "irena_lcoe": {
        "mart_lcoe_tecnologia": {
            "min_rows": 90,
            "required_columns": ["tecnologia", "anno", "lcoe_usd_kwh", "variazione_vs_2010_pct", "rank_costo"],
        },
    },
    "terna_storage_accumuli": {
        "mart_storage_regione_fonte": {
            "min_rows": 15,
            "required_columns": ["anno", "regione", "fonte", "potenza_mw", "capacita_mwh", "n_installazioni"],
        },
        "mart_storage_configurazione": {
            "min_rows": 3,
            "required_columns": ["anno", "tipo_configurazione", "potenza_mw", "capacita_mwh", "n_installazioni"],
        },
    },
    "gme_pun_storico": {
        "mart_pun_mensile": {
            "min_rows": 50,
            "required_columns": ["anno", "mese", "pun_eur_kwh"],
        },
        "mart_pun_annuale": {
            "min_rows": 5,
            "required_columns": ["anno", "pun_medio_kwh"],
        },
    },
    "terna_capacita_rinnovabile": {
        "mart_regioni_fonti_nette": {
            "min_rows": 100,
            "required_columns": [
                "anno", "regione", "fonti", "potenza_totale_mw",
                "quota_fonte_pct", "quota_regionale_pct",
                "anomalia_fonte", "anomalia_fonte_motivo",
            ],
        },
        "mart_serie_italia": {
            "min_rows": 20,
            "required_columns": [
                "anno", "potenza_totale_mw", "n_fonti",
                "anomalia_fonte", "anomalia_fonte_motivo",
            ],
        },
        "mart_composizione_fonte": {
            "min_rows": 100,
            "required_columns": [
                "anno", "fonti", "potenza_totale_mw", "quota_nazionale_pct",
                "ranking_fonte", "anomalia_fonte", "anomalia_fonte_motivo",
            ],
        },
        "mart_ranking_regione": {
            "min_rows": 400,
            "required_columns": [
                "anno", "regione", "potenza_totale_mw", "quota_nazionale_pct",
                "ranking_capacity", "anomalia_fonte", "anomalia_fonte_motivo",
            ],
        },
    },
}


def _find_mart_files(dataset: str, mart_name: str) -> list[Path]:
    """Trova i parquet di un mart specifico (layout per anno o flat)."""
    dataset_dir = MART_DIR / dataset
    if not dataset_dir.exists():
        return []
    return sorted(dataset_dir.rglob(f"{mart_name}*.parquet"))


@pytest.mark.smoke
class TestMartContracts:
    """Verifica contratti dei mart per ogni dataset."""

    @pytest.mark.parametrize("dataset,mart_name,contract", [
        (ds, mart, contract)
        for ds, marts in MART_CONTRACTS.items()
        for mart, contract in marts.items()
    ], ids=[f"{ds}-{mart}" for ds, marts in MART_CONTRACTS.items() for mart in marts])
    def test_mart_exists_and_valid(self, dataset: str, mart_name: str, contract: dict):
        files = _find_mart_files(dataset, mart_name)
        if not files:
            pytest.skip(f"No mart files found for {dataset}/{mart_name}")

        con = duckdb.connect()
        all_rows = 0
        for f in files:
            df = con.execute(f"SELECT * FROM read_parquet('{f}')").fetchdf()
            all_rows += len(df)
            for col in contract["required_columns"]:
                assert col in df.columns, f"Missing column {col} in {f.name}"

        assert all_rows >= contract["min_rows"], \
            f"{dataset}/{mart_name}: {all_rows} rows < {contract['min_rows']}"
