"""Pydantic schemas for the public API contract (shared request/response)."""

import re
from datetime import datetime
from enum import StrEnum
from typing import Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, field_validator

_USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")

ConversationRole = Literal["user", "assistant"]
ChatRole = Literal["system", "user", "assistant"]


class ChatMessage(TypedDict):
    """Message contract shared by memory, generation and verification layers."""

    role: ChatRole
    content: str


class AccessTokenClaims(TypedDict, total=False):
    """JWT claims used by the API authentication boundary."""

    sub: str
    exp: datetime


class ExpertiseLevel(StrEnum):
    """User's familiarity level with the agricultural domain.
    Values: ``beginner``, ``intermediate``, ``expert``.
    """

    beginner = "beginner"
    intermediate = "intermediate"
    expert = "expert"


class UserProfile(BaseModel):
    """User profile used to contextualize answers."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "name": "John Silva",
                    "expertise": "intermediate",
                }
            ]
        }
    )

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="User display name or identifier (1 to 255 characters).",
    )
    expertise: ExpertiseLevel = Field(
        ...,
        description="User's experience level in the domain (beginner, intermediate or expert).",
    )


class UserCreate(BaseModel):
    """Request schema for creating a new API user."""

    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def _validate_username(cls, value: str) -> str:
        """Allow only stable user identifiers accepted by the auth layer."""
        if not _USERNAME_PATTERN.match(value):
            raise ValueError("username must contain only letters, digits, hyphen and underscore")
        return value


class RegisterResponse(BaseModel):
    """Response schema returned after successful user registration."""

    message: str
    username: str


class Token(BaseModel):
    """Response schema containing the JWT access token."""

    access_token: str
    token_type: str


class ChatRequest(BaseModel):
    """Message request within a chat session."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "session_id": "550e8400-e29b-41d4-a716-446655440000",
                    "question": "What is the ideal soybean planting window in the Midwest region?",
                    "profile": {
                        "name": "John Silva",
                        "expertise": "intermediate",
                    },
                }
            ]
        }
    )

    session_id: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Conversation session identifier (1 to 255 characters).",
    )
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Text of the question sent by the user (1 to 2000 characters).",
    )
    profile: UserProfile = Field(
        ...,
        description="User profile used to adjust the answer's tone and depth.",
    )


class ChatResponse(BaseModel):
    """Assistant answer after processing the question."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "answer": "Based on the indexed documentation, the recommended window is...",
                    "hallucination_score": 0.18,
                }
            ]
        }
    )

    answer: str = Field(..., description="Text content of the answer to the user.")
    hallucination_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Estimated hallucination risk (0.0 grounded — 1.0 likely hallucinated).",
    )
