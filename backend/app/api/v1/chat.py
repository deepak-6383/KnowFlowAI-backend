"""Chat endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm import LLMService

router = APIRouter(tags=["chat"])


def get_llm_service(request: Request) -> LLMService:
    """Return the service created at startup. Tests replace this."""
    return request.app.state.llm_service


@router.post("/chat")
async def chat(
    body: ChatRequest,
    llm: Annotated[LLMService, Depends(get_llm_service)],
) -> ChatResponse:
    """Send a message to the local language model."""
    answer = await llm.generate(body.message)
    return ChatResponse(answer=answer, model=llm.model)
