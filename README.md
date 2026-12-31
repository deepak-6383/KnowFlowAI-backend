# KnowFlow AI

An enterprise knowledge assistant, built with free tools and a locally run LLM. It will answer questions about company documents using Retrieval-Augmented Generation (RAG).

**Status:** Phase 1 is complete: a FastAPI backend with a chat endpoint connected to a local model through Ollama. Document upload and RAG are not built yet.

## Setup (Windows PowerShell)

Requires Python 3.13 and [Ollama](https://ollama.com). The model is a 2.5 GB download and uses about 3 GB of memory.

```powershell
ollama pull qwen3:4b

cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.

| Endpoint | Purpose |
|---|---|
| `GET /api/v1/health` | Check that the API is running |
| `POST /api/v1/chat` | Send a message to the local model |

## Tests

Run from `backend` with the environment active. Ollama is not needed.

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

## Structure

```
backend/
  app/
    api/v1/     HTTP routes
    core/       Configuration, logging, error handling
    schemas/    Request and response models
    services/   Business logic
  tests/        Automated tests
frontend/       Planned for Phase 10
docs/           Phase documentation
```

See the [Phase 1 documentation](docs/phase-1/PHASE_1_DOCUMENTATION.md) for the architecture, configuration, test results and troubleshooting.
