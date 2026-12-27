
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


# Validate every incoming chat message.
class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    # The visitor's question.
    question: str = Field(
        min_length=2,
        max_length=1000
    )

    # Identifies the visitor's conversation.
    session_id: str | None = Field(
        default=None,
        max_length=100
    )


# Represents a source used by the AI.
class SourceReference(BaseModel):

    title: str

    type: Literal[
        "project",
        "profile",
        "education",
        "skill",
        "experience",
        "achievement",
        "post",
        "document"
    ]

    slug: str | None = None


# Defines the response returned to the frontend.
class ChatResponse(BaseModel):

    answer: str

    sources: list[SourceReference] = Field(
        default_factory=list
    )

    session_id: str
