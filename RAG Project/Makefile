.PHONY: help quickstart setup ollama-pull check-llm ingest query serve ui demo eval test lint fmt clean

PYTHON ?= python3
OLLAMA_MODEL ?= llama3.1:8b

help:
	@echo "Week 3 — Ask Habilelabs — Makefile targets"
	@echo ""
	@echo "  make quickstart    ONE COMMAND: setup + .env + check-llm + ingest + demo"
	@echo "  make check-llm     Check Ollama is up, LLM_MODEL is pulled and answers"
	@echo "  make setup         Install Python deps + pull Ollama model"
	@echo "  make ollama-pull   Pull the LLM model via Ollama"
	@echo "  make ingest        Load corpus/ -> chunk -> embed -> Chroma"
	@echo "  make query         Day-2 test queries, shows why each chunk matched (Q=\"...\" for your own)"
	@echo "  make serve         Run FastAPI (http://localhost:8000/docs)"
	@echo "  make ui            Run Streamlit (http://localhost:8501)"
	@echo "  make demo          4 scripted questions: RAG, tool, follow-up, refusal"
	@echo "  make eval          Run the 20-case eval -> evals/reports/latest.{json,md}"
	@echo "  make test          Run pytest smoke tests"
	@echo "  make lint          Run ruff lint"
	@echo "  make fmt           Run ruff format"
	@echo "  make clean         Remove chroma_db/ and __pycache__/"

# Clone -> `make quickstart`: installs deps, pulls the model, creates .env, checks the LLM
# answers, ingests, runs the demo. Stops at the first step that fails.
quickstart: setup .env check-llm ingest demo

check-llm: .env
	$(PYTHON) scripts/check_llm.py

setup:
	$(PYTHON) -m pip install -r requirements.txt
	$(MAKE) ollama-pull

.env:
	cp .env.example .env

ollama-pull:
	@command -v ollama >/dev/null 2>&1 || { \
		echo "Ollama not installed. Get it from https://ollama.com"; exit 1; \
	}
	ollama pull $(OLLAMA_MODEL)

ingest:
	$(PYTHON) scripts/ingest.py

query:
	$(PYTHON) scripts/query.py $(if $(Q),"$(Q)")

serve:
	$(PYTHON) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

ui:
	$(PYTHON) -m streamlit run ui/streamlit_app.py

demo:
	$(PYTHON) scripts/demo.py

eval:
	$(PYTHON) evals/run_evals.py --golden evals/golden_set.jsonl --out evals/reports/latest.json

test:
	$(PYTHON) -m pytest -q tests/

lint:
	$(PYTHON) -m ruff check app/ scripts/ evals/ ui/ tests/

fmt:
	$(PYTHON) -m ruff format app/ scripts/ evals/ ui/ tests/

clean:
	rm -rf chroma_db/ .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
