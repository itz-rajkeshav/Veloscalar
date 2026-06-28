from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional

from db.ConnectQdrant import search_points
from src.embedder import embed

router = APIRouter()


class SearchResult(BaseModel):
    event_id: str
    user_id: str
    event: str
    score: float
    timestamp: Optional[str] = None


@router.get("/search")
async def semantic_search(query: str = Query(...), limit: int = Query(10)) -> list[SearchResult]:
    vector = embed(query)   
    results = search_points(vector, limit=limit)

    return [
        SearchResult(
            event_id=str(r.id),
            user_id=r.payload.get("user_id", ""),
            event=r.payload.get("event", ""),
            score=r.score,
            timestamp=r.payload.get("timestamp"),
        )
        for r in results
    ]
