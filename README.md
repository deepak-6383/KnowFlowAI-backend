# KnowFlow AI

An enterprise knowledge assistant powered by Retrieval-Augmented Generation (RAG), built with free tools and a locally run LLM.

**Status:** Phase 1 (foundation, local LLM and FastAPI) is in progress.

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
docs/           Architecture and phase documentation
```

## Setup (Windows PowerShell)

Requires Python 3.13 and [Ollama](https://ollama.com).

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
