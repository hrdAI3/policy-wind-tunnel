# pwt/schema.py
from __future__ import annotations

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class Archetype(BaseModel):
    archetype_id: int
    size: int = Field(..., description="number of synthetic agents in this cluster")
    weight: float = Field(..., description="summed W_WEIGHT of cluster members")
    representative: dict[str, Any] = Field(..., description="seed-vector row nearest the centroid")


class Persona(BaseModel):
    archetype_id: int
    mode: Literal["qa", "narrative", "hybrid"]
    qa_block: str = Field(..., description="decoded, theme-grouped Q&A — always present")
    narrative: Optional[str] = Field(None, description="first-person restatement, zero new facts")
