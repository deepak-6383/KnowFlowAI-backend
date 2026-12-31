"""Talks to the local LLM through Ollama's HTTP API."""

import logging
import time

import httpx2
from pydantic import BaseModel, ValidationError

from app.core.exceptions import LLMError, LLMTimeoutError, LLMUnavailableError

logger = logging.getLogger(__name__)


class OllamaMessage(BaseModel):
    content: str


class OllamaChatResponse(BaseModel):
    """The only part of Ollama's reply we use. Reasoning text is ignored."""

    message: OllamaMessage


class LLMService:
    def __init__(self, client: httpx2.AsyncClient, model: str) -> None:
        self._client = client
        self.model = model

    async def generate(self, prompt: str) -> str:
        """Send one prompt to the model and return its answer."""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        started = time.perf_counter()

        try:
            response = await self._client.post("/api/chat", json=payload)
            response.raise_for_status()
            answer = OllamaChatResponse.model_validate_json(
                response.content
            ).message.content.strip()
        # ConnectTimeout means Ollama was never reached, so it comes first.
        except (httpx2.ConnectTimeout, httpx2.ConnectError) as exc:
            raise LLMUnavailableError("cannot connect to Ollama") from exc
        except httpx2.TimeoutException as exc:
            raise LLMTimeoutError("Ollama request timed out") from exc
        except httpx2.HTTPStatusError as exc:
            status = exc.response.status_code
            hint = f" (is {self.model} installed?)" if status == 404 else ""
            raise LLMError(f"Ollama returned HTTP {status}{hint}") from exc
        except httpx2.RequestError as exc:
            raise LLMUnavailableError("connection to Ollama failed") from exc
        except ValidationError as exc:
            raise LLMError("Ollama reply had an unexpected format") from exc

        if not answer:
            raise LLMError("Ollama returned an empty answer")

        # Log measurements only: prompts may contain private information.
        duration = time.perf_counter() - started
        logger.info("event=llm_reply model=%s seconds=%.1f", self.model, duration)
        return answer
