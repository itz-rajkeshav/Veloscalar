from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import Optional, Any

from db.ConnectPostgress import get_db
from db.ConnectQdrant import upsert_point
from db.models import Event
from src.embedder import embed

router = APIRouter()


class TrackRequest(BaseModel):
    userId: str
    event: str
    metadata: Optional[dict[str, Any]] = None
    timestamp: Optional[datetime] = Field(default_factory=lambda: datetime.now(timezone.utc))


class TrackResponse(BaseModel):
    id: str
    userId: str
    event: str
    metadata: Optional[dict[str, Any]] = None
    timestamp: datetime


@router.post("/track")
async def track_event(body: TrackRequest, db: Session = Depends(get_db)) -> TrackResponse:
    ts = body.timestamp

    event = Event(
        user_id=body.userId,
        event=body.event,
        meta=body.metadata,
        timestamp=ts,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    vector = embed(body.event)
    upsert_point(
        event_id=str(event.id),
        vector=vector,
        payload={
            "user_id": event.user_id,
            "event": event.event,
            "timestamp": ts.isoformat(),
        },
    )

    return TrackResponse(
        id=str(event.id),
        userId=event.user_id,
        event=event.event,
        metadata=event.meta,
        timestamp=event.timestamp,
    )
