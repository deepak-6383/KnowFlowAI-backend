# Phase 1: Foundation, Local LLM and FastAPI

## Objective

Build a tested backend that answers chat messages using a language model running on the local machine, with no paid APIs. Later phases add document processing and RAG on top of it.

## Architecture

```mermaid
flowchart TD
    Client[Client or Swagger UI] -->|HTTP and JSON| Route[API route]
    Route -->|validated message| Service[LLM service]
    Service -->|async HTTP| Ollama[Ollama on port 11434]
    Ollama --> Model[qwen3:4b]
```

A chat request goes through these steps:

1. The request schema trims the message and rejects invalid input.
2. The route passes the message to the LLM service.
3. The service calls Ollama and keeps only the answer, not the model's reasoning.
4. If something fails, the exception handlers log the reason and return a safe message.

Main design decisions:

- **Routes never call Ollama directly.** The model runtime can change without touching the API, and tests can replace the network layer.
- **Calls to Ollama are asynchronous.** The server can handle other requests while it waits for the model.
- **One HTTP client is shared.** It is created at startup, reuses connections and is closed at shutdown.
- **Clients cannot choose the model.** It comes from configuration, and unknown request fields are rejected.
- **The application does not log prompts or answers**, because they may contain private information.

## Project structure

| Path in `backend/` | Responsibility |
|---|---|
| `app/main.py` | Creates the app and connects its parts |
| `app/api/v1/` | Health and chat routes |
| `app/core/config.py` | Loads and validates settings |
| `app/core/logging.py` | Sets the log format |
| `app/core/exceptions.py` | Defines LLM errors and safe error responses |
| `app/schemas/` | Request and response models |
| `app/services/llm.py` | Communicates with Ollama |
| `tests/` | Automated tests |

## Installation

Follow the setup steps in the [root README](../../README.md#setup-windows-powershell).

## Ollama setup

Ollama is a local server that downloads, loads and runs language models. Prompts are processed on the same machine.

```powershell
ollama --version          # Is it installed?
ollama pull qwen3:4b      # Download the model (2.5 GB)
ollama run qwen3:4b "Hi"  # Test it in the terminal
ollama ps                 # Show loaded models and CPU/GPU use
```

If the server is not running, start the Ollama app from the Start menu.

## Model selection and hardware

The model is `qwen3:4b`: 4 billion parameters with Q4_K_M quantization. Quantization stores the weights in roughly 4 bits each instead of 16, which cuts memory use to about a quarter for a small loss of quality.

Development machine: Ryzen 5 5600H, 15.3 GB RAM, Radeon RX 6500M with 4 GB of video memory.

| Measurement | Result |
|---|---|
| Memory used by the model | 3.0 GB (83% GPU, 17% CPU) |
| Free RAM with the model loaded | 2.7 GB |
| First load | 14 s |
| Generation speed | About 20-24 tokens per second |
| Short chat replies through the API | 17-36 s |

**Known limitation:** this model reasons before it answers, which makes even short replies slow. Turning reasoning off was tested, but the reasoning then appeared inside the answer, so it stays on. `qwen3:4b-instruct` is a possible faster alternative of the same size; it has not been tested.

## Configuration

Settings come from environment variables or `backend/.env`. Environment variables take priority. Restart the server after a change.

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME` | `KnowFlow AI` | Name shown by the API |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Websites allowed to call the API from a browser |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama address |
| `OLLAMA_MODEL` | `qwen3:4b` | Model to use; it must be installed |
| `OLLAMA_TIMEOUT_SECONDS` | `120` | How long to wait for a reply |

Never commit `.env`. Git already ignores it.

## API

Interactive documentation: http://127.0.0.1:8000/docs

### `GET /api/v1/health`

```json
{"status": "healthy", "application": "KnowFlow AI"}
```

This shows that the API is running. It does not check Ollama.

### `POST /api/v1/chat`

Request, with a message of 1 to 4,000 characters:

```json
{"message": "What is Artificial Intelligence?"}
```

Response:

```json
{"answer": "Artificial Intelligence refers to...", "model": "qwen3:4b"}
```

| Status | Meaning |
|---|---|
| 200 | Success |
| 422 | The request is invalid |
| 500 | Unexpected server error |
| 502 | Ollama returned an error or an unusable answer |
| 503 | Ollama cannot be reached |
| 504 | The model took too long |

Each message is independent. The API does not remember earlier messages.

## Testing

The commands are in the [root README](../../README.md#tests). Automated tests replace Ollama with a mock, so they are fast and need no model.

**Automated result:** 22 tests passed, including in a fresh environment built from `requirements.txt`.

**Manual integration results, 31 December 2026.** These were real HTTP requests to a running server:

| Scenario | Result |
|---|---|
| Health check | 200 |
| Chat with `qwen3:4b` | 200, clean answer without reasoning |
| Accented characters | 200, returned correctly |
| Blank message | 422 |
| Empty or malformed JSON body | 422 |
| Ollama unreachable | 503 |
| Timeout, with the limit set to 1 s | 504 |
| Model not installed | 502 |

## Common errors

Check the status code first, then the server terminal, which shows the real reason.

| Problem | Solution |
|---|---|
| `503` from chat | Start Ollama and check `OLLAMA_BASE_URL` |
| `502`, and the log mentions HTTP 404 | Run `ollama pull` for the model in `OLLAMA_MODEL` |
| `504` from chat | Ask for a shorter answer or raise `OLLAMA_TIMEOUT_SECONDS` |
| Very slow replies | Close heavy applications and check GPU use with `ollama ps` |
| `No module named 'app'` | Run the command from the `backend` folder |
| `Activate.ps1` is blocked | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then try again |
| Port 8000 is in use | Add `--port 8001` to the `uvicorn` command |
| Settings error at startup | Compare `.env` with `.env.example` |
| `â` symbols in PowerShell | Display problem in Windows PowerShell 5.1; the API response is correct |

## Completed

- Project structure, virtual environment and pinned dependencies
- Local model tested in the terminal and through the API
- Health and chat endpoints
- Configuration, logging, CORS and safe error handling
- Automated tests and manual integration tests

## Next: Phase 2

Document ingestion: uploading PDF, DOCX, TXT and Markdown files, extracting their text and splitting it into chunks.
