# Energia Italia — Makefile
# Pipeline toolkit (dataset.yml) + script analitici.
TOOLKIT = toolkit
PYTHON ?= python3

# Selezione anni: vuoto = tutti gli anni configurati;
# "latest" = ultimo anno configurato per ogni dataset; oppure lista
# esplicita comma-separated (es. 2024,2023).
# In CI arriva dal reusable (input `years` -> DCL_PIPELINE_YEARS).
YEARS ?= $(DCL_PIPELINE_YEARS)
STEP ?= all

DATASETS := $(shell find datasets -name dataset.yml 2>/dev/null | sort)
COMPOSE := $(shell find compose -name dataset.yml 2>/dev/null | sort)

DATASET_BATCH := .tmp/datasets.txt
COMPOSE_BATCH := .tmp/compose.txt
CHECK_BATCH := .tmp/check.txt
YEAR_FLAG = $(if $(strip $(YEARS)),--years "$(strip $(YEARS))",)

# config_for(<slug>): dataset.yml di un singolo dataset/dataset compose
config_for = $(firstword $(wildcard datasets/$(1)/dataset.yml compose/$(1)/dataset.yml))

.PHONY: run run-all run-batch run-raw run-clean run-mart compose batch-all \
        check test all registry registry-write clean clean-runs help FORCE

$(DATASET_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(DATASETS) > $@

$(COMPOSE_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(COMPOSE) > $@

$(CHECK_BATCH): FORCE
	@mkdir -p .tmp
	@printf '%s\n' $(DATASETS) $(COMPOSE) > $@

# --- Run toolkit ------------------------------------------------------------

run: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step all $(YEAR_FLAG)

compose: $(COMPOSE_BATCH)
	@if grep -q . $(COMPOSE_BATCH); then \
		$(TOOLKIT) run --batch $(COMPOSE_BATCH) --step all; \
	else \
		echo "Nessun compose dataset"; \
	fi

# Ordine: dataset → compose
run-all: run compose

# Batch selettivo (PR post-merge: solo i dataset cambiati) ----------------
# batch.txt e' generato da detect-changed-datasets nel workflow; qui si usa
# cosi' com'e'.
run-batch:
	@if [ -s batch.txt ]; then \
		$(TOOLKIT) run --batch batch.txt --step $(STEP) $(YEAR_FLAG); \
	else \
		echo "Nessun dataset da processare"; \
	fi

batch-all:
	@printf '%s\n' $(DATASETS) $(COMPOSE) > batch.txt
	@echo "📦 $$(grep -c . batch.txt) dataset in batch.txt"

# Fasi del batch: richiedono gli input del layer in locale
# (raw per clean, clean per mart). Il compose e' mart-only: usa `make compose`.
run-raw: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step raw $(YEAR_FLAG)

run-clean: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step clean $(YEAR_FLAG)

run-mart: $(DATASET_BATCH)
	@$(TOOLKIT) run --batch $(DATASET_BATCH) --step mart $(YEAR_FLAG)

# Singolo dataset: make run/<slug> (compat: make run-<slug>)
run/% run-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	$(TOOLKIT) run --config "$$cfg" $(YEAR_FLAG)

status/% status-%:
	@cfg="$(call config_for,$*)"; \
	test -n "$$cfg" || { echo "❌ Dataset '$*' non trovato"; exit 1; }; \
	$(TOOLKIT) inspect runs --config "$$cfg"

# --- Validazione config ------------------------------------------------------

check: $(CHECK_BATCH)
	@$(TOOLKIT) run preflight --batch $(CHECK_BATCH)

# --- Pipeline completa: toolkit + test ----------------------------------------

all: run-all test

# --- Test --------------------------------------------------------------------

test:
	$(PYTHON) -m pytest tests/ -v

# --- Registry ----------------------------------------------------------------

registry:
	$(TOOLKIT) registry build --prefix energia_italia

registry-write:
	$(TOOLKIT) registry build --prefix energia_italia --write

# --- Pulizia -----------------------------------------------------------------

clean:
	rm -rf out/data/_runs out/data/probe out/data/raw out/data/clean out/data/mart out/data/cross .tmp/ batch.txt

clean-runs:
	rm -rf out/data/_runs/

FORCE:

help:
	@echo "energia-italia — Makefile (toolkit)"
	@echo ""
	@echo "  make check                       preflight aggregato (dataset + compose)"
	@echo "  make run-all | run               batch dataset (run-all aggiunge compose)"
	@echo "  make compose                     solo compose"
	@echo "  make run-raw|run-clean|run-mart  batch dataset su un solo layer"
	@echo "  make run/<slug>                  pipeline di un dataset (es. run/irena-lcoe)"
	@echo "  make status/<slug>               ultimo run e stato di un dataset"
	@echo "  make batch-all + run-batch       esecuzione selettiva da batch.txt"
	@echo "  make test                        pytest su tests/"
	@echo "  make registry | registry-write   catalogo artifact"
	@echo "  make clean | clean-runs          pulizia output / run record"
	@echo ""
	@echo "Variabili: YEARS=latest|2024,2023  STEP=all|raw|clean|mart (run-batch)"
