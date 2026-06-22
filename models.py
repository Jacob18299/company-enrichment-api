"""
models.py - the "shape" of the data going in and out of the API.

FastAPI uses these classes for two jobs at once:

1. Validation - if an incoming request doesn't match (e.g. an empty query),
   FastAPI rejects it automatically with a clear error, before our own code
   even runs.
2. Documentation - FastAPI reads these classes to build the interactive docs
   page, so every field shows up with its type and description.

Describing your data once and getting validation AND documentation for free is
a big part of why building an API this way feels professional with little
effort.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class EnrichRequest(BaseModel):
    """What the caller sends us."""

    query: str = Field(
        ...,
        min_length=1,
        description="A company name or topic to research, e.g. 'Anthropic'.",
        examples=["Anthropic"],
    )


class Brief(BaseModel):
    """The AI-generated summary of the topic."""

    summary: str = Field(description="One or two sentences on what this is.")
    industry: str = Field(description="The field or sector it belongs to.")
    key_points: list[str] = Field(description="A few notable facts.")
    elevator_pitch: str = Field(description="A single-line positioning statement.")


class EnrichResponse(BaseModel):
    """What we send back."""

    query: str
    found: bool = Field(description="Whether we found a source for this query.")
    source: str | None = Field(default=None, description="Where the facts came from.")
    source_url: str | None = Field(default=None, description="Link to the source.")
    brief: Brief | None = Field(default=None, description="The AI-generated brief.")
    message: str | None = Field(
        default=None, description="A note shown when nothing was found."
    )
