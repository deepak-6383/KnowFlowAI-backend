"""Chat request and response models."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Message = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
]


class ChatRequest(BaseModel):
    # Reject unknown fields, so clients cannot try to override the model.
    model_config = ConfigDict(extra="forbid")

    message: Message


class ChatResponse(BaseModel):
    answer: str
    model: str
