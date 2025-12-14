from typing import List, Optional
from pydantic import BaseModel, Field


class AdCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    category: Optional[str] = None
    price: Optional[float] = None


class AdResponse(BaseModel):
    id: int
    title: str
    description: str
    category: Optional[str] = None
    price: Optional[float] = None
    score: Optional[float] = None


class SearchResponse(BaseModel):
    query: str
    results: List[AdResponse]


class StatsResponse(BaseModel):
    ads_total: int
    search_logs: int

