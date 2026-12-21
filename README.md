# rag-proj

Minimal Python project experimenting with local Ollama embeddings and chat (`numpy` + `requests`).

## Prerequisites

- Python `>=3.13`
- [`uv`](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) running locally on `http://localhost:11434`

Pull the required models:

```bash
ollama pull qwen3.5:2b
ollama pull nomic-embed-text
```

## Run

```bash
uv sync
uv run python src/rag_proj/rag.py
```

## Structure

- `src/rag_proj/rag.py` — Ollama `embed()` and `ask_llm()` script
- `src/rag_proj/__init__.py` — package entry stub (`uv run rag-proj`)
- `doc/handbook.md` — sample document for RAG testing
- `pyproject.toml` / `uv.lock` — dependencies and lockfile
