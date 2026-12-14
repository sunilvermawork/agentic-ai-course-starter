.PHONY: help setup ollama-pull ingest serve ui demo eval test lint fmt clean

PYTHON ?= python3
OLLAMA_MODEL ?= llama3.1:8b

help:
	@echo "Week 3 — Ask Habilelabs — Makefile targets"
	@echo ""
	@echo "  make setup         Install Python deps + pull Ollama model"
	@echo "  make ollama-pull   Pull the LLM model via Ollama"
	@echo "  make ingest        Load corpus/ -> chunk -> embed -> Chroma"
	@echo "  make serve         Run FastAPI (http://localhost:8000/docs)"
	@echo "  make ui            Run Streamlit (http://localhost:8501)"
	@echo "  make demo          3 scripted questions, cited answers"
	@echo "  make eval          Run evals on golden_set.jsonl"
	@echo "  make test          Run pytest smoke tests"
	@echo "  make lint          Run ruff lint"
	@echo "  make fmt           Run ruff format"
	@echo "  make clean         Remove chroma_db/ and __pycache__/"

setup:
	$(PYTHON) -m pip install -r requirements.txt
	$(MAKE) ollama-pull

ollama-pull:
	@command -v ollama >/dev/null 2>&1 || { \
		echo "Ollama not installed. Get it from https://ollama.com"; exit 1; \
	}
	ollama pull $(OLLAMA_MODEL)

ingest:
	$(PYTHON) scripts/ingest.py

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
